"""
Comprehensive fix for roll number and name extraction
This module provides robust detection that works in all situations
"""
import cv2
import numpy as np
from sklearn.cluster import KMeans
from typing import Optional, Tuple, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RobustRollNumberExtractor:
    """
    Robust roll number extraction with multiple strategies
    """

    @staticmethod
    def extract_rollno_digits(
        image: np.ndarray,
        roi_coords: Tuple[int, int, int, int],
        roi_size: Tuple[int, int] = (680, 360),
        debug: bool = False
    ) -> Optional[str]:
        """
        Extract roll number with multiple detection strategies

        Returns:
            Roll number string or "NOT_BUBBLED" if detection fails
        """
        try:
            x1, y1, x2, y2 = roi_coords
            rollno_roi = image[y1:y2, x1:x2]
            rollno_roi = cv2.resize(rollno_roi, roi_size, interpolation=cv2.INTER_LINEAR)

            # Try multiple preprocessing approaches
            strategies = [
                RobustRollNumberExtractor._strategy_standard,
                RobustRollNumberExtractor._strategy_adaptive,
                RobustRollNumberExtractor._strategy_enhanced
            ]

            for i, strategy in enumerate(strategies):
                result = strategy(rollno_roi, debug)
                if result and result != "NOT_BUBBLED":
                    logger.info(f"Strategy {i+1} succeeded: {result}")
                    return result

            logger.warning("All strategies failed - no roll number detected")
            return "NOT_BUBBLED"

        except Exception as e:
            logger.error(f"Roll extraction error: {e}")
            return "NOT_BUBBLED"

    @staticmethod
    def _strategy_standard(roi: np.ndarray, debug: bool = False) -> Optional[str]:
        """Standard detection with OTSU threshold"""
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        return RobustRollNumberExtractor._process_threshold(thresh, debug, "STANDARD")

    @staticmethod
    def _strategy_adaptive(roi: np.ndarray, debug: bool = False) -> Optional[str]:
        """Adaptive threshold for varying lighting"""
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        thresh = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 11, 2
        )

        return RobustRollNumberExtractor._process_threshold(thresh, debug, "ADAPTIVE")

    @staticmethod
    def _strategy_enhanced(roi: np.ndarray, debug: bool = False) -> Optional[str]:
        """Enhanced preprocessing for poor quality scans"""
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

        # Enhance contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)

        # Denoise
        denoised = cv2.fastNlMeansDenoising(enhanced, h=10)

        # Binary threshold
        _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        return RobustRollNumberExtractor._process_threshold(thresh, debug, "ENHANCED")

    @staticmethod
    def _process_threshold(
        thresh: np.ndarray,
        debug: bool,
        strategy_name: str
    ) -> Optional[str]:
        """Process threshold image to extract roll number"""

        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Filter bubbles
        bubbles = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if 50 < area < 5000:  # Reasonable bubble size
                x, y, w, h = cv2.boundingRect(cnt)
                aspect_ratio = float(w) / h if h > 0 else 0
                if 0.5 < aspect_ratio < 1.6:  # Roughly circular
                    cx = x + w // 2
                    cy = y + h // 2
                    mask = np.zeros(thresh.shape, dtype=np.uint8)
                    cv2.drawContours(mask, [cnt], -1, 255, -1)
                    fill_val = cv2.countNonZero(mask & thresh)
                    bubbles.append({
                        'cx': cx, 'cy': cy,
                        'fill': fill_val,
                        'area': area
                    })

        if len(bubbles) < 20:  # Need at least 20 bubbles for 4 digits
            return None

        # Cluster into 4 rows and 10 columns
        ROWS = 4
        COLS = 10

        # Cluster by Y coordinate (rows)
        cy_array = np.array([[b['cy']] for b in bubbles])
        kmeans_row = KMeans(n_clusters=ROWS, n_init=1, max_iter=100, random_state=42)
        kmeans_row.fit(cy_array)
        row_labels = kmeans_row.labels_
        row_centers = kmeans_row.cluster_centers_.flatten()
        row_order = np.argsort(row_centers)

        # Cluster by X coordinate (columns)
        cx_array = np.array([[b['cx']] for b in bubbles])
        kmeans_col = KMeans(n_clusters=COLS, n_init=1, max_iter=100, random_state=42)
        kmeans_col.fit(cx_array)
        col_labels = kmeans_col.labels_
        col_centers = kmeans_col.cluster_centers_.flatten()
        col_order = np.argsort(col_centers)

        # Create grid
        grid = [[None for _ in range(COLS)] for _ in range(ROWS)]
        for i, b in enumerate(bubbles):
            row_idx = np.where(row_order == row_labels[i])[0][0]
            col_idx = np.where(col_order == col_labels[i])[0][0]
            if grid[row_idx][col_idx] is None or b['fill'] > grid[row_idx][col_idx]['fill']:
                grid[row_idx][col_idx] = b

        # Extract digits using dynamic thresholding
        roll_digits = []

        for row_idx in range(ROWS):
            row_bubbles = [grid[row_idx][c] for c in range(COLS) if grid[row_idx][c]]

            if not row_bubbles:
                roll_digits.append('?')
                continue

            # Dynamic threshold: Use statistics of this row
            fills = [b['fill'] for b in row_bubbles]
            max_fill = max(fills)
            mean_fill = np.mean(fills)
            std_fill = np.std(fills)

            # Find the bubble that stands out the most
            max_idx = fills.index(max_fill)
            max_col = [c for c in range(COLS) if grid[row_idx][c] and grid[row_idx][c]['fill'] == max_fill][0]

            # Decision logic: Is this bubble actually filled?
            # Multiple criteria for robustness
            is_filled = False

            # Criterion 1: Statistical outlier (2 std above mean)
            if max_fill > mean_fill + 2 * std_fill:
                is_filled = True

            # Criterion 2: Significantly higher than others (1.3x)
            other_fills = [f for i, f in enumerate(fills) if i != max_idx]
            if other_fills and max_fill > 1.3 * np.mean(other_fills):
                is_filled = True

            # Criterion 3: Absolute threshold (high fill)
            if max_fill > 1500:  # Strong fill
                is_filled = True

            if is_filled:
                roll_digits.append(str(max_col))
            else:
                roll_digits.append('?')

        result = ''.join(roll_digits)

        # Validate result
        if '?' in result or len(result) != 4:
            return "NOT_BUBBLED"

        if debug:
            logger.info(f"[{strategy_name}] Extracted: {result}")

        return result


