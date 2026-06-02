"""
OMR Processing Engine
Handles image processing, bubble detection, and multithreaded scanning
"""
import cv2
import numpy as np
from sklearn.cluster import KMeans
from PyQt6.QtCore import QThread, pyqtSignal
from typing import List, Optional, Tuple
from config import Config, ExamSettings
from models import StudentResult, StudentAnswer, calculate_marks
import logging
from multiprocessing import Pool, cpu_count
from functools import partial

# Enable OpenCV optimizations for faster processing
cv2.setUseOptimized(True)
cv2.setNumThreads(0)  # Auto-detect optimal thread count for OpenCV operations

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOGS_DIR / 'omr_processing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def process_single_image_worker(img_data: tuple, settings_dict: dict, answer_key: List[str]) -> Optional[StudentResult]:
    """
    Process a single image in a separate process (module-level function for pickling)

    Args:
        img_data: Tuple of (image_index, image_array)
        settings_dict: Serialized ExamSettings dictionary
        answer_key: List of correct answers

    Returns:
        StudentResult or None if processing fails
    """
    try:
        idx, img = img_data

        # Reconstruct settings from dict
        settings = ExamSettings.from_dict(settings_dict)

        # Preprocess image once
        preprocessed = OMRProcessor.preprocess_image_once(img)
        proc_img = preprocessed['resized']

        # Extract roll number
        roll = OMRProcessor.extract_rollno_digits(proc_img, Config.ROI_ROLLNO)
        if not roll:
            roll = "UNKNOWN"
            logger.warning(f"Failed to extract roll number for image {idx + 1}")

        # Detect answers
        detected_answers = OMRProcessor.detect_answers(
            proc_img,
            Config.ROI_ANSWERS,
            settings.total_questions
        )

        # Create student answers with scoring
        student_answers = []
        for q_num in range(1, settings.total_questions + 1):
            idx_zero = q_num - 1
            student_ans = detected_answers[idx_zero] if idx_zero < len(detected_answers) else "NULL"
            correct_ans = answer_key[idx_zero] if idx_zero < len(answer_key) else "A"

            is_correct, marks = calculate_marks(student_ans, correct_ans, settings)

            # Determine section (using optimized O(1) lookup)
            section_name = settings.get_section_for_question(q_num)

            answer_obj = StudentAnswer(
                question_number=q_num,
                student_answer=student_ans,
                correct_answer=correct_ans,
                is_correct=is_correct,
                marks_awarded=marks,
                section=section_name
            )
            student_answers.append(answer_obj)

        # Generate memory-efficient thumbnail
        h, w = img.shape[:2]
        thumb_height = 200
        thumb_width = int(w * (thumb_height / h))
        thumbnail = cv2.resize(img, (thumb_width, thumb_height), interpolation=cv2.INTER_LINEAR)

        result = StudentResult(
            roll_number=roll,
            answers=student_answers,
            image_index=idx,
            raw_image=thumbnail
        )

        return result

    except Exception as e:
        logger.error(f"Error processing image {idx}: {e}")
        return None


