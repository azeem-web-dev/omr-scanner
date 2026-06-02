"""
OMR Processing Engine
Handles image processing, bubble detection, and multithreaded scanning
"""
import cv2
import numpy as np
import time
from sklearn.cluster import KMeans
from PyQt6.QtCore import QThread, pyqtSignal
from typing import List, Optional, Tuple, Dict, Any
from config import Config, ExamSettings, QuestionBlockType, QuestionBlock
from models import StudentResult, StudentAnswer, calculate_marks
import logging
from multiprocessing import Pool, cpu_count
from functools import partial
from pathlib import Path

# Try to import OCR engine (optional)
try:
    from ocr_engine import get_ocr_engine, is_ocr_available
    OCR_ENABLED = is_ocr_available()
except ImportError:
    OCR_ENABLED = False
    logger = logging.getLogger(__name__)
    logger.info("OCR engine not available")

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

        # Calculate ROI coordinates from template configuration
        roll_roi = OMRProcessor._calculate_roll_roi(
            proc_img.shape,
            settings_dict.get('roll_grid_x', 5.0),
            settings_dict.get('roll_grid_y', 25.0),
            settings_dict.get('roll_grid_width', 50.0),
            settings_dict.get('roll_grid_height', 30.0)
        )

        # Get grid configuration
        roll_rows = settings_dict.get('roll_grid_rows', Config.ROLLNO_ROWS)
        roll_cols = settings_dict.get('roll_grid_cols', Config.ROLLNO_COLS)

        # Get custom roll grid configuration (INDUSTRIAL GRADE)
        enable_custom_roll_grid = settings_dict.get('enable_custom_roll_grid', False)
        roll_row_configs = settings_dict.get('roll_row_configs', [])

        # CRITICAL DEBUG: Log what we're actually getting from settings_dict
        logger.info(f"[CRITICAL] enable_custom_roll_grid = {enable_custom_roll_grid}")
        logger.info(f"[CRITICAL] roll_row_configs type = {type(roll_row_configs)}")
        logger.info(f"[CRITICAL] roll_row_configs length = {len(roll_row_configs) if roll_row_configs else 0}")
        logger.info(f"[CRITICAL] roll_row_configs content = {roll_row_configs}")

        # **DEBUG MODE**: Save ROI images for inspection
        DEBUG_MODE = True  # Set to False to disable debug output
        if DEBUG_MODE:
            import os
            debug_dir = Path("debug_rois")
            debug_dir.mkdir(exist_ok=True)

            # Save the ROI being used for roll number detection
            if roll_roi:
                x1, y1, x2, y2 = roll_roi
                roll_roi_img = proc_img[y1:y2, x1:x2]
                debug_path = debug_dir / f"roll_roi_image_{idx+1}.png"
                cv2.imwrite(str(debug_path), roll_roi_img)
                logger.info(f"[DEBUG] Saved roll ROI to: {debug_path}")
                logger.info(f"[DEBUG] ROI coordinates: ({x1}, {y1}, {x2}, {y2})")
                logger.info(f"[DEBUG] Using {roll_rows} rows × {roll_cols} cols for detection")
                logger.info(f"[DEBUG] ROI size will be resized to: 680x360 pixels for processing")
                if enable_custom_roll_grid:
                    logger.info(f"[DEBUG] Custom roll grid ENABLED with {len(roll_row_configs)} row configs")

        # Extract roll number with dynamic configuration
        roll = OMRProcessor.extract_rollno_digits(
            proc_img,
            roll_roi if roll_roi else Config.ROI_ROLLNO,
            num_rows=roll_rows,
            num_cols=roll_cols,
            enable_custom_grid=enable_custom_roll_grid,
            row_configs=roll_row_configs
        )
        if not roll or roll == "NOT_BUBBLED":
            roll = "NOT_BUBBLED"
            logger.warning(f"Roll number not bubbled for image {idx + 1}")
        elif roll == "UNKNOWN":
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

        # OCR extraction (if enabled and available)
        if OCR_ENABLED and settings_dict.get('enable_ocr_boxes', False):
            try:
                ocr_engine = get_ocr_engine()
                if ocr_engine.is_available():
                    # Calculate OCR box coordinates
                    # OCR boxes are stored in mm, convert to pixel coordinates on original image
                    img_height, img_width = img.shape[:2]

                    # PDF size in mm (A4: 210 x 297 mm)
                    pdf_width_mm = 210.0
                    pdf_height_mm = 297.0

                    # Scale factors
                    scale_x = img_width / pdf_width_mm
                    scale_y = img_height / pdf_height_mm

                    # Extract name box coordinates (mm to pixels)
                    name_x1 = int(settings_dict.get('name_box_x', 70.0) * scale_x)
                    name_y1 = int(settings_dict.get('name_box_y', 25.0) * scale_y)
                    name_x2 = int((settings_dict.get('name_box_x', 70.0) + settings_dict.get('name_box_width', 90.0)) * scale_x)
                    name_y2 = int((settings_dict.get('name_box_y', 25.0) + settings_dict.get('name_box_height', 8.0)) * scale_y)
                    name_box_coords = (name_x1, name_y1, name_x2, name_y2)

                    # Extract roll OCR box coordinates (mm to pixels)
                    roll_x1 = int(settings_dict.get('roll_ocr_box_x', 70.0) * scale_x)
                    roll_y1 = int(settings_dict.get('roll_ocr_box_y', 35.0) * scale_y)
                    roll_x2 = int((settings_dict.get('roll_ocr_box_x', 70.0) + settings_dict.get('roll_ocr_box_width', 40.0)) * scale_x)
                    roll_y2 = int((settings_dict.get('roll_ocr_box_y', 35.0) + settings_dict.get('roll_ocr_box_height', 8.0)) * scale_y)
                    roll_ocr_box_coords = (roll_x1, roll_y1, roll_x2, roll_y2)

                    # Extract name from handwriting
                    name, name_conf = ocr_engine.extract_name(img, name_box_coords)
                    result.student_name = name if name else None
                    result.name_confidence = name_conf

                    # Extract roll number from handwriting
                    roll_ocr, roll_conf = ocr_engine.extract_roll_number(img, roll_ocr_box_coords)
                    result.ocr_roll_number = roll_ocr if roll_ocr else None
                    result.roll_ocr_confidence = roll_conf

                    logger.info(f"OCR extracted - Name: '{name}' (conf: {name_conf:.2f}), Roll: '{roll_ocr}' (conf: {roll_conf:.2f})")
            except Exception as e:
                logger.warning(f"OCR extraction failed for image {idx}: {e}")

        return result

    except Exception as e:
        logger.error(f"Error processing image {idx}: {e}")
        return None


