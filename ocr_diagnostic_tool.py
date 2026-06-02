"""
OCR Diagnostic Tool
Tests and debugs OCR name extraction on OMR sheets
"""
import cv2
import numpy as np
from pathlib import Path
import sys
import io
from typing import Tuple

# Set UTF-8 encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from ocr_engine import get_ocr_engine, is_ocr_available
from config import Config

class OCRDiagnostic:
    """Diagnostic tool for testing OCR extraction"""

    def __init__(self):
        self.ocr_engine = get_ocr_engine()
        print("=" * 80)
        print("OCR DIAGNOSTIC TOOL")
        print("=" * 80)
        print()

    def check_installation(self):
        """Check if OCR is properly installed"""
        print("📋 STEP 1: Checking OCR Installation")
        print("-" * 80)

        if not is_ocr_available():
            print("❌ ERROR: EasyOCR is NOT installed!")
            print("   Install with: py -m pip install easyocr")
            return False

        print("✅ EasyOCR is installed")

        if not self.ocr_engine.is_available():
            print("❌ ERROR: OCR engine failed to initialize!")
            return False

        print("✅ OCR engine initialized successfully")
        print()
        return True

    def test_extraction_on_image(self, image_path: str,
                                  name_box_mm: Tuple[float, float, float, float] = None,
                                  roll_box_mm: Tuple[float, float, float, float] = None,
                                  save_debug_images: bool = True):
        """
        Test OCR extraction on a real OMR sheet image

        Args:
            image_path: Path to OMR sheet image
            name_box_mm: Name box coordinates in mm (x, y, width, height)
            roll_box_mm: Roll box coordinates in mm (x, y, width, height)
            save_debug_images: Save extracted ROI images for debugging
        """
        print("📋 STEP 2: Testing OCR Extraction on Image")
        print("-" * 80)

        # Load image
        img = cv2.imread(image_path)
        if img is None:
            print(f"❌ ERROR: Could not load image: {image_path}")
            return

        print(f"✅ Image loaded: {Path(image_path).name}")
        print(f"   Dimensions: {img.shape[1]} x {img.shape[0]} pixels")
        print()

        # Default OCR box coordinates (from enhanced_omr_designer.py)
        if name_box_mm is None:
            name_box_mm = (70.0, 25.0, 90.0, 8.0)  # x, y, width, height

        if roll_box_mm is None:
            roll_box_mm = (70.0, 35.0, 40.0, 8.0)

        # Convert mm to pixels (A4 size: 210mm x 297mm)
        img_height, img_width = img.shape[:2]
        scale_x = img_width / 210.0  # A4 width
        scale_y = img_height / 297.0  # A4 height

        print(f"🔧 Coordinate Conversion:")
        print(f"   Scale X: {scale_x:.2f} px/mm")
        print(f"   Scale Y: {scale_y:.2f} px/mm")
        print()

        # Extract name
        print("👤 Extracting Student Name...")
        name_x, name_y, name_w, name_h = name_box_mm
        name_x1 = int(name_x * scale_x)
        name_y1 = int(name_y * scale_y)
        name_x2 = int((name_x + name_w) * scale_x)
        name_y2 = int((name_y + name_h) * scale_y)
        name_box_coords = (name_x1, name_y1, name_x2, name_y2)

        print(f"   Box (mm): x={name_x}, y={name_y}, w={name_w}, h={name_h}")
        print(f"   Box (px): x1={name_x1}, y1={name_y1}, x2={name_x2}, y2={name_y2}")

        # Save debug image
        if save_debug_images:
            name_roi = img[name_y1:name_y2, name_x1:name_x2]
            debug_name_path = Path(image_path).parent / f"{Path(image_path).stem}_name_roi.jpg"
            cv2.imwrite(str(debug_name_path), name_roi)
            print(f"   💾 Debug ROI saved: {debug_name_path.name}")

        name, name_conf = self.ocr_engine.extract_name(img, name_box_coords)

        if name:
            quality = self.ocr_engine.get_detection_quality(name_conf)
            print(f"   ✅ Name detected: '{name}'")
            print(f"   📊 Confidence: {name_conf:.2%} ({quality} quality)")
        else:
            print(f"   ❌ No name detected (confidence too low or empty)")
        print()

        # Extract roll number
        print("🔢 Extracting Roll Number (OCR)...")
        roll_x, roll_y, roll_w, roll_h = roll_box_mm
        roll_x1 = int(roll_x * scale_x)
        roll_y1 = int(roll_y * scale_y)
        roll_x2 = int((roll_x + roll_w) * scale_x)
        roll_y2 = int((roll_y + roll_h) * scale_y)
        roll_box_coords = (roll_x1, roll_y1, roll_x2, roll_y2)

        print(f"   Box (mm): x={roll_x}, y={roll_y}, w={roll_w}, h={roll_h}")
        print(f"   Box (px): x1={roll_x1}, y1={roll_y1}, x2={roll_x2}, y2={roll_y2}")

        # Save debug image
        if save_debug_images:
            roll_roi = img[roll_y1:roll_y2, roll_x1:roll_x2]
            debug_roll_path = Path(image_path).parent / f"{Path(image_path).stem}_roll_roi.jpg"
            cv2.imwrite(str(debug_roll_path), roll_roi)
            print(f"   💾 Debug ROI saved: {debug_roll_path.name}")

        roll, roll_conf = self.ocr_engine.extract_roll_number(img, roll_box_coords)

        if roll:
            quality = self.ocr_engine.get_detection_quality(roll_conf)
            valid = self.ocr_engine.validate_roll_number(roll, expected_length=4)
            print(f"   ✅ Roll detected: '{roll}'")
            print(f"   📊 Confidence: {roll_conf:.2%} ({quality} quality)")
            print(f"   ✓ Valid format: {'Yes' if valid else 'No'}")
        else:
            print(f"   ❌ No roll number detected (confidence too low or empty)")
        print()

        # Summary
        print("=" * 80)
        print("📊 EXTRACTION SUMMARY")
        print("=" * 80)
        print(f"Student Name:  {name if name else 'N/A'}")
        print(f"Name Confidence: {name_conf:.2%}" if name else "Name Confidence: 0.00%")
        print(f"Roll Number:   {roll if roll else 'N/A'}")
        print(f"Roll Confidence: {roll_conf:.2%}" if roll else "Roll Confidence: 0.00%")
        print()

        if not name and not roll:
            print("⚠️  NO DATA EXTRACTED!")
            print()
            print("Possible issues:")
            print("  1. OCR boxes are positioned incorrectly (check your OMR template)")
            print("  2. The handwriting is too messy or light")
            print("  3. The image quality is too low (try higher DPI)")
            print("  4. The name/roll boxes are empty on the scanned sheet")
            print()
            print("Check the saved ROI images to see what OCR is trying to read.")

        return name, name_conf, roll, roll_conf

    def show_recommendations(self):
        """Show recommendations for better OCR accuracy"""
        print("=" * 80)
        print("💡 RECOMMENDATIONS FOR BETTER OCR ACCURACY")
        print("=" * 80)
        print()
        print("1. IMAGE QUALITY:")
        print("   • Use 150-300 DPI when scanning")
        print("   • Ensure good lighting and contrast")
        print("   • Avoid shadows and reflections")
        print()
        print("2. HANDWRITING:")
        print("   • Write clearly in BLOCK LETTERS")
        print("   • Use dark ink (black/blue)")
        print("   • Don't write outside the box")
        print()
        print("3. OCR BOX POSITIONING:")
        print("   • Use the enhanced_omr_designer.py to adjust box positions")
        print("   • Make sure boxes align with the actual handwriting areas")
        print("   • Test with a sample scanned sheet first")
        print()
        print("4. EXAM SETTINGS:")
        print("   • Enable OCR boxes in your exam template")
        print("   • Save the template with 'enable_ocr_boxes': True")
        print()
        print("5. CONFIDENCE THRESHOLD:")
        print("   • Low confidence (<50%): Check image quality and handwriting")
        print("   • Medium confidence (50-80%): Acceptable but verify results")
        print("   • High confidence (>80%): Good quality extraction")
        print()


