"""
Image Preprocessing Module for Smart Scan OMR System
Handles auto-rotation, deskewing, perspective correction, and quality enhancement

Author: Phase 1 Implementation
Date: 2025-10-17
"""

import cv2
import numpy as np
from typing import Tuple, Optional
import imutils
from dataclasses import dataclass


@dataclass
class PreprocessingResult:
    """Result of image preprocessing operation"""
    image: np.ndarray
    rotation_angle: float = 0.0
    skew_angle: float = 0.0
    perspective_corrected: bool = False
    quality_enhanced: bool = False
    confidence: float = 1.0


class ImagePreprocessor:
    """
    Advanced image preprocessing for OMR sheets
    Handles rotation, skew correction, perspective correction, and quality enhancement
    """

    def __init__(self,
                 enable_auto_rotation: bool = True,
                 enable_deskew: bool = True,
                 enable_perspective: bool = True,
                 enable_quality_enhancement: bool = True,
                 max_skew_angle: float = 15.0):
        """
        Initialize the image preprocessor

        Args:
            enable_auto_rotation: Enable automatic rotation detection (90/180/270 degrees)
            enable_deskew: Enable skew correction (minor tilts)
            enable_perspective: Enable perspective correction for camera images
            enable_quality_enhancement: Enable CLAHE and noise reduction
            max_skew_angle: Maximum skew angle to correct (degrees)
        """
        self.enable_auto_rotation = enable_auto_rotation
        self.enable_deskew = enable_deskew
        self.enable_perspective = enable_perspective
        self.enable_quality_enhancement = enable_quality_enhancement
        self.max_skew_angle = max_skew_angle

    def preprocess(self, image: np.ndarray) -> PreprocessingResult:
        """
        Apply all preprocessing steps to an image

        Args:
            image: Input image (BGR or grayscale)

        Returns:
            PreprocessingResult with processed image and metadata
        """
        result = PreprocessingResult(image=image.copy())

        # Step 1: Auto-rotation (90/180/270 degrees)
        if self.enable_auto_rotation:
            rotated, angle = self.auto_rotate(result.image)
            if angle != 0:
                result.image = rotated
                result.rotation_angle = angle

        # Step 2: Deskew (minor tilts)
        if self.enable_deskew:
            deskewed, skew = self.deskew(result.image)
            if abs(skew) > 0.5:  # Only if skew is significant
                result.image = deskewed
                result.skew_angle = skew

        # Step 3: Perspective correction (for camera images)
        if self.enable_perspective:
            corrected, success = self.perspective_correct(result.image)
            if success:
                result.image = corrected
                result.perspective_corrected = True

        # Step 4: Quality enhancement
        if self.enable_quality_enhancement:
            enhanced = self.enhance_quality(result.image)
            result.image = enhanced
            result.quality_enhanced = True

        # Calculate overall confidence
        result.confidence = self._calculate_confidence(result)

        return result

    def auto_rotate(self, image: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Detect and correct 90/180/270 degree rotations

        Args:
            image: Input image

        Returns:
            Tuple of (rotated_image, rotation_angle)
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Use Hough Line Transform to detect dominant angles
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)

        if lines is None or len(lines) == 0:
            return image, 0.0

        # Collect angles
        angles = []
        for line in lines[:50]:  # Check first 50 lines
            rho, theta = line[0]
            angle = np.degrees(theta)
            angles.append(angle)

        # Find the dominant angle
        angles = np.array(angles)

        # Check for 90-degree rotations
        # 0° (normal), 90° (CCW), 180° (upside down), 270° (CW)
        bins = [0, 45, 90, 135, 180]
        hist, _ = np.histogram(angles, bins=bins)

        # Determine rotation needed
        dominant_bin = np.argmax(hist)

        if dominant_bin == 0:  # Normal orientation
            return image, 0.0
        elif dominant_bin == 1:  # 90° CCW rotation detected
            rotated = imutils.rotate_bound(image, 90)
            return rotated, 90.0
        elif dominant_bin == 2:  # 180° rotation detected
            rotated = imutils.rotate_bound(image, 180)
            return rotated, 180.0
        elif dominant_bin == 3:  # 270° CCW (or 90° CW) rotation detected
            rotated = imutils.rotate_bound(image, 270)
            return rotated, 270.0

        return image, 0.0

    def deskew(self, image: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Correct minor skew/tilt in the image using projection profile

        Args:
            image: Input image

        Returns:
            Tuple of (deskewed_image, skew_angle)
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Apply threshold
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]

        # Find all coordinates of non-zero pixels
        coords = np.column_stack(np.where(thresh > 0))

        if len(coords) == 0:
            return image, 0.0

        # Calculate the angle of rotation using minimum area rectangle
        angle = cv2.minAreaRect(coords)[-1]

        # Adjust angle based on orientation
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        # Only correct if within max_skew_angle
        if abs(angle) > self.max_skew_angle:
            return image, 0.0

        # Only correct if significant (> 0.5 degrees)
        if abs(angle) < 0.5:
            return image, 0.0

        # Rotate the image to deskew
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h),
                                 flags=cv2.INTER_CUBIC,
                                 borderMode=cv2.BORDER_REPLICATE)

        return rotated, angle

    def perspective_correct(self, image: np.ndarray) -> Tuple[np.ndarray, bool]:
        """
        Correct perspective distortion (for camera-captured images)
        Detects the OMR sheet corners and applies homography transformation

        Args:
            image: Input image

        Returns:
            Tuple of (corrected_image, success)
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Apply Gaussian blur and threshold
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return image, False

        # Find the largest contour (should be the OMR sheet)
        largest_contour = max(contours, key=cv2.contourArea)

        # Get the area of the largest contour
        area = cv2.contourArea(largest_contour)
        image_area = image.shape[0] * image.shape[1]

        # If the largest contour is too small, perspective correction not needed
        if area < 0.3 * image_area:
            return image, False

        # Approximate the contour to a polygon
        peri = cv2.arcLength(largest_contour, True)
        approx = cv2.approxPolyDP(largest_contour, 0.02 * peri, True)

        # We need exactly 4 corners
        if len(approx) != 4:
            return image, False

        # Order the corners: top-left, top-right, bottom-right, bottom-left
        corners = self._order_points(approx.reshape(4, 2))

        # Calculate the width and height of the new image
        (tl, tr, br, bl) = corners

        widthA = np.linalg.norm(br - bl)
        widthB = np.linalg.norm(tr - tl)
        maxWidth = max(int(widthA), int(widthB))

        heightA = np.linalg.norm(tr - br)
        heightB = np.linalg.norm(tl - bl)
        maxHeight = max(int(heightA), int(heightB))

        # Ensure A4 aspect ratio (1:√2 ≈ 1:1.414)
        aspect_ratio = maxHeight / maxWidth if maxWidth > 0 else 1.0
        if aspect_ratio < 1.3 or aspect_ratio > 1.5:
            # Not A4 aspect ratio, use actual dimensions
            pass
        else:
            # Adjust to perfect A4 ratio
            if maxWidth > maxHeight / 1.414:
                maxWidth = int(maxHeight / 1.414)
            else:
                maxHeight = int(maxWidth * 1.414)

        # Destination points for perspective transform
        dst = np.array([
            [0, 0],
            [maxWidth - 1, 0],
            [maxWidth - 1, maxHeight - 1],
            [0, maxHeight - 1]
        ], dtype=np.float32)

        # Calculate perspective transform matrix
        M = cv2.getPerspectiveTransform(corners.astype(np.float32), dst)

        # Apply the transformation
        warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))

        return warped, True

    def enhance_quality(self, image: np.ndarray) -> np.ndarray:
        """
        Enhance image quality using CLAHE and noise reduction

        Args:
            image: Input image

        Returns:
            Enhanced image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            # Work on each channel separately
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)

            # Apply CLAHE to L channel
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)

            # Merge back
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)

            # Denoise
            enhanced = cv2.fastNlMeansDenoisingColored(enhanced, None, 10, 10, 7, 21)
        else:
            # Grayscale processing
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(image)

            # Denoise
            enhanced = cv2.fastNlMeansDenoising(enhanced, None, 10, 7, 21)

        return enhanced

    def _order_points(self, pts: np.ndarray) -> np.ndarray:
        """
        Order points in the order: top-left, top-right, bottom-right, bottom-left

        Args:
            pts: Array of 4 points

        Returns:
            Ordered points
        """
        # Initialize ordered points
        rect = np.zeros((4, 2), dtype=np.float32)

        # Top-left will have the smallest sum
        # Bottom-right will have the largest sum
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]

        # Top-right will have the smallest difference
        # Bottom-left will have the largest difference
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]

        return rect

    def _calculate_confidence(self, result: PreprocessingResult) -> float:
        """
        Calculate confidence score for preprocessing result

        Args:
            result: PreprocessingResult object

        Returns:
            Confidence score (0.0 to 1.0)
        """
        confidence = 1.0

        # Reduce confidence based on extreme corrections
        if abs(result.rotation_angle) > 0:
            confidence *= 0.95  # Some rotation was needed

        if abs(result.skew_angle) > 5:
            confidence *= 0.90  # Significant skew

        if result.perspective_corrected:
            confidence *= 0.85  # Perspective correction can introduce artifacts

        return max(0.0, min(1.0, confidence))


