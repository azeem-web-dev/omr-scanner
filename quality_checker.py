"""
Quality Checker Module for Smart Scan OMR System
Pre-scan validation, confidence scoring, and quality assessment

Author: Phase 1 Implementation
Date: 2025-10-17
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum


class QualityLevel(Enum):
    """Quality assessment levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    POOR = "poor"
    FAILED = "failed"


@dataclass
class QualityMetrics:
    """Metrics for image quality assessment"""
    resolution_score: float = 0.0  # 0-1
    contrast_score: float = 0.0  # 0-1
    brightness_score: float = 0.0  # 0-1
    blur_score: float = 0.0  # 0-1
    alignment_score: float = 0.0  # 0-1
    noise_score: float = 0.0  # 0-1
    overall_score: float = 0.0  # 0-1
    quality_level: QualityLevel = QualityLevel.ACCEPTABLE
    issues: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class ValidationResult:
    """Result of pre-scan validation"""
    passed: bool
    quality_metrics: QualityMetrics
    can_process: bool
    confidence: float  # 0-1
    error_message: Optional[str] = None


class QualityChecker:
    """
    Validates image quality before OMR processing
    Provides confidence scores and actionable recommendations
    """

    def __init__(self,
                 min_resolution: Tuple[int, int] = (1200, 1000),
                 min_contrast: float = 0.3,
                 min_brightness: float = 80,
                 max_brightness: float = 220,
                 min_blur_threshold: float = 100.0,
                 strict_mode: bool = False):
        """
        Initialize quality checker

        Args:
            min_resolution: Minimum (width, height) in pixels
            min_contrast: Minimum contrast ratio (0-1)
            min_brightness: Minimum average brightness (0-255)
            max_brightness: Maximum average brightness (0-255)
            min_blur_threshold: Minimum Laplacian variance (higher = sharper)
            strict_mode: Enable strict validation (reject borderline cases)
        """
        self.min_resolution = min_resolution
        self.min_contrast = min_contrast
        self.min_brightness = min_brightness
        self.max_brightness = max_brightness
        self.min_blur_threshold = min_blur_threshold
        self.strict_mode = strict_mode

    def validate_image(self, image: np.ndarray) -> ValidationResult:
        """
        Comprehensive image quality validation

        Args:
            image: Input image (BGR or grayscale)

        Returns:
            ValidationResult with quality metrics and recommendations
        """
        metrics = QualityMetrics()

        # Convert to grayscale for analysis
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Check resolution
        metrics.resolution_score = self._check_resolution(image, metrics)

        # Check contrast
        metrics.contrast_score = self._check_contrast(gray, metrics)

        # Check brightness
        metrics.brightness_score = self._check_brightness(gray, metrics)

        # Check blur
        metrics.blur_score = self._check_blur(gray, metrics)

        # Check alignment
        metrics.alignment_score = self._check_alignment(gray, metrics)

        # Check noise
        metrics.noise_score = self._check_noise(gray, metrics)

        # Calculate overall score (weighted average)
        weights = {
            'resolution': 0.20,
            'contrast': 0.20,
            'brightness': 0.15,
            'blur': 0.20,
            'alignment': 0.15,
            'noise': 0.10
        }

        metrics.overall_score = (
            weights['resolution'] * metrics.resolution_score +
            weights['contrast'] * metrics.contrast_score +
            weights['brightness'] * metrics.brightness_score +
            weights['blur'] * metrics.blur_score +
            weights['alignment'] * metrics.alignment_score +
            weights['noise'] * metrics.noise_score
        )

        # Determine quality level
        if metrics.overall_score >= 0.9:
            metrics.quality_level = QualityLevel.EXCELLENT
        elif metrics.overall_score >= 0.75:
            metrics.quality_level = QualityLevel.GOOD
        elif metrics.overall_score >= 0.60:
            metrics.quality_level = QualityLevel.ACCEPTABLE
        elif metrics.overall_score >= 0.40:
            metrics.quality_level = QualityLevel.POOR
        else:
            metrics.quality_level = QualityLevel.FAILED

        # Determine if image can be processed
        threshold = 0.65 if self.strict_mode else 0.50
        can_process = metrics.overall_score >= threshold

        # Generate recommendations
        self._generate_recommendations(metrics)

        # Create validation result
        result = ValidationResult(
            passed=can_process,
            quality_metrics=metrics,
            can_process=can_process,
            confidence=metrics.overall_score,
            error_message=None if can_process else "Image quality below acceptable threshold"
        )

        return result

    def calculate_detection_confidence(self,
                                      bubble_fills: List[int],
                                      threshold_diff: int = 50) -> float:
        """
        Calculate confidence for bubble detection

        Args:
            bubble_fills: List of fill pixel counts for detected bubbles
            threshold_diff: Minimum difference between selected and unselected

        Returns:
            Confidence score (0-1)
        """
        if not bubble_fills or len(bubble_fills) < 2:
            return 0.0

        # Sort fills (highest first)
        sorted_fills = sorted(bubble_fills, reverse=True)

        # Check ratio between highest and second highest
        highest = sorted_fills[0]
        second = sorted_fills[1] if len(sorted_fills) > 1 else 0

        # Calculate difference
        diff = highest - second

        # Confidence based on difference
        if diff >= threshold_diff * 2:
            confidence = 1.0  # Very clear
        elif diff >= threshold_diff:
            confidence = 0.85  # Clear
        elif diff >= threshold_diff * 0.5:
            confidence = 0.70  # Moderate
        else:
            confidence = 0.50  # Uncertain

        # Additional confidence boost if fills are consistent
        if len(sorted_fills) >= 3:
            # Check if other bubbles are consistently low
            avg_others = sum(sorted_fills[1:]) / (len(sorted_fills) - 1)
            if avg_others < highest * 0.3:
                confidence = min(1.0, confidence + 0.1)

        return confidence

    def _check_resolution(self, image: np.ndarray, metrics: QualityMetrics) -> float:
        """Check if image resolution is adequate"""
        height, width = image.shape[:2]

        # Calculate score
        width_ratio = min(width / self.min_resolution[0], 1.5) / 1.5
        height_ratio = min(height / self.min_resolution[1], 1.5) / 1.5
        score = (width_ratio + height_ratio) / 2

        # Add issues/warnings
        if width < self.min_resolution[0] or height < self.min_resolution[1]:
            metrics.issues.append(
                f"Low resolution: {width}x{height} (minimum: {self.min_resolution[0]}x{self.min_resolution[1]})"
            )
            metrics.recommendations.append("Rescan at higher DPI (recommended: 300 DPI)")
        elif width < self.min_resolution[0] * 1.2 or height < self.min_resolution[1] * 1.2:
            metrics.warnings.append("Resolution slightly below optimal")

        return max(0.0, min(1.0, score))

    def _check_contrast(self, gray: np.ndarray, metrics: QualityMetrics) -> float:
        """Check image contrast"""
        # Calculate dynamic range
        min_val = np.min(gray)
        max_val = np.max(gray)
        dynamic_range = (max_val - min_val) / 255.0

        # Calculate score
        score = min(dynamic_range / 0.8, 1.0)  # 80% dynamic range = perfect

        # Add issues/warnings
        if dynamic_range < self.min_contrast:
            metrics.issues.append(f"Low contrast: {dynamic_range:.2%}")
            metrics.recommendations.append("Improve lighting or adjust scanner contrast settings")
        elif dynamic_range < self.min_contrast * 1.5:
            metrics.warnings.append("Contrast could be improved")
            metrics.recommendations.append("Consider adjusting scanner contrast")

        return score

    def _check_brightness(self, gray: np.ndarray, metrics: QualityMetrics) -> float:
        """Check image brightness"""
        avg_brightness = np.mean(gray)

        # Calculate score (ideal brightness: 150)
        ideal_brightness = 150
        diff = abs(avg_brightness - ideal_brightness)
        score = max(0.0, 1.0 - (diff / ideal_brightness))

        # Add issues/warnings
        if avg_brightness < self.min_brightness:
            metrics.issues.append(f"Too dark: average brightness {avg_brightness:.1f}")
            metrics.recommendations.append("Increase scanner brightness or improve lighting")
        elif avg_brightness > self.max_brightness:
            metrics.issues.append(f"Too bright: average brightness {avg_brightness:.1f}")
            metrics.recommendations.append("Decrease scanner brightness or reduce lighting")
        elif avg_brightness < self.min_brightness * 1.2:
            metrics.warnings.append("Slightly too dark")
        elif avg_brightness > self.max_brightness * 0.9:
            metrics.warnings.append("Slightly too bright")

        return score

    def _check_blur(self, gray: np.ndarray, metrics: QualityMetrics) -> float:
        """Check image sharpness using Laplacian variance"""
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        variance = laplacian.var()

        # Calculate score
        score = min(variance / 500.0, 1.0)  # 500 = excellent sharpness

        # Add issues/warnings
        if variance < self.min_blur_threshold:
            metrics.issues.append(f"Blurry image: sharpness {variance:.1f}")
            metrics.recommendations.append("Ensure sheet is in focus and scanner glass is clean")
        elif variance < self.min_blur_threshold * 1.5:
            metrics.warnings.append("Slightly blurry")
            metrics.recommendations.append("Check scanner focus")

        return score

    def _check_alignment(self, gray: np.ndarray, metrics: QualityMetrics) -> float:
        """Check if sheet is properly aligned"""
        # Detect edges
        edges = cv2.Canny(gray, 50, 150)

        # Find lines
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)

        if lines is None or len(lines) == 0:
            metrics.warnings.append("Could not detect sheet edges")
            return 0.5  # Uncertain

        # Analyze line angles
        angles = []
        for line in lines[:30]:  # Check first 30 lines
            rho, theta = line[0]
            angle = np.degrees(theta)
            angles.append(angle)

        angles = np.array(angles)

        # Calculate alignment score based on how many lines are horizontal/vertical
        horizontal = np.sum((angles > 85) & (angles < 95))
        vertical = np.sum((angles < 5) | (angles > 175))
        aligned = (horizontal + vertical) / len(angles)

        score = aligned

        # Add issues/warnings
        if score < 0.5:
            metrics.issues.append("Sheet appears skewed or misaligned")
            metrics.recommendations.append("Align sheet properly on scanner or enable auto-deskew")
        elif score < 0.7:
            metrics.warnings.append("Minor alignment issues detected")
            metrics.recommendations.append("Enable auto-deskew preprocessing")

        return score

    def _check_noise(self, gray: np.ndarray, metrics: QualityMetrics) -> float:
        """Check for noise in the image"""
        # Calculate noise using standard deviation of Gaussian blur difference
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        diff = cv2.absdiff(gray, blurred)
        noise_level = np.std(diff)

        # Calculate score (lower noise = higher score)
        score = max(0.0, 1.0 - (noise_level / 30.0))

        # Add issues/warnings
        if noise_level > 20:
            metrics.issues.append(f"High noise level: {noise_level:.1f}")
            metrics.recommendations.append("Clean scanner glass and ensure good lighting")
        elif noise_level > 12:
            metrics.warnings.append("Moderate noise detected")
            metrics.recommendations.append("Consider enabling noise reduction preprocessing")

        return score

    def _generate_recommendations(self, metrics: QualityMetrics) -> None:
        """Generate actionable recommendations"""
        # Remove duplicates
        metrics.recommendations = list(set(metrics.recommendations))

        # Add general recommendations based on quality level
        if metrics.quality_level == QualityLevel.EXCELLENT:
            pass  # No additional recommendations
        elif metrics.quality_level == QualityLevel.GOOD:
            if not metrics.recommendations:
                metrics.recommendations.append("Image quality is good. Processing should work well.")
        elif metrics.quality_level == QualityLevel.ACCEPTABLE:
            if not metrics.recommendations:
                metrics.recommendations.append("Image quality is acceptable but could be improved")
            metrics.recommendations.append("Enable preprocessing (auto-rotate, deskew, enhance)")
        elif metrics.quality_level == QualityLevel.POOR:
            metrics.recommendations.append("Image quality is poor. Rescan recommended.")
            metrics.recommendations.append("Enable all preprocessing options")
        else:  # FAILED
            metrics.recommendations.append("Image quality is too low for reliable processing")
            metrics.recommendations.append("Rescan with better quality settings")


