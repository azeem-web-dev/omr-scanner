"""
Barcode/QR Code Handler for Smart Scan OMR System
Handles QR code generation and scanning for automatic template identification

Author: Phase 1 Implementation
Date: 2025-10-17
"""

import cv2
import numpy as np
import qrcode
import json
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict
from PIL import Image, ImageDraw, ImageFont
from pyzbar import pyzbar
from pyzbar.pyzbar import Decoded


@dataclass
class QRCodeData:
    """Data structure for QR code information"""
    exam_id: str
    exam_name: str
    template_id: str
    template_version: str
    total_questions: int
    created_at: str
    roll_number: Optional[str] = None  # For pre-printed roll numbers
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'QRCodeData':
        """Create from dictionary"""
        return cls(
            exam_id=data.get('exam_id', ''),
            exam_name=data.get('exam_name', ''),
            template_id=data.get('template_id', ''),
            template_version=data.get('template_version', '1.0'),
            total_questions=data.get('total_questions', 0),
            created_at=data.get('created_at', ''),
            roll_number=data.get('roll_number'),
            metadata=data.get('metadata')
        )

    @classmethod
    def from_json(cls, json_str: str) -> 'QRCodeData':
        """Create from JSON string"""
        data = json.loads(json_str)
        return cls.from_dict(data)


@dataclass
class ScanResult:
    """Result of QR/barcode scanning"""
    found: bool
    qr_data: Optional[QRCodeData] = None
    position: Optional[Tuple[int, int, int, int]] = None  # (x, y, w, h)
    confidence: float = 0.0
    raw_data: Optional[str] = None