# Convenience functions for quick use
def quick_preprocess(image: np.ndarray,
                     enable_all: bool = True) -> np.ndarray:
    """
    Quick preprocessing with default settings

    Args:
        image: Input image
        enable_all: Enable all preprocessing steps

    Returns:
        Preprocessed image
    """
    preprocessor = ImagePreprocessor(
        enable_auto_rotation=enable_all,
        enable_deskew=enable_all,
        enable_perspective=enable_all,
        enable_quality_enhancement=enable_all
    )
    result = preprocessor.preprocess(image)
    return result.image


def preprocess_with_info(image: np.ndarray) -> Tuple[np.ndarray, dict]:
    """
    Preprocess image and return metadata

    Args:
        image: Input image

    Returns:
        Tuple of (preprocessed_image, metadata_dict)
    """
    preprocessor = ImagePreprocessor()
    result = preprocessor.preprocess(image)

    metadata = {
        'rotation_angle': result.rotation_angle,
        'skew_angle': result.skew_angle,
        'perspective_corrected': result.perspective_corrected,
        'quality_enhanced': result.quality_enhanced,
        'confidence': result.confidence
    }

    return result.image, metadata


# Module test function
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python image_preprocessor.py <image_path>")
        sys.exit(1)

    # Load test image
    img = cv2.imread(sys.argv[1])
    if img is None:
        print(f"Error: Could not load image: {sys.argv[1]}")
        sys.exit(1)

    # Preprocess
    preprocessor = ImagePreprocessor()
    result = preprocessor.preprocess(img)

    # Display results
    print(f"\n=== Preprocessing Results ===")
    print(f"Rotation Angle: {result.rotation_angle:.2f}°")
    print(f"Skew Angle: {result.skew_angle:.2f}°")
    print(f"Perspective Corrected: {result.perspective_corrected}")
    print(f"Quality Enhanced: {result.quality_enhanced}")
    print(f"Confidence: {result.confidence:.2%}")

    # Save result
    output_path = sys.argv[1].replace('.', '_preprocessed.')
    cv2.imwrite(output_path, result.image)
    print(f"\nProcessed image saved to: {output_path}")

    # Display images side by side
    cv2.imshow('Original', cv2.resize(img, (800, 600)))
    cv2.imshow('Preprocessed', cv2.resize(result.image, (800, 600)))
    cv2.waitKey(0)
    cv2.destroyAllWindows()