# Convenience function
def quick_validate(image: np.ndarray, strict: bool = False) -> Tuple[bool, float, List[str]]:
    """
    Quick image validation

    Args:
        image: Input image
        strict: Use strict validation

    Returns:
        Tuple of (can_process, confidence, issues)
    """
    checker = QualityChecker(strict_mode=strict)
    result = checker.validate_image(image)

    return (
        result.can_process,
        result.confidence,
        result.quality_metrics.issues + result.quality_metrics.warnings
    )


# Module test
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python quality_checker.py <image_path>")
        sys.exit(1)

    # Load image
    img = cv2.imread(sys.argv[1])
    if img is None:
        print(f"Error: Could not load image: {sys.argv[1]}")
        sys.exit(1)

    print("=== Quality Checker Test ===\n")
    print(f"Analyzing: {sys.argv[1]}")
    print(f"Image size: {img.shape[1]}x{img.shape[0]}\n")

    # Validate
    checker = QualityChecker()
    result = checker.validate_image(img)

    # Display results
    print(f"Overall Quality: {result.quality_metrics.quality_level.value.upper()}")
    print(f"Overall Score: {result.quality_metrics.overall_score:.2%}")
    print(f"Can Process: {'✓ YES' if result.can_process else '✗ NO'}")
    print(f"Confidence: {result.confidence:.2%}\n")

    print("Detailed Scores:")
    print(f"  Resolution: {result.quality_metrics.resolution_score:.2%}")
    print(f"  Contrast:   {result.quality_metrics.contrast_score:.2%}")
    print(f"  Brightness: {result.quality_metrics.brightness_score:.2%}")
    print(f"  Sharpness:  {result.quality_metrics.blur_score:.2%}")
    print(f"  Alignment:  {result.quality_metrics.alignment_score:.2%}")
    print(f"  Noise:      {result.quality_metrics.noise_score:.2%}")

    if result.quality_metrics.issues:
        print(f"\n⚠️  Issues ({len(result.quality_metrics.issues)}):")
        for issue in result.quality_metrics.issues:
            print(f"  - {issue}")

    if result.quality_metrics.warnings:
        print(f"\n⚡ Warnings ({len(result.quality_metrics.warnings)}):")
        for warning in result.quality_metrics.warnings:
            print(f"  - {warning}")

    if result.quality_metrics.recommendations:
        print(f"\n💡 Recommendations ({len(result.quality_metrics.recommendations)}):")
        for rec in result.quality_metrics.recommendations:
            print(f"  - {rec}")

    print("\n" + "="*50)
    if result.can_process:
        print("✓ Image passed quality check and can be processed")
    else:
        print("✗ Image failed quality check. Please rescan with better quality.")