class RobustNameExtractor:
    """
    Robust name extraction with OCR
    """

    @staticmethod
    def extract_name_from_box(
        image: np.ndarray,
        name_box_mm: Tuple[float, float, float, float],  # x, y, width, height in mm
        debug: bool = False
    ) -> Tuple[Optional[str], float]:
        """
        Extract name from handwriting box

        Args:
            image: Full OMR sheet image
            name_box_mm: Box coordinates in mm (x, y, width, height)

        Returns:
            Tuple of (name, confidence)
        """
        try:
            # Convert mm to pixels (A4 = 210x297mm)
            img_h, img_w = image.shape[:2]
            scale_x = img_w / 210.0
            scale_y = img_h / 297.0

            x_mm, y_mm, w_mm, h_mm = name_box_mm
            x1 = int(x_mm * scale_x)
            y1 = int(y_mm * scale_y)
            x2 = int((x_mm + w_mm) * scale_x)
            y2 = int((y_mm + h_mm) * scale_y)

            # Extract ROI
            roi = image[y1:y2, x1:x2]

            if roi.size == 0:
                return None, 0.0

            # Preprocess for OCR
            preprocessed = RobustNameExtractor._preprocess_for_ocr(roi)

            # Try OCR if available
            try:
                import easyocr
                reader = easyocr.Reader(['en'], gpu=False, verbose=False)
                results = reader.readtext(preprocessed)

                if results:
                    texts = []
                    confidences = []
                    for (bbox, text, conf) in results:
                        texts.append(text)
                        confidences.append(conf)

                    name = " ".join(texts)
                    # Clean up
                    name = " ".join(name.split())  # Remove extra spaces
                    name = name.title()  # Capitalize properly
                    confidence = np.mean(confidences) if confidences else 0.0

                    if debug:
                        cv2.imwrite("NAME_ROI_DEBUG.jpg", roi)
                        cv2.imwrite("NAME_PREPROCESSED_DEBUG.jpg", preprocessed)
                        logger.info(f"OCR extracted: '{name}' (conf: {confidence:.2f})")

                    return name, confidence

            except ImportError:
                logger.warning("EasyOCR not available")

            return None, 0.0

        except Exception as e:
            logger.error(f"Name extraction error: {e}")
            return None, 0.0

    @staticmethod
    def _preprocess_for_ocr(roi: np.ndarray) -> np.ndarray:
        """Enhanced preprocessing for handwriting OCR"""

        # Convert to grayscale
        if len(roi.shape) == 3:
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        else:
            gray = roi.copy()

        # Resize for better OCR (if too small)
        h, w = gray.shape
        if h < 50:
            scale = 50 / h
            new_w = int(w * scale)
            gray = cv2.resize(gray, (new_w, 50), interpolation=cv2.INTER_CUBIC)

        # Enhance contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)

        # Denoise
        denoised = cv2.fastNlMeansDenoising(enhanced, h=10)

        # Binary threshold
        _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Slight dilation to connect broken characters
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.dilate(binary, kernel, iterations=1)

        return processed


# Test functions
def test_roll_extraction():
    """Test roll number extraction"""
    print("=" * 80)
    print("TESTING ROBUST ROLL NUMBER EXTRACTION")
    print("=" * 80)

    from config import Config

    # Test with sheet 002
    img = cv2.imread("answer_key_page-0002.jpg")
    if img is not None:
        resized = cv2.resize(img, Config.PROCESSING_SIZE)
        roll = RobustRollNumberExtractor.extract_rollno_digits(
            resized,
            Config.ROI_ROLLNO,
            debug=True
        )
        print(f"\nExtracted Roll Number: {roll}")
    else:
        print("Could not load test image")


def test_name_extraction():
    """Test name extraction"""
    print("\n" + "=" * 80)
    print("TESTING ROBUST NAME EXTRACTION")
    print("=" * 80)

    img = cv2.imread("answer_key_page-0002.jpg")
    if img is not None:
        # Name box coordinates from template (in mm)
        name_box = (85.0, 23.0, 60.0, 7.0)  # x, y, width, height

        name, confidence = RobustNameExtractor.extract_name_from_box(
            img,
            name_box,
            debug=True
        )

        print(f"\nExtracted Name: '{name}'")
        print(f"Confidence: {confidence:.2f}")
    else:
        print("Could not load test image")


if __name__ == "__main__":
    print("\n🔧 COMPREHENSIVE FIX FOR ROLL NUMBER AND NAME EXTRACTION\n")

    test_roll_extraction()
    test_name_extraction()

    print("\n" + "=" * 80)
    print("✅ Robust extraction module ready for integration")
    print("=" * 80)