class OMRProcessor:
    """Core OMR processing functionality"""

    @staticmethod
    def _calculate_roll_roi(
        image_shape: Tuple[int, int, int],
        roll_grid_x_mm: float,
        roll_grid_y_mm: float,
        roll_grid_width_mm: float,
        roll_grid_height_mm: float
    ) -> Optional[Tuple[int, int, int, int]]:
        """
        Calculate roll number ROI coordinates from template configuration

        Args:
            image_shape: Shape of the image (height, width, channels)
            roll_grid_x_mm: X position in millimeters
            roll_grid_y_mm: Y position in millimeters
            roll_grid_width_mm: Width in millimeters
            roll_grid_height_mm: Height in millimeters

        Returns:
            Tuple of (x1, y1, x2, y2) pixel coordinates or None if invalid
        """
        try:
            # If all values are zero or default, return None to use Config defaults
            if roll_grid_x_mm == 0.0 and roll_grid_y_mm == 0.0:
                return None

            img_height, img_width = image_shape[:2]

            # A4 paper dimensions in mm
            A4_WIDTH_MM = 210.0
            A4_HEIGHT_MM = 297.0

            # Calculate scale factors (pixels per mm)
            scale_x = img_width / A4_WIDTH_MM
            scale_y = img_height / A4_HEIGHT_MM

            # Convert mm to pixels
            x1 = int(roll_grid_x_mm * scale_x)
            y1 = int(roll_grid_y_mm * scale_y)
            x2 = int((roll_grid_x_mm + roll_grid_width_mm) * scale_x)
            y2 = int((roll_grid_y_mm + roll_grid_height_mm) * scale_y)

            # Validate coordinates are within image bounds
            if x1 < 0 or y1 < 0 or x2 > img_width or y2 > img_height:
                logger.warning(f"ROI coordinates out of bounds: ({x1},{y1},{x2},{y2}) for image {img_width}x{img_height}")
                return None

            logger.debug(f"Calculated roll ROI: ({x1}, {y1}, {x2}, {y2}) from mm ({roll_grid_x_mm}, {roll_grid_y_mm}, {roll_grid_width_mm}, {roll_grid_height_mm})")
            return (x1, y1, x2, y2)

        except Exception as e:
            logger.error(f"Error calculating roll ROI: {e}")
            return None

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
        num_rows: int = None,
        num_cols: int = None,
        roi_size: Tuple[int, int] = (680, 360),
        area_thresh: int = 50,
        aspect_ratio_range: Tuple[float, float] = (0.5, 1.6),
        enable_custom_grid: bool = False,
        row_configs: List[dict] = None
    ) -> Optional[str]:
        """
        Extract roll number from OMR sheet using position-based detection
        Supports custom alphanumeric character sets per row (INDUSTRIAL GRADE)

        Args:
            image: Input image (BGR)
            roi_coords: (x1, y1, x2, y2) coordinates of roll number region
            num_rows: Number of rows in roll number grid (defaults to Config.ROLLNO_ROWS)
            num_cols: Number of columns in roll number grid (defaults to Config.ROLLNO_COLS)
            roi_size: Target size for processing
            area_thresh: Minimum bubble area
            aspect_ratio_range: Valid aspect ratio range for bubbles
            enable_custom_grid: Enable custom character sets per row
            row_configs: List of row configuration dicts (for custom grids)

        Returns:
            Roll number string or None if detection fails
        """
        # Use Config defaults if not specified
        if num_rows is None:
            num_rows = Config.ROLLNO_ROWS
        if num_cols is None:
            num_cols = Config.ROLLNO_COLS

        # Build character mapping for custom grids
        character_mapping = {}
        if enable_custom_grid and row_configs:
            logger.info(f"[CUSTOM GRID] Using custom character sets for {len(row_configs)} rows")
            logger.info(f"[CUSTOM GRID] row_configs type: {type(row_configs)}, content: {row_configs}")
            for row_cfg in row_configs:
                row_idx = row_cfg.get('row_index', 0)
                char_set = row_cfg.get('character_set', '0123456789')
                character_mapping[row_idx] = char_set
                logger.info(f"[CUSTOM GRID] Row {row_idx}: {char_set}")
        else:
            logger.info(f"[CUSTOM GRID] NOT ENABLED - enable_custom_grid={enable_custom_grid}, row_configs={row_configs}")
            # Default: numeric (0-9) for all rows
            for row_idx in range(num_rows):
                character_mapping[row_idx] = '0123456789'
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

            # Calculate minimum bubbles needed (dynamic based on grid size)
            min_bubbles = max(num_rows * 3, 15)  # At least 3 bubbles per row or 15 minimum
            if len(bubbles) < min_bubbles:
                logger.warning(f"Insufficient bubbles detected: {len(bubbles)} < {min_bubbles}")
                return None

            # Cluster into rows using KMeans
            # Use simple Y-based grouping instead of K-means for more robustness
            # Group bubbles that are within 30 pixels of each other vertically
            bubbles_sorted_by_y = sorted(bubbles, key=lambda b: b['cy'])

            row_groups = []
            current_row = []
            last_cy = None

            for b in bubbles_sorted_by_y:
                if last_cy is None or abs(b['cy'] - last_cy) < 30:
                    current_row.append(b)
                    if last_cy is None:
                        last_cy = b['cy']
                else:
                    if len(current_row) >= 5:  # Only keep rows with enough bubbles
                        row_groups.append(current_row)
                    current_row = [b]
                    last_cy = b['cy']

            if current_row and len(current_row) >= 5:
                row_groups.append(current_row)

            # Take the configured number of rows with most bubbles
            row_groups = sorted(row_groups, key=lambda r: len(r), reverse=True)[:num_rows]
            # Sort by Y position
            row_groups = sorted(row_groups, key=lambda r: np.mean([b['cy'] for b in r]))

            # **FIX**: Keep only the top num_cols bubbles per row (by fill value)
            # This handles cases where extra noise bubbles are detected
            for row_group in row_groups:
                if len(row_group) > num_cols:
                    # Sort by fill value and keep only top num_cols
                    row_group[:] = sorted(row_group, key=lambda b: b['fill'], reverse=True)[:num_cols]

            # Assign row indices
            for row_idx, row_group in enumerate(row_groups):
                for b in row_group:
                    b['row'] = row_idx

            row_order = list(range(len(row_groups)))

            # Create grid - use POSITION-BASED column assignment instead of K-means
            # This handles cases where not all bubbles are detected in a row
            grid = [[None for _ in range(num_cols)] for _ in range(num_rows)]

            # SIMPLE PROXIMITY-BASED GROUPING - no K-means needed!
            # Group bubbles by X position proximity, then take top N groups
            all_x_positions = sorted([b['cx'] for b in bubbles])

            # Group bubbles that are within 30 pixels of each other horizontally
            column_groups = []
            current_group = [all_x_positions[0]]

            for x in all_x_positions[1:]:
                if x - current_group[-1] < 30:  # Same column
                    current_group.append(x)
                else:  # New column
                    column_groups.append(current_group)
                    current_group = [x]

            column_groups.append(current_group)

            # Take the median X position of each group as the column center
            column_centers = [np.median(group) for group in column_groups]

            # Sort by X position
            column_centers = sorted(column_centers)

            # Keep only the first num_cols columns (remove noise at the right edge)
            if len(column_centers) > num_cols:
                logger.info(f"[DEBUG] Found {len(column_centers)} column groups, keeping first {num_cols}")
                column_centers = column_centers[:num_cols]

            logger.info(f"[DEBUG] Proximity-based column centers: {[f'{x:.1f}' for x in column_centers]}")

            # Fallback if we don't have enough columns
            if len(column_centers) < num_cols:
                col_width = roi_size[0] / num_cols
                column_centers = [col_width * (i + 0.5) for i in range(num_cols)]
                logger.info(f"[DEBUG] Using uniform column centers (insufficient columns detected): {[f'{x:.1f}' for x in column_centers]}")

            # Assign each bubble to nearest column center
            for logical_row_idx in range(len(row_groups)):
                # Get bubbles in this row
                row_bubbles = [b for b in bubbles if b.get('row') == logical_row_idx]

                if not row_bubbles:
                    continue

                # **DEBUG**: Log raw bubble positions before column assignment
                logger.info(f"[DEBUG] Row {logical_row_idx} - Raw bubble X positions: {[b['cx'] for b in row_bubbles]}")

                # Assign each bubble to nearest column center
                for b in row_bubbles:
                    # Find nearest column center
                    distances = [abs(b['cx'] - center) for center in column_centers]
                    col_idx = distances.index(min(distances))

                    # col_idx is now the index of the nearest column center

                    # Place in grid (only if not already occupied)
                    if grid[logical_row_idx][col_idx] is None:
                        grid[logical_row_idx][col_idx] = b
                    else:
                        # Collision - keep the one with higher fill value
                        if b['fill'] > grid[logical_row_idx][col_idx]['fill']:
                            grid[logical_row_idx][col_idx] = b

            # Extract roll number digits with ROBUST multi-criteria detection
            # Strategy: Use multiple criteria to detect filled bubbles reliably
            # This handles various scenarios: strong fills, weak fills, poor scans

            roll_digits = []
            has_valid_digit = False

            for row_idx in range(num_rows):
                # Get all fill values for this row
                row_fills = []
                for col_idx in range(num_cols):
                    b = grid[row_idx][col_idx]
                    if b:
                        row_fills.append((col_idx, b['fill']))

                # **DEBUG**: Log all detected bubbles in this row
                logger.info(f"[DEBUG] Row {row_idx}: Detected bubbles at columns: {[col for col, _ in row_fills]}")
                logger.info(f"[DEBUG] Row {row_idx}: Fill values: {dict(row_fills)}")

                if not row_fills or len(row_fills) < 5:  # Need enough bubbles to compare
                    roll_digits.append('?')
                    logger.debug(f"Row {row_idx}: Insufficient bubbles ({len(row_fills)})")
                    continue

                # Find max fill and its digit
                max_col, max_fill = max(row_fills, key=lambda x: x[1])

                # Calculate statistics for this row
                fills = [f for c, f in row_fills]
                mean_fill = np.mean(fills)
                std_fill = np.std(fills) if len(fills) > 1 else 0

                # Calculate average of OTHER bubbles (excluding max)
                other_fills = [f for c, f in row_fills if c != max_col]
                avg_other_fill = np.mean(other_fills) if other_fills else 0

                # ULTRA-SENSITIVE DETECTION - Always pick the highest bubble in the row
                # This ensures we always get SOMETHING rather than "NOT_BUBBLED"
                is_filled = False
                reason = ""

                # Primary: If there's any significant difference, take it
                if avg_other_fill > 0:
                    ratio = max_fill / avg_other_fill
                    if ratio >= 1.05:  # Even 5% higher is considered filled
                        is_filled = True
                        reason = f"ratio {ratio:.2f}x"

                # Secondary: Any gap at all
                if len(fills) > 1:
                    sorted_fills = sorted(fills, reverse=True)
                    gap = sorted_fills[0] - sorted_fills[1]
                    if gap > 50:  # Even 50 pixel gap
                        is_filled = True
                        reason = f"gap {gap}"

                # Tertiary: Statistical (even 1 std)
                if std_fill > 0 and max_fill > mean_fill + std_fill:
                    is_filled = True
                    reason = f"outlier"

                # Fallback: ALWAYS pick highest if we have enough bubbles
                # This ensures we never return NOT_BUBBLED if there are bubbles detected
                if not is_filled and len(row_fills) >= 7:  # At least 7 bubbles in row
                    is_filled = True
                    reason = f"highest in row ({max_fill} pixels)"

                if is_filled:
                    # Map column index to actual character using character_mapping
                    char_set = character_mapping.get(row_idx, '0123456789')
                    logger.info(f"[CHAR MAPPING] Row {row_idx}: using char_set='{char_set}', max_col={max_col}")
                    if max_col < len(char_set):
                        detected_char = char_set[max_col]
                        roll_digits.append(detected_char)
                        has_valid_digit = True
                        logger.info(f"[CHAR MAPPING] Row {row_idx}: char='{detected_char}' from position {max_col} in '{char_set}'")
                    else:
                        roll_digits.append('?')
                        logger.warning(f"Row {row_idx}: column {max_col} out of range for character set '{char_set}'")
                else:
                    roll_digits.append('?')
                    logger.debug(f"Row {row_idx}: no clear selection (max={max_fill}, mean={mean_fill:.0f}, std={std_fill:.0f}) [SKIP]")

            result = ''.join(roll_digits)

            # If no valid digits detected or contains all ?, mark as not bubbled
            if not has_valid_digit or result.count('?') == len(roll_digits):
                logger.warning(f"Roll number not properly bubbled (weak/no marks detected)")
                return "NOT_BUBBLED"

            # If contains any ? marks, it's partially filled - also invalid
            if '?' in result:
                logger.warning(f"Roll number partially bubbled: {result}")
                return "NOT_BUBBLED"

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

    @staticmethod
    def detect_answers_advanced(
        image: np.ndarray,
        settings: ExamSettings,
        answer_key: List[str]
    ) -> List[StudentAnswer]:
        """
        Advanced answer detection with support for multiple question block types
        (Phase 2: Advanced Question Types)

        Args:
            image: Preprocessed image
            settings: Exam settings with question blocks
            answer_key: List of correct answers

        Returns:
            List of StudentAnswer objects with block-specific detection
        """
        try:
            # Check if advanced blocks are enabled
            if not settings.enable_advanced_blocks or not settings.question_blocks:
                # Fallback to legacy detection
                logger.info("Advanced blocks disabled, using legacy detection")
                detected_answers = OMRProcessor.detect_answers(
                    image,
                    Config.ROI_ANSWERS,
                    settings.total_questions
                )

                # Convert to StudentAnswer objects
                student_answers = []
                for q_num in range(1, settings.total_questions + 1):
                    idx_zero = q_num - 1
                    student_ans = detected_answers[idx_zero] if idx_zero < len(detected_answers) else "NULL"
                    correct_ans = answer_key[idx_zero] if idx_zero < len(answer_key) else "A"
                    is_correct, marks = calculate_marks(student_ans, correct_ans, settings)
                    section_name = settings.get_section_for_question(q_num)

                    answer_obj = StudentAnswer(
                        question_number=q_num,
                        student_answer=student_ans,
                        correct_answer=correct_ans,
                        is_correct=is_correct,
                        marks_awarded=marks,
                        section=section_name,
                        block_type=QuestionBlockType.GENERAL,
                        answer_data=None
                    )
                    student_answers.append(answer_obj)

                return student_answers

            # Advanced detection with multiple block types
            logger.info(f"Using advanced detection with {len(settings.question_blocks)} blocks")
            all_answers = []

            # Process each question block
            for block in settings.question_blocks:
                logger.info(f"Processing block: {block.block_type.value}, questions {block.start_question}-{block.end_question}")

                # Detect answers for this block
                block_answers = OMRProcessor._detect_block(image, block, settings, answer_key)
                all_answers.extend(block_answers)

            # Sort by question number
            all_answers.sort(key=lambda ans: ans.question_number)

            return all_answers

        except Exception as e:
            logger.error(f"Advanced answer detection failed: {e}")
            # Fallback to empty answers
            return [
                StudentAnswer(
                    question_number=q,
                    student_answer="NULL",
                    correct_answer=answer_key[q-1] if q-1 < len(answer_key) else "A",
                    is_correct=False,
                    marks_awarded=settings.marks_skipped,
                    section=settings.get_section_for_question(q),
                    block_type=QuestionBlockType.GENERAL,
                    answer_data=None
                )
                for q in range(1, settings.total_questions + 1)
            ]

    @staticmethod
    def _detect_block(
        image: np.ndarray,
        block: QuestionBlock,
        settings: ExamSettings,
        answer_key: List[str]
    ) -> List[StudentAnswer]:
        """
        Detect answers for a specific question block
        Routes to appropriate detector based on block type

        Args:
            image: Preprocessed image
            block: Question block configuration
            settings: Exam settings
            answer_key: List of correct answers

        Returns:
            List of StudentAnswer objects for this block
        """
        try:
            # Route to appropriate detector
            if block.block_type == QuestionBlockType.GENERAL:
                return OMRProcessor._detect_general_block(image, block, settings, answer_key)
            elif block.block_type == QuestionBlockType.NUMERICAL:
                return OMRProcessor._detect_numerical_block(image, block, settings, answer_key)
            elif block.block_type == QuestionBlockType.ALPHANUMERIC:
                return OMRProcessor._detect_alphanumeric_block(image, block, settings, answer_key)
            elif block.block_type == QuestionBlockType.Y_MATRIX:
                return OMRProcessor._detect_y_matrix_block(image, block, settings, answer_key)
            elif block.block_type == QuestionBlockType.X_MATRIX:
                return OMRProcessor._detect_x_matrix_block(image, block, settings, answer_key)
            else:
                logger.error(f"Unknown block type: {block.block_type}")
                return []

        except Exception as e:
            logger.error(f"Block detection failed for {block.block_type}: {e}")
            return []

    @staticmethod
    def _detect_general_block(
        image: np.ndarray,
        block: QuestionBlock,
        settings: ExamSettings,
        answer_key: List[str]
    ) -> List[StudentAnswer]:
        """
        Detect standard MCQ answers (A/B/C/D)
        Wrapper for existing detect_answers() logic

        Args:
            image: Preprocessed image
            block: Question block configuration
            settings: Exam settings
            answer_key: List of correct answers

        Returns:
            List of StudentAnswer objects
        """
        try:
            # Calculate ROI from block position
            roi_coords = OMRProcessor._calculate_block_roi(image.shape, block)
            if roi_coords is None:
                logger.warning("Failed to calculate ROI for GENERAL block, using default")
                roi_coords = Config.ROI_ANSWERS

            # Detect using existing logic
            num_questions = block.num_questions
            detected_answers = OMRProcessor.detect_answers(image, roi_coords, num_questions)

            # Convert to StudentAnswer objects
            student_answers = []
            for i, q_num in enumerate(range(block.start_question, block.end_question + 1)):
                student_ans = detected_answers[i] if i < len(detected_answers) else "NULL"
                correct_ans = answer_key[q_num - 1] if q_num - 1 < len(answer_key) else "A"
                is_correct, marks = calculate_marks(student_ans, correct_ans, settings)
                section_name = settings.get_section_for_question(q_num)

                answer_obj = StudentAnswer(
                    question_number=q_num,
                    student_answer=student_ans,
                    correct_answer=correct_ans,
                    is_correct=is_correct,
                    marks_awarded=marks,
                    section=section_name,
                    block_type=QuestionBlockType.GENERAL,
                    answer_data={'type': 'general', 'option': student_ans}
                )
                student_answers.append(answer_obj)

            return student_answers

        except Exception as e:
            logger.error(f"GENERAL block detection failed: {e}")
            return []

    @staticmethod
    def _detect_numerical_block(
        image: np.ndarray,
        block: QuestionBlock,
        settings: ExamSettings,
        answer_key: List[str]
    ) -> List[StudentAnswer]:
        """
        Detect numerical answers (multi-digit numbers)
        Reuses extract_rollno_digits() with numeric character set

        Args:
            image: Preprocessed image
            block: Question block configuration (config: num_digits, allow_decimal, tolerance)
            settings: Exam settings
            answer_key: List of correct answers

        Returns:
            List of StudentAnswer objects
        """
        try:
            # Get configuration
            num_digits = block.config.get('num_digits', 4)
            allow_decimal = block.config.get('allow_decimal', False)
            tolerance = block.config.get('tolerance', 0)

            # Calculate ROI from block position
            roi_coords = OMRProcessor._calculate_block_roi(image.shape, block)
            if roi_coords is None:
                logger.error("Failed to calculate ROI for NUMERICAL block")
                return []

            # Process each question in the block
            student_answers = []
            questions_per_row = block.num_questions

            # For simplicity, assume one numerical answer per question
            # Each question gets its own detection area within the block
            for q_idx, q_num in enumerate(range(block.start_question, block.end_question + 1)):
                # Extract numerical value using roll number detection logic
                # This assumes the block ROI contains all questions stacked vertically
                detected_number = OMRProcessor.extract_rollno_digits(
                    image,
                    roi_coords,
                    num_rows=num_digits,
                    num_cols=10,  # 0-9
                    enable_custom_grid=False,
                    row_configs=[]
                )

                # Handle detection result
                if detected_number and detected_number not in ["NOT_BUBBLED", "UNKNOWN", None]:
                    student_ans = detected_number
                else:
                    student_ans = "NULL"

                # Get correct answer and calculate marks
                correct_ans = answer_key[q_num - 1] if q_num - 1 < len(answer_key) else "0000"

                # For numerical answers, check with tolerance
                is_correct = False
                if student_ans != "NULL" and correct_ans != "NULL":
                    try:
                        student_val = float(student_ans)
                        correct_val = float(correct_ans)
                        is_correct = abs(student_val - correct_val) <= tolerance
                    except ValueError:
                        is_correct = (student_ans == correct_ans)

                marks = settings.marks_correct if is_correct else (settings.marks_skipped if student_ans == "NULL" else settings.marks_wrong)
                section_name = settings.get_section_for_question(q_num)

                answer_obj = StudentAnswer(
                    question_number=q_num,
                    student_answer=student_ans,
                    correct_answer=correct_ans,
                    is_correct=is_correct,
                    marks_awarded=marks,
                    section=section_name,
                    block_type=QuestionBlockType.NUMERICAL,
                    answer_data={
                        'type': 'numerical',
                        'value': student_ans,
                        'num_digits': num_digits,
                        'tolerance': tolerance
                    }
                )
                student_answers.append(answer_obj)

            return student_answers

        except Exception as e:
            logger.error(f"NUMERICAL block detection failed: {e}")
            return []

    @staticmethod
    def _detect_alphanumeric_block(
        image: np.ndarray,
        block: QuestionBlock,
        settings: ExamSettings,
        answer_key: List[str]
    ) -> List[StudentAnswer]:
        """
        Detect alphanumeric answers (mixed letters and numbers)
        Similar to numerical but with custom character set

        Args:
            image: Preprocessed image
            block: Question block configuration (config: num_positions, character_set)
            settings: Exam settings
            answer_key: List of correct answers

        Returns:
            List of StudentAnswer objects
        """
        try:
            # Get configuration
            num_positions = block.config.get('num_positions', 4)
            character_set = block.config.get('character_set', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')

            # Calculate ROI from block position
            roi_coords = OMRProcessor._calculate_block_roi(image.shape, block)
            if roi_coords is None:
                logger.error("Failed to calculate ROI for ALPHANUMERIC block")
                return []

            # Create row configs with custom character set
            row_configs = [
                {'row_index': i, 'character_set': character_set}
                for i in range(num_positions)
            ]

            # Process each question in the block
            student_answers = []

            for q_idx, q_num in enumerate(range(block.start_question, block.end_question + 1)):
                # Extract alphanumeric value using roll number detection with custom charset
                detected_value = OMRProcessor.extract_rollno_digits(
                    image,
                    roi_coords,
                    num_rows=num_positions,
                    num_cols=len(character_set),
                    enable_custom_grid=True,
                    row_configs=row_configs
                )

                # Handle detection result
                if detected_value and detected_value not in ["NOT_BUBBLED", "UNKNOWN", None]:
                    student_ans = detected_value
                else:
                    student_ans = "NULL"

                # Get correct answer and calculate marks
                correct_ans = answer_key[q_num - 1] if q_num - 1 < len(answer_key) else "AAAA"
                is_correct = (student_ans == correct_ans)
                marks = settings.marks_correct if is_correct else (settings.marks_skipped if student_ans == "NULL" else settings.marks_wrong)
                section_name = settings.get_section_for_question(q_num)

                answer_obj = StudentAnswer(
                    question_number=q_num,
                    student_answer=student_ans,
                    correct_answer=correct_ans,
                    is_correct=is_correct,
                    marks_awarded=marks,
                    section=section_name,
                    block_type=QuestionBlockType.ALPHANUMERIC,
                    answer_data={
                        'type': 'alphanumeric',
                        'value': student_ans,
                        'num_positions': num_positions,
                        'character_set': character_set
                    }
                )
                student_answers.append(answer_obj)

            return student_answers

        except Exception as e:
            logger.error(f"ALPHANUMERIC block detection failed: {e}")
            return []

    @staticmethod
    def _detect_y_matrix_block(
        image: np.ndarray,
        block: QuestionBlock,
        settings: ExamSettings,
        answer_key: List[str]
    ) -> List[StudentAnswer]:
        """
        Detect True/False matrix answers (binary choice per statement)

        Args:
            image: Preprocessed image
            block: Question block configuration (config: num_statements, labels)
            settings: Exam settings
            answer_key: List of correct answers

        Returns:
            List of StudentAnswer objects
        """
        try:
            # Get configuration
            num_statements = block.config.get('num_statements', 4)
            labels = block.config.get('labels', ['True', 'False'])

            # Calculate ROI from block position
            roi_coords = OMRProcessor._calculate_block_roi(image.shape, block)
            if roi_coords is None:
                logger.error("Failed to calculate ROI for Y_MATRIX block")
                return []

            # Extract ROI
            x1, y1, x2, y2 = roi_coords
            roi = image[y1:y2, x1:x2]

            # Preprocess
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)

            # Find bubbles
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Filter bubbles by area and circularity
            bubbles = []
            for c in contours:
                area = cv2.contourArea(c)
                if Config.BUBBLE_AREA_MIN < area < Config.BUBBLE_AREA_MAX:
                    x, y, w, h = cv2.boundingRect(c)
                    bubbles.append({
                        'cx': x + w // 2,
                        'cy': y + h // 2,
                        'rect': (x, y, w, h)
                    })

            # Group into rows (statements)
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

            # Detect answers for each statement (row)
            detected_answers = []
            for row in row_groups[:num_statements]:
                row_sorted = sorted(row, key=lambda b: b['cx'])

                if len(row_sorted) >= 2:
                    # Count pixels in each bubble
                    pixel_counts = []
                    for b in row_sorted[:2]:  # Only check first 2 (True/False)
                        x, y, w, h = b['rect']
                        bubble_roi = thresh[y:y + h, x:x + w]
                        pixel_counts.append(cv2.countNonZero(bubble_roi))

                    # Find filled bubble
                    max_idx = pixel_counts.index(max(pixel_counts))
                    detected_answers.append(labels[max_idx])
                else:
                    detected_answers.append('NULL')

            # Pad if needed
            while len(detected_answers) < num_statements:
                detected_answers.append('NULL')

            # Create StudentAnswer (single answer for entire matrix)
            q_num = block.start_question
            student_ans = ','.join([ans[0] for ans in detected_answers])  # "T,F,T,F"
            correct_ans = answer_key[q_num - 1] if q_num - 1 < len(answer_key) else ','.join(['T'] * num_statements)
            is_correct = (student_ans == correct_ans)
            marks = settings.marks_correct if is_correct else (settings.marks_skipped if 'NULL' in student_ans else settings.marks_wrong)
            section_name = settings.get_section_for_question(q_num)

            answer_obj = StudentAnswer(
                question_number=q_num,
                student_answer=student_ans,
                correct_answer=correct_ans,
                is_correct=is_correct,
                marks_awarded=marks,
                section=section_name,
                block_type=QuestionBlockType.Y_MATRIX,
                answer_data={
                    'type': 'y_matrix',
                    'answers': detected_answers,
                    'num_statements': num_statements,
                    'labels': labels
                }
            )

            return [answer_obj]

        except Exception as e:
            logger.error(f"Y_MATRIX block detection failed: {e}")
            return []

    @staticmethod
    def _detect_x_matrix_block(
        image: np.ndarray,
        block: QuestionBlock,
        settings: ExamSettings,
        answer_key: List[str]
    ) -> List[StudentAnswer]:
        """
        Detect matrix matching answers (rows → columns mapping)
        Example: A→P, B→Q, C→R, D→S

        Args:
            image: Preprocessed image
            block: Question block configuration (config: num_rows, num_options, scoring_mode)
            settings: Exam settings
            answer_key: List of correct answers

        Returns:
            List of StudentAnswer objects
        """
        try:
            # Get configuration
            num_rows = block.config.get('num_rows', 4)  # A, B, C, D
            num_options = block.config.get('num_options', 4)  # P, Q, R, S
            scoring_mode = block.config.get('scoring_mode', 'all')  # 'all' or 'each'

            # Calculate ROI from block position
            roi_coords = OMRProcessor._calculate_block_roi(image.shape, block)
            if roi_coords is None:
                logger.error("Failed to calculate ROI for X_MATRIX block")
                return []

            # Extract ROI
            x1, y1, x2, y2 = roi_coords
            roi = image[y1:y2, x1:x2]

            # Preprocess
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)

            # Find bubbles
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Filter bubbles
            bubbles = []
            for c in contours:
                area = cv2.contourArea(c)
                if Config.BUBBLE_AREA_MIN < area < Config.BUBBLE_AREA_MAX:
                    x, y, w, h = cv2.boundingRect(c)
                    bubbles.append({
                        'cx': x + w // 2,
                        'cy': y + h // 2,
                        'rect': (x, y, w, h)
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

            # Detect mapping for each row
            row_labels = ['A', 'B', 'C', 'D']
            col_labels = ['P', 'Q', 'R', 'S']
            detected_mappings = {}

            for row_idx, row in enumerate(row_groups[:num_rows]):
                row_sorted = sorted(row, key=lambda b: b['cx'])

                if len(row_sorted) >= num_options:
                    # Count pixels in each bubble
                    pixel_counts = []
                    for b in row_sorted[:num_options]:
                        x, y, w, h = b['rect']
                        bubble_roi = thresh[y:y + h, x:x + w]
                        pixel_counts.append(cv2.countNonZero(bubble_roi))

                    # Find filled bubble
                    max_idx = pixel_counts.index(max(pixel_counts))
                    detected_mappings[row_labels[row_idx]] = col_labels[max_idx]
                else:
                    detected_mappings[row_labels[row_idx]] = 'NULL'

            # Create answer string (e.g., "A:P,B:Q,C:R,D:S")
            q_num = block.start_question
            student_ans = ','.join([f"{k}:{v}" for k, v in sorted(detected_mappings.items())])
            correct_ans = answer_key[q_num - 1] if q_num - 1 < len(answer_key) else "A:P,B:Q,C:R,D:S"

            # Calculate correctness
            if scoring_mode == 'all':
                # All mappings must be correct
                is_correct = (student_ans == correct_ans)
            else:  # 'each'
                # Count partial matches
                correct_dict = dict(item.split(':') for item in correct_ans.split(','))
                matches = sum(1 for k, v in detected_mappings.items() if correct_dict.get(k) == v)
                is_correct = (matches == num_rows)

            marks = settings.marks_correct if is_correct else (settings.marks_skipped if 'NULL' in student_ans else settings.marks_wrong)
            section_name = settings.get_section_for_question(q_num)

            answer_obj = StudentAnswer(
                question_number=q_num,
                student_answer=student_ans,
                correct_answer=correct_ans,
                is_correct=is_correct,
                marks_awarded=marks,
                section=section_name,
                block_type=QuestionBlockType.X_MATRIX,
                answer_data={
                    'type': 'x_matrix',
                    'answers': detected_mappings,
                    'num_rows': num_rows,
                    'num_options': num_options,
                    'scoring_mode': scoring_mode
                }
            )

            return [answer_obj]

        except Exception as e:
            logger.error(f"X_MATRIX block detection failed: {e}")
            return []

    @staticmethod
    def _calculate_block_roi(
        image_shape: Tuple[int, int, int],
        block: QuestionBlock
    ) -> Optional[Tuple[int, int, int, int]]:
        """
        Calculate ROI coordinates from question block position

        Args:
            image_shape: Shape of the image (height, width, channels)
            block: Question block with position in millimeters

        Returns:
            Tuple of (x1, y1, x2, y2) pixel coordinates or None if invalid
        """
        try:
            img_height, img_width = image_shape[:2]

            # A4 paper dimensions in mm
            A4_WIDTH_MM = 210.0
            A4_HEIGHT_MM = 297.0

            # Calculate scale factors (pixels per mm)
            scale_x = img_width / A4_WIDTH_MM
            scale_y = img_height / A4_HEIGHT_MM

            # Convert mm to pixels
            x1 = int(block.x * scale_x)
            y1 = int(block.y * scale_y)
            x2 = int((block.x + block.width) * scale_x)
            y2 = int((block.y + block.height) * scale_y)

            # Validate coordinates are within image bounds
            if x1 < 0 or y1 < 0 or x2 > img_width or y2 > img_height:
                logger.warning(f"Block ROI out of bounds: ({x1},{y1},{x2},{y2}) for image {img_width}x{img_height}")
                return None

            logger.debug(f"Calculated block ROI: ({x1}, {y1}, {x2}, {y2})")
            return (x1, y1, x2, y2)

        except Exception as e:
            logger.error(f"Error calculating block ROI: {e}")
            return None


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
    checkpoint_save = pyqtSignal(int, int, int)  # processed, failed, current_position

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
        self._is_paused = False

    def cancel(self):
        """Cancel the scanning operation"""
        self._is_cancelled = True
        logger.info("Scan operation cancelled by user")

    def pause(self):
        """Pause the scanning operation"""
        self._is_paused = True
        logger.info("Scan operation paused by user")

    def resume(self):
        """Resume the scanning operation"""
        self._is_paused = False
        logger.info("Scan operation resumed by user")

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
                    # Check for pause
                    while self._is_paused and not self._is_cancelled:
                        time.sleep(0.1)  # Sleep briefly while paused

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
                            current_position = processed + failed

                            # Update progress for each sheet
                            self.progress_update.emit(
                                processed,
                                total,
                                f"Processing sheet {processed}/{total} - Roll: {result.roll_number}"
                            )

                            # Emit checkpoint signal every 50 sheets
                            if current_position % 50 == 0:
                                self.checkpoint_save.emit(processed, failed, current_position)
                                logger.info(f"Checkpoint trigger at position {current_position}")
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