def main():
    """Main diagnostic function"""
    diagnostic = OCRDiagnostic()

    # Step 1: Check installation
    if not diagnostic.check_installation():
        print()
        print("Please install EasyOCR and try again:")
        print("  py -m pip install easyocr")
        return

    # Step 2: Ask for image path
    print("📋 STEP 2: Test OCR on an OMR Sheet")
    print("-" * 80)
    print("Please provide a path to a scanned OMR sheet image.")
    print("Example: C:\\scans\\sheet_001.jpg")
    print()

    image_path = input("Enter image path (or press Enter to skip): ").strip()

    if image_path and Path(image_path).exists():
        print()
        diagnostic.test_extraction_on_image(image_path, save_debug_images=True)
    elif image_path:
        print(f"❌ ERROR: File not found: {image_path}")
        print()
    else:
        print("⏭️  Skipping image test")
        print()

    # Step 3: Show recommendations
    diagnostic.show_recommendations()

    print("=" * 80)
    print("✅ DIAGNOSTIC COMPLETE")
    print("=" * 80)
    print()
    print("Next steps:")
    print("  1. Make sure OCR boxes are enabled in your exam settings")
    print("  2. Use enhanced_omr_designer.py to adjust OCR box positions")
    print("  3. Scan a test sheet and check the extracted ROI images")
    print("  4. Run the scanner with OCR enabled")
    print()


if __name__ == "__main__":
    main()
