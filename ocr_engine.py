"""
OCR Engine for Handwriting Recognition
Detects handwritten names and roll numbers from OMR sheets
"""
import cv2
import numpy as np
from typing import Optional, Tuple
import logging

# Setup logging
logger = logging.getLogger(__name__)

# Try to import EasyOCR
try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False
    logger.warning("EasyOCR not available. Install with: pip install easyocr")


class OCREngine:
    """Handwriting recognition engine using EasyOCR"""

    def __init__(self, languages=['en'], gpu=False):
        """
        Initialize OCR engine

        Args:
            languages: List of language codes (e.g., ['en'] for English)
            gpu: Whether to use GPU acceleration (requires CUDA)
        """
        self.reader = None
        self.languages = languages
        self.gpu = gpu

        if EASYOCR_AVAILABLE:
            try:
                logger.info(f"Initializing EasyOCR with languages: {languages}")
                print(f"⏳ Loading OCR engine... (first time may take 1-2 minutes)")
                self.reader = easyocr.Reader(
                    languages,
                    gpu=gpu,
                    verbose=False,
                    download_enabled=True,  # Auto-download models if needed
                    model_storage_directory=None,  # Use default
                    user_network_directory=None,   # Use default
                )
                logger.info("EasyOCR initialized successfully")
                print("✅ OCR engine loaded successfully!")
            except Exception as e:
                logger.error(f"Failed to initialize EasyOCR: {e}")
                self.reader = None
        else:
            logger.warning("EasyOCR not available")

    def is_available(self) -> bool:
        """Check if OCR engine is ready to use"""
        return self.reader is not None

    def extract_text_from_roi(
        self,
        image: np.ndarray,
        roi_coords: Tuple[int, int, int, int],
        preprocess: bool = True
    ) -> Tuple[str, float]:
        """
        Extract text from a specific region of interest

        Args:
            image: Input image (BGR format)
            roi_coords: (x1, y1, x2, y2) coordinates of ROI
            preprocess: Whether to preprocess the image

        Returns:
            Tuple of (detected_text, confidence_score)
        """
        if not self.is_available():
            return "", 0.0

        try:
            # Extract ROI
            x1, y1, x2, y2 = roi_coords
            roi = image[y1:y2, x1:x2]

            if roi.size == 0:
                logger.warning("Empty ROI provided")
                return "", 0.0

            # Preprocess if requested
            if preprocess:
                roi = self._preprocess_for_ocr(roi)

            # Perform OCR
            results = self.reader.readtext(roi)

            if not results:
                return "", 0.0

            # Combine all detected text and calculate average confidence
            texts = []
            confidences = []

            for (bbox, text, conf) in results:
                texts.append(text)
                confidences.append(conf)

            combined_text = " ".join(texts)
            avg_confidence = np.mean(confidences) if confidences else 0.0

            logger.info(f"OCR extracted: '{combined_text}' with confidence {avg_confidence:.2f}")

            return combined_text, float(avg_confidence)

        except Exception as e:
            logger.error(f"OCR extraction error: {e}")
            return "", 0.0

    def extract_name(
        self,
        image: np.ndarray,
        name_box_coords: Tuple[int, int, int, int]
    ) -> Tuple[str, float]:
        """
        Extract student name from handwriting

        Args:
            image: Input image (BGR)
            name_box_coords: Coordinates of name box (x1, y1, x2, y2)

        Returns:
            Tuple of (name, confidence)
        """
        text, confidence = self.extract_text_from_roi(image, name_box_coords, preprocess=True)

        # Post-process name (capitalize, remove extra spaces)
        if text:
            text = " ".join(text.split())  # Remove extra spaces
            text = text.title()  # Capitalize properly

        return text, confidence

    def extract_roll_number(
        self,
        image: np.ndarray,
        roll_box_coords: Tuple[int, int, int, int]
    ) -> Tuple[str, float]:
        """
        Extract roll number from handwriting

        Args:
            image: Input image (BGR)
            roll_box_coords: Coordinates of roll number box (x1, y1, x2, y2)

        Returns:
            Tuple of (roll_number, confidence)
        """
        text, confidence = self.extract_text_from_roi(image, roll_box_coords, preprocess=True)

        # Post-process roll number (remove spaces, keep alphanumeric only)
        if text:
            text = "".join(c for c in text if c.isalnum())
            text = text.upper()  # Uppercase for consistency

        return text, confidence

    def _preprocess_for_ocr(self, roi: np.ndarray) -> np.ndarray:
        """
        Preprocess ROI for better OCR accuracy

        Args:
            roi: Input ROI image

        Returns:
            Preprocessed image
        """
        try:
            # Convert to grayscale if not already
            if len(roi.shape) == 3:
                gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            else:
                gray = roi.copy()

            # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)

            # Denoise
            denoised = cv2.fastNlMeansDenoising(enhanced, h=10)

            # Threshold for better contrast
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # Dilate slightly to connect broken characters
            kernel = np.ones((2, 2), np.uint8)
            processed = cv2.dilate(thresh, kernel, iterations=1)

            return processed

        except Exception as e:
            logger.error(f"Preprocessing error: {e}")
            return roi

    def validate_roll_number(self, roll_number: str, expected_length: int = 4) -> bool:
        """
        Validate extracted roll number

        Args:
            roll_number: Extracted roll number
            expected_length: Expected length of roll number

        Returns:
            True if valid format
        """
        if not roll_number:
            return False

        # Check if alphanumeric
        if not roll_number.isalnum():
            return False

        # Check length (allow ±1 tolerance)
        if abs(len(roll_number) - expected_length) > 1:
            return False

        return True

    def get_detection_quality(self, confidence: float) -> str:
        """
        Categorize detection quality based on confidence

        Args:
            confidence: Confidence score (0.0 to 1.0)

        Returns:
            Quality string: "High", "Medium", "Low"
        """
        if confidence >= 0.8:
            return "High"
        elif confidence >= 0.5:
            return "Medium"
        else:
            return "Low"


# Global OCR engine instance (lazy initialization)
_ocr_engine: Optional[OCREngine] = None


def get_ocr_engine() -> OCREngine:
    """
    Get global OCR engine instance (singleton pattern)

    Returns:
        OCREngine instance
    """
    global _ocr_engine

    if _ocr_engine is None:
        _ocr_engine = OCREngine(languages=['en'], gpu=False)

    return _ocr_engine


def is_ocr_available() -> bool:
    """Check if OCR functionality is available"""
    return EASYOCR_AVAILABLE