class OMRProcessor:
    """Core OMR processing functionality"""

    @staticmethod
    def preprocess_image_once(image: np.ndarray) -> dict:
        """
        Preprocess image once and return all needed versions for reuse
        This eliminates redundant operations between roll number and answer detection

        Args:
            image: Input BGR image

        Returns:
            Dictionary with 'resized', 'gray', and 'blurred' versions
        """
        # Resize once (using fast interpolation)
        resized = cv2.resize(image, Config.PROCESSING_SIZE, interpolation=cv2.INTER_LINEAR)

        # Convert to gray once
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

        # Pre-blur for roll number (reusable) - optimized with smaller kernel
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)  # Reduced from (5,5) to (3,3)

        return {
            'resized': resized,
            'gray': gray,
            'blurred': blurred
        }

    @staticmethod
    def extract_rollno_digits(
        image: np.ndarray,
        roi_coords: Tuple[int, int, int, int],
        roi_size: Tuple[int, int] = (680, 360),
        area_thresh: int = 50,
        aspect_ratio_range: Tuple[float, float] = (0.5, 1.6)
    ) -> Optional[str]:
        """
        Extract roll number from OMR sheet using KMeans clustering

        Args:
            image: Input image (BGR)
            roi_coords: (x1, y1, x2, y2) coordinates of roll number region
            roi_size: Target size for processing
            area_thresh: Minimum bubble area
            aspect_ratio_range: Valid aspect ratio range for bubbles

        Returns:
            Roll number string or None if detection fails
        """
        try:
            x1, y1, x2, y2 = roi_coords
            rollno_roi = image[y1:y2, x1:x2]
            rollno_roi = cv2.resize(rollno_roi, roi_size, interpolation=cv2.INTER_LINEAR)

            # Preprocess (optimized with smaller kernel)
            gray = cv2.cvtColor(rollno_roi, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (3, 3), 0)  # Reduced from (5,5) to (3,3) for speed
            _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            # Find contours
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Filter bubbles
            bubbled_contours = []
            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area > area_thresh:
                    x, y, w, h = cv2.boundingRect(cnt)
                    aspect_ratio = float(w) / h if h > 0 else 0
                    if aspect_ratio_range[0] < aspect_ratio < aspect_ratio_range[1]:
                        bubbled_contours.append(cnt)

            # Calculate fill values
            bubbles = []
            for cnt in bubbled_contours:
                x, y, w, h = cv2.boundingRect(cnt)
                cx = x + w // 2
                cy = y + h // 2
                mask = np.zeros(thresh.shape, dtype=np.uint8)
                cv2.drawContours(mask, [cnt], -1, 255, -1)
                fill_val = cv2.countNonZero(mask & thresh)
                bubbles.append({'cnt': cnt, 'cx': cx, 'cy': cy, 'fill': fill_val})

            if len(bubbles) < Config.ROLLNO_MIN_BUBBLES:
                logger.warning(f"Insufficient bubbles detected: {len(bubbles)} < {Config.ROLLNO_MIN_BUBBLES}")
                return None

            # Cluster into rows and columns (optimized with n_init=1 for speed)
            cy_array = np.array([[b['cy']] for b in bubbles])
            kmeans_row = KMeans(
                n_clusters=Config.ROLLNO_ROWS,
                n_init=1,  # Reduced from 10 to 1 for 10x speed improvement
                max_iter=100,  # Limit iterations
                random_state=42
            ).fit(cy_array)
            row_labels = kmeans_row.labels_
            row_centers = kmeans_row.cluster_centers_.flatten()

            cx_array = np.array([[b['cx']] for b in bubbles])
            kmeans_col = KMeans(
                n_clusters=Config.ROLLNO_COLS,
                n_init=1,  # Reduced from 10 to 1 for 10x speed improvement
                max_iter=100,  # Limit iterations
                random_state=42
            ).fit(cx_array)
            col_labels = kmeans_col.labels_
            col_centers = kmeans_col.cluster_centers_.flatten()

            # Assign row/col to each bubble
            for i, b in enumerate(bubbles):
                b['row'] = row_labels[i]
                b['col'] = col_labels[i]

            # Sort rows and columns
            row_order = np.argsort(row_centers)
            col_order = np.argsort(col_centers)

            # Create grid
            grid = [[None for _ in range(Config.ROLLNO_COLS)] for _ in range(Config.ROLLNO_ROWS)]
            for b in bubbles:
                row_idx = np.where(row_order == b['row'])[0][0]
                col_idx = np.where(col_order == b['col'])[0][0]
                grid[row_idx][col_idx] = b

            # Extract roll number digits
            roll_digits = []
            for row_idx in range(Config.ROLLNO_ROWS):
                max_fill = -1
                digit = None
                for col_idx in range(Config.ROLLNO_COLS):
                    b = grid[row_idx][col_idx]
                    if b and b['fill'] > max_fill:
                        max_fill = b['fill']
                        digit = col_idx
                roll_digits.append(str(digit) if digit is not None else '?')

            result = ''.join(roll_digits)
            logger.info(f"Roll number extracted: {result}")
            return result

        except Exception as e:
            logger.error(f"Roll number extraction failed: {e}")
            return None

    @staticmethod
    def detect_answers(
        image: np.ndarray,
        roi_coords: Tuple[int, int, int, int],
        num_questions: int = 160
    ) -> List[str]:
        """
        Detect answers from OMR sheet

        Args:
            image: Input image (BGR)
            roi_coords: (x1, y1, x2, y2) coordinates of answer region
            num_questions: Expected number of questions

        Returns:
            List of detected answers (A/B/C/D/NULL)
        """
        try:
            x1, y1, x2, y2 = roi_coords
            roi = image[y1:y2, x1:x2]

            height, width = roi.shape[:2]
            # Assuming 4 blocks (columns) of questions
            num_blocks = 4
            crop_width = width // num_blocks
            all_answers = []
            option_labels = ['A', 'B', 'C', 'D']

            for block in range(num_blocks):
                x_start = block * crop_width
                roi_img = roi[:, x_start:x_start + crop_width]

                # Preprocess
                gray = cv2.cvtColor(roi_img, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)

                # Find bubbles
                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                bubble_contours = []
                for c in contours:
                    area = cv2.contourArea(c)
                    if Config.BUBBLE_AREA_MIN < area < Config.BUBBLE_AREA_MAX:
                        perimeter = cv2.arcLength(c, True)
                        circularity = 4 * np.pi * (area / (perimeter ** 2)) if perimeter > 0 else 0
                        if circularity > Config.BUBBLE_CIRCULARITY_THRESHOLD:
                            bubble_contours.append(c)

                # Process bubbles
                bubbles = []
                for c in bubble_contours:
                    x, y, w, h = cv2.boundingRect(c)
                    bubbles.append({
                        'rect': (x, y, w, h),
                        'cx': x + w // 2,
                        'cy': y + h // 2
                    })

                # Group into rows
                bubbles.sort(key=lambda b: b['cy'])
                row_groups = []
                for b in bubbles:
                    placed = False
                    for row in row_groups:
                        if abs(row[0]['cy'] - b['cy']) < 25:
                            row.append(b)
                            placed = True
                            break
                    if not placed:
                        row_groups.append([b])

                # Detect marked answers
                for row in row_groups:
                    row_sorted = sorted(row, key=lambda b: b['cx'])
                    pixel_counts = []

                    for b in row_sorted:
                        x, y, w, h = b['rect']
                        bubble_roi = thresh[y:y + h, x:x + w]
                        pixel_counts.append(cv2.countNonZero(bubble_roi))

                    if len(row) == 4:
                        sorted_counts = sorted(pixel_counts, reverse=True)
                        # Check if multiple bubbles marked
                        if len(sorted_counts) > 1:
                            diff = sorted_counts[0] - sorted_counts[1]
                            threshold = Config.BUBBLE_FILL_THRESHOLD * sorted_counts[0]
                            if diff < threshold:
                                all_answers.append('NULL')
                                continue

                        selected = option_labels[pixel_counts.index(max(pixel_counts))]
                        all_answers.append(selected)

            # Pad or trim to match num_questions
            if len(all_answers) < num_questions:
                all_answers += ['NULL'] * (num_questions - len(all_answers))
            elif len(all_answers) > num_questions:
                all_answers = all_answers[:num_questions]

            logger.info(f"Detected {len(all_answers)} answers")
            return all_answers

        except Exception as e:
            logger.error(f"Answer detection failed: {e}")
            return ['NULL'] * num_questions