class BarcodeHandler:
    """
    Handles QR code and barcode generation and scanning
    """

    def __init__(self,
                 qr_version: int = 1,
                 qr_box_size: int = 10,
                 qr_border: int = 2,
                 error_correction: int = qrcode.constants.ERROR_CORRECT_H):
        """
        Initialize the barcode handler

        Args:
            qr_version: QR code version (1-40, controls size)
            qr_box_size: Size of each box in pixels
            qr_border: Border size in boxes
            error_correction: Error correction level (L, M, Q, H)
        """
        self.qr_version = qr_version
        self.qr_box_size = qr_box_size
        self.qr_border = qr_border
        self.error_correction = error_correction

    def generate_qr_code(self,
                         exam_id: str,
                         exam_name: str,
                         template_id: str,
                         template_version: str = "1.0",
                         total_questions: int = 160,
                         roll_number: Optional[str] = None,
                         metadata: Optional[Dict[str, Any]] = None,
                         add_label: bool = True) -> Image.Image:
        """
        Generate a QR code for an OMR sheet

        Args:
            exam_id: Unique exam identifier
            exam_name: Human-readable exam name
            template_id: Template identifier
            template_version: Template version
            total_questions: Number of questions
            roll_number: Optional pre-printed roll number
            metadata: Additional metadata
            add_label: Add text label below QR code

        Returns:
            PIL Image containing the QR code
        """
        # Create QR data
        qr_data = QRCodeData(
            exam_id=exam_id,
            exam_name=exam_name,
            template_id=template_id,
            template_version=template_version,
            total_questions=total_questions,
            created_at=datetime.now().isoformat(),
            roll_number=roll_number,
            metadata=metadata
        )

        # Generate QR code
        qr = qrcode.QRCode(
            version=self.qr_version,
            error_correction=self.error_correction,
            box_size=self.qr_box_size,
            border=self.qr_border,
        )

        qr.add_data(qr_data.to_json())
        qr.make(fit=True)

        # Create image
        qr_image = qr.make_image(fill_color="black", back_color="white")

        # Add label if requested
        if add_label:
            qr_image = self._add_label(qr_image, exam_id, exam_name)

        return qr_image

    def scan_qr_code(self, image: np.ndarray) -> ScanResult:
        """
        Scan an image for QR codes

        Args:
            image: Input image (BGR or grayscale)

        Returns:
            ScanResult with decoded data
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Decode QR codes
        decoded_objects = pyzbar.decode(gray)

        if not decoded_objects:
            return ScanResult(found=False)

        # Process first QR code found (assume only one per sheet)
        obj = decoded_objects[0]

        try:
            # Decode data
            raw_data = obj.data.decode('utf-8')
            qr_data = QRCodeData.from_json(raw_data)

            # Get position
            rect = obj.rect
            position = (rect.left, rect.top, rect.width, rect.height)

            # Calculate confidence (pyzbar doesn't provide confidence,
            # so we estimate based on data integrity)
            confidence = 1.0 if obj.type == 'QRCODE' else 0.8

            return ScanResult(
                found=True,
                qr_data=qr_data,
                position=position,
                confidence=confidence,
                raw_data=raw_data
            )

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            # Invalid QR code data
            return ScanResult(
                found=True,
                confidence=0.0,
                raw_data=str(obj.data)
            )

    def scan_multiple_codes(self, image: np.ndarray) -> List[ScanResult]:
        """
        Scan an image for multiple QR/barcodes

        Args:
            image: Input image

        Returns:
            List of ScanResult objects
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Decode all codes
        decoded_objects = pyzbar.decode(gray)

        results = []
        for obj in decoded_objects:
            try:
                raw_data = obj.data.decode('utf-8')
                qr_data = QRCodeData.from_json(raw_data)

                rect = obj.rect
                position = (rect.left, rect.top, rect.width, rect.height)

                confidence = 1.0 if obj.type == 'QRCODE' else 0.8

                results.append(ScanResult(
                    found=True,
                    qr_data=qr_data,
                    position=position,
                    confidence=confidence,
                    raw_data=raw_data
                ))
            except (UnicodeDecodeError, ValueError, AttributeError, Exception):
                # Skip invalid codes
                continue

        return results

    def extract_qr_region(self,
                          image: np.ndarray,
                          search_area: Optional[Tuple[int, int, int, int]] = None) -> Optional[np.ndarray]:
        """
        Extract the QR code region from an image

        Args:
            image: Input image
            search_area: Optional (x, y, w, h) to limit search area

        Returns:
            Extracted QR code region or None if not found
        """
        # If search area specified, crop image
        if search_area:
            x, y, w, h = search_area
            roi = image[y:y+h, x:x+w]
        else:
            roi = image

        # Scan for QR code
        result = self.scan_qr_code(roi)

        if not result.found or not result.position:
            return None

        # Extract the region
        x, y, w, h = result.position
        if search_area:
            # Adjust coordinates back to original image
            sx, sy, _, _ = search_area
            x += sx
            y += sy

        qr_region = image[y:y+h, x:x+w]
        return qr_region

    def visualize_detection(self,
                           image: np.ndarray,
                           result: ScanResult,
                           color: Tuple[int, int, int] = (0, 255, 0)) -> np.ndarray:
        """
        Draw bounding box around detected QR code

        Args:
            image: Input image
            result: Scan result
            color: Box color (BGR)

        Returns:
            Image with visualization
        """
        vis_image = image.copy()

        if not result.found or not result.position:
            return vis_image

        x, y, w, h = result.position

        # Draw rectangle
        cv2.rectangle(vis_image, (x, y), (x + w, y + h), color, 2)

        # Add label
        if result.qr_data:
            label = f"Exam: {result.qr_data.exam_id}"
            cv2.putText(vis_image, label, (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        return vis_image

    def _add_label(self,
                   qr_image: Image.Image,
                   exam_id: str,
                   exam_name: str) -> Image.Image:
        """
        Add text label below QR code

        Args:
            qr_image: QR code image
            exam_id: Exam ID
            exam_name: Exam name

        Returns:
            Image with label
        """
        # Calculate new image size
        label_height = 40
        new_width = qr_image.width
        new_height = qr_image.height + label_height

        # Create new image with white background
        labeled_image = Image.new('RGB', (new_width, new_height), 'white')

        # Paste QR code
        labeled_image.paste(qr_image, (0, 0))

        # Add text
        draw = ImageDraw.Draw(labeled_image)

        try:
            # Try to use a nice font
            font = ImageFont.truetype("arial.ttf", 12)
        except (IOError, OSError):
            # Fall back to default font
            font = ImageFont.load_default()

        # Draw exam ID and name
        text = f"{exam_id}\n{exam_name}"
        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        text_x = (new_width - text_width) // 2
        text_y = qr_image.height + 5

        draw.text((text_x, text_y), text, fill='black', font=font)

        return labeled_image

    def save_qr_code(self,
                     qr_image: Image.Image,
                     filepath: str) -> None:
        """
        Save QR code to file

        Args:
            qr_image: QR code image
            filepath: Output file path
        """
        qr_image.save(filepath)


# Convenience functions
def quick_generate_qr(exam_id: str,
                      exam_name: str,
                      template_id: str,
                      output_path: Optional[str] = None) -> Image.Image:
    """
    Quick QR code generation with default settings

    Args:
        exam_id: Exam identifier
        exam_name: Exam name
        template_id: Template identifier
        output_path: Optional path to save QR code

    Returns:
        QR code image
    """
    handler = BarcodeHandler()
    qr_image = handler.generate_qr_code(
        exam_id=exam_id,
        exam_name=exam_name,
        template_id=template_id
    )

    if output_path:
        handler.save_qr_code(qr_image, output_path)

    return qr_image


def quick_scan_qr(image_path: str) -> Optional[QRCodeData]:
    """
    Quick QR code scanning from file

    Args:
        image_path: Path to image file

    Returns:
        QRCodeData if found, None otherwise
    """
    handler = BarcodeHandler()
    image = cv2.imread(image_path)

    if image is None:
        return None

    result = handler.scan_qr_code(image)

    return result.qr_data if result.found else None


# Module test function
if __name__ == "__main__":
    import sys

    print("=== QR Code Handler Test ===\n")

    # Test QR code generation
    print("1. Generating QR code...")
    handler = BarcodeHandler()

    qr_image = handler.generate_qr_code(
        exam_id="EXAM_2025_MIDTERM_001",
        exam_name="Mid-Term Examination 2025",
        template_id="physics_chemistry_maths_160q",
        template_version="2.0",
        total_questions=160,
        metadata={
            'institution': 'Rise Krishna Sai Polytechnic',
            'date': '2025-10-20',
            'duration_minutes': 180
        }
    )

    # Save QR code
    output_path = "test_qr_code.png"
    handler.save_qr_code(qr_image, output_path)
    print(f"✓ QR code saved to: {output_path}")

    # Test QR code scanning
    if len(sys.argv) > 1:
        print(f"\n2. Scanning QR code from: {sys.argv[1]}")
        image = cv2.imread(sys.argv[1])

        if image is not None:
            result = handler.scan_qr_code(image)

            if result.found:
                print(f"✓ QR code detected!")
                print(f"  Exam ID: {result.qr_data.exam_id}")
                print(f"  Exam Name: {result.qr_data.exam_name}")
                print(f"  Template: {result.qr_data.template_id}")
                print(f"  Version: {result.qr_data.template_version}")
                print(f"  Questions: {result.qr_data.total_questions}")
                print(f"  Position: {result.position}")
                print(f"  Confidence: {result.confidence:.2%}")

                # Visualize
                vis_image = handler.visualize_detection(image, result)
                cv2.imwrite("qr_detection_result.png", vis_image)
                print(f"  Visualization saved to: qr_detection_result.png")
            else:
                print("✗ No QR code found in image")
        else:
            print(f"✗ Could not load image: {sys.argv[1]}")
    else:
        print("\n2. To test scanning, run: python barcode_handler.py <image_path>")

    print("\n✓ All tests completed!")