class OMRScanThread(QThread):
    """
    Background thread for OMR scanning
    Signals progress and results back to UI
    """

    # Signals
    progress_update = pyqtSignal(int, int, str)  # current, total, status_message
    result_ready = pyqtSignal(object)  # StudentResult
    scan_complete = pyqtSignal(int, int)  # processed_count, failed_count
    error_occurred = pyqtSignal(str)  # error_message

    def __init__(
        self,
        images: List[np.ndarray],
        settings: ExamSettings,
        answer_key: List[str],
        show_debug_roi: bool = False
    ):
        super().__init__()
        self.images = images
        self.settings = settings
        self.answer_key = answer_key
        self.show_debug_roi = show_debug_roi
        self._is_cancelled = False

    def cancel(self):
        """Cancel the scanning operation"""
        self._is_cancelled = True
        logger.info("Scan operation cancelled by user")

    def run(self):
        """Main scanning loop with multiprocessing parallelization"""
        processed = 0
        failed = 0
        total = len(self.images)

        # Batch progress updates for better performance (update every N images)
        UPDATE_INTERVAL = 1  # Update more frequently for better UX

        logger.info(f"Starting scan of {total} images")

        # Determine number of worker processes (use all cores for maximum speed)
        num_processes = max(2, cpu_count())  # Use all available cores
        logger.info(f"Using {num_processes} parallel processes")

        # Serialize settings for passing to subprocesses
        settings_dict = self.settings.to_dict()

        # Prepare image data with indices
        image_data = list(enumerate(self.images))

        # Create partial function with settings and answer key
        process_func = partial(
            process_single_image_worker,
            settings_dict=settings_dict,
            answer_key=self.answer_key
        )

        # Process images in parallel using multiprocessing Pool
        try:
            with Pool(processes=num_processes) as pool:
                # Process in larger batches for better throughput
                batch_size = num_processes * 4  # Increased from *2 to *4

                for batch_start in range(0, total, batch_size):
                    if self._is_cancelled:
                        logger.info("Scan cancelled by user")
                        pool.terminate()
                        break

                    # Get batch of images
                    batch_end = min(batch_start + batch_size, total)
                    batch = image_data[batch_start:batch_end]

                    # Process batch in parallel
                    results = pool.map(process_func, batch)

                    # Emit results and update progress
                    for i, result in enumerate(results):
                        if result is not None:
                            self.result_ready.emit(result)
                            processed += 1
                            # Update progress for each sheet
                            self.progress_update.emit(
                                processed,
                                total,
                                f"Processing sheet {processed}/{total} - Roll: {result.roll_number}"
                            )
                        else:
                            failed += 1
                            # Update progress even on failure
                            current = processed + failed
                            self.progress_update.emit(
                                current,
                                total,
                                f"Processing sheet {current}/{total} - Failed"
                            )

        except Exception as e:
            error_msg = f"Multiprocessing error: {str(e)}"
            logger.error(error_msg)
            self.error_occurred.emit(error_msg)

        # Cleanup debug window (if was enabled)
        if self.show_debug_roi:
            try:
                cv2.destroyWindow("Roll ROI Debug")
            except Exception:
                pass

        self.scan_complete.emit(processed, failed)
        logger.info(f"Scan complete: {processed} processed, {failed} failed (multiprocessing mode)")
