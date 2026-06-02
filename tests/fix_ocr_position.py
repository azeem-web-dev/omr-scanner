"""
OCR Position Fixer - Visual Tool
Shows where OCR is reading from and helps adjust coordinates
"""
import cv2
import numpy as np
from pathlib import Path
import sys
import io
import json

# Set UTF-8 encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from ocr_engine import get_ocr_engine
from config import ExamSettings

class OCRPositionFixer:
    """Visual tool to fix OCR box positions"""

    def __init__(self, image_path: str, template_path: str = 'exam_templates/aptitude.json'):
        self.image_path = image_path
        self.template_path = template_path
        self.image = None
        self.settings = None
        self.ocr_engine = get_ocr_engine()

    def load_image_and_template(self):
        """Load the image and template"""
        print("=" * 80)
        print("OCR POSITION FIXER")
        print("=" * 80)
        print()

        # Load image
        print("Loading image...")
        self.image = cv2.imread(self.image_path)
        if self.image is None:
            print(f"❌ ERROR: Could not load image: {self.image_path}")
            return False

        img_height, img_width = self.image.shape[:2]
        print(f"✅ Image loaded: {img_width} x {img_height} pixels")

        # Load template
        print("Loading template...")
        try:
            self.settings = ExamSettings.load_template(self.template_path)
            print(f"✅ Template loaded: {self.settings.name}")
            print(f"   OCR Enabled: {self.settings.enable_ocr_boxes}")
        except Exception as e:
            print(f"❌ ERROR: Could not load template: {e}")
            return False

        return True

    def show_current_extraction(self):
        """Show what OCR is currently extracting"""
        print()
        print("=" * 80)
        print("CURRENT OCR EXTRACTION")
        print("=" * 80)
        print()

        img_height, img_width = self.image.shape[:2]
        scale_x = img_width / 210.0
        scale_y = img_height / 297.0

        print(f"Image scale: {scale_x:.2f} px/mm (X), {scale_y:.2f} px/mm (Y)")
        print()

        # Name box
        print("NAME BOX:")
        print(f"  Position (mm): X={self.settings.name_box_x}, Y={self.settings.name_box_y}")
        print(f"  Size (mm): {self.settings.name_box_width} x {self.settings.name_box_height}")

        name_x1 = int(self.settings.name_box_x * scale_x)
        name_y1 = int(self.settings.name_box_y * scale_y)
        name_x2 = int((self.settings.name_box_x + self.settings.name_box_width) * scale_x)
        name_y2 = int((self.settings.name_box_y + self.settings.name_box_height) * scale_y)

        print(f"  Position (pixels): X1={name_x1}, Y1={name_y1}, X2={name_x2}, Y2={name_y2}")

        # Extract and show
        name_box_coords = (name_x1, name_y1, name_x2, name_y2)
        name, name_conf = self.ocr_engine.extract_name(self.image, name_box_coords)

        print()
        if name:
            print(f"  ✅ EXTRACTED: '{name}'")
            print(f"  📊 Confidence: {name_conf:.2%}")
        else:
            print(f"  ❌ No text extracted")
        print()

        # Roll box
        print("ROLL NUMBER BOX:")
        print(f"  Position (mm): X={self.settings.roll_ocr_box_x}, Y={self.settings.roll_ocr_box_y}")
        print(f"  Size (mm): {self.settings.roll_ocr_box_width} x {self.settings.roll_ocr_box_height}")

        roll_x1 = int(self.settings.roll_ocr_box_x * scale_x)
        roll_y1 = int(self.settings.roll_ocr_box_y * scale_y)
        roll_x2 = int((self.settings.roll_ocr_box_x + self.settings.roll_ocr_box_width) * scale_x)
        roll_y2 = int((self.settings.roll_ocr_box_y + self.settings.roll_ocr_box_height) * scale_y)

        print(f"  Position (pixels): X1={roll_x1}, Y1={roll_y1}, X2={roll_x2}, Y2={roll_y2}")

        # Extract and show
        roll_box_coords = (roll_x1, roll_y1, roll_x2, roll_y2)
        roll, roll_conf = self.ocr_engine.extract_roll_number(self.image, roll_box_coords)

        print()
        if roll:
            print(f"  ✅ EXTRACTED: '{roll}'")
            print(f"  📊 Confidence: {roll_conf:.2%}")
        else:
            print(f"  ❌ No text extracted")
        print()

    def create_visual_debug_image(self, output_path: str):
        """Create a visual debug image showing OCR boxes"""
        print("=" * 80)
        print("CREATING VISUAL DEBUG IMAGE")
        print("=" * 80)
        print()

        img_debug = self.image.copy()
        img_height, img_width = img_debug.shape[:2]
        scale_x = img_width / 210.0
        scale_y = img_height / 297.0

        # Draw name box
        name_x1 = int(self.settings.name_box_x * scale_x)
        name_y1 = int(self.settings.name_box_y * scale_y)
        name_x2 = int((self.settings.name_box_x + self.settings.name_box_width) * scale_x)
        name_y2 = int((self.settings.name_box_y + self.settings.name_box_height) * scale_y)

        cv2.rectangle(img_debug, (name_x1, name_y1), (name_x2, name_y2), (0, 255, 0), 3)
        cv2.putText(img_debug, "NAME BOX", (name_x1, name_y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # Extract name and show
        name_roi = self.image[name_y1:name_y2, name_x1:name_x2]
        name, name_conf = self.ocr_engine.extract_name(self.image, (name_x1, name_y1, name_x2, name_y2))
        if name:
            cv2.putText(img_debug, f"Extracted: {name}", (name_x1, name_y2 + 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Draw roll box
        roll_x1 = int(self.settings.roll_ocr_box_x * scale_x)
        roll_y1 = int(self.settings.roll_ocr_box_y * scale_y)
        roll_x2 = int((self.settings.roll_ocr_box_x + self.settings.roll_ocr_box_width) * scale_x)
        roll_y2 = int((self.settings.roll_ocr_box_y + self.settings.roll_ocr_box_height) * scale_y)

        cv2.rectangle(img_debug, (roll_x1, roll_y1), (roll_x2, roll_y2), (255, 0, 0), 3)
        cv2.putText(img_debug, "ROLL BOX", (roll_x1, roll_y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        # Extract roll and show
        roll_roi = self.image[roll_y1:roll_y2, roll_x1:roll_x2]
        roll, roll_conf = self.ocr_engine.extract_roll_number(self.image, (roll_x1, roll_y1, roll_x2, roll_y2))
        if roll:
            cv2.putText(img_debug, f"Extracted: {roll}", (roll_x1, roll_y2 + 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

        # Save debug image
        cv2.imwrite(output_path, img_debug)
        print(f"✅ Debug image saved: {output_path}")

        # Save ROI images
        base_path = Path(output_path).parent
        name_roi_path = base_path / f"{Path(output_path).stem}_NAME_ROI.jpg"
        roll_roi_path = base_path / f"{Path(output_path).stem}_ROLL_ROI.jpg"

        cv2.imwrite(str(name_roi_path), name_roi)
        cv2.imwrite(str(roll_roi_path), roll_roi)

        print(f"✅ Name ROI saved: {name_roi_path.name}")
        print(f"✅ Roll ROI saved: {roll_roi_path.name}")
        print()

        return output_path

    def suggest_corrections(self):
        """Suggest coordinate corrections"""
        print("=" * 80)
        print("SUGGESTIONS TO FIX WRONG NAMES")
        print("=" * 80)
        print()

        print("If OCR is extracting the WRONG text, the boxes are pointing to the wrong location.")
        print()
        print("HOW TO FIX:")
        print()
        print("1. Open the debug image (OCR_DEBUG.jpg) - it shows GREEN and BLUE boxes")
        print("   - GREEN box = where OCR reads NAME from")
        print("   - BLUE box = where OCR reads ROLL NUMBER from")
        print()
        print("2. Check if the boxes are in the RIGHT location:")
        print("   - Name box should cover the handwritten name area")
        print("   - Roll box should cover the handwritten roll number area")
        print()
        print("3. If boxes are in WRONG location, adjust coordinates:")
        print()
        print("   METHOD 1: Use OMR Designer (RECOMMENDED)")
        print("   ---------")
        print("   a. Run: py enhanced_omr_designer.py")
        print("   b. Load your template")
        print("   c. Go to 'OCR Boxes' tab")
        print("   d. Adjust the X and Y positions:")
        print("      - If box is too far RIGHT → Decrease X")
        print("      - If box is too far LEFT → Increase X")
        print("      - If box is too far DOWN → Decrease Y")
        print("      - If box is too far UP → Increase Y")
        print("   e. Save template")
        print("   f. Re-run this script to verify")
        print()
        print("   METHOD 2: Manual Edit (ADVANCED)")
        print("   ---------")
        print(f"   Edit file: {self.template_path}")
        print()
        print("   Current coordinates:")
        print(f"     \"name_box_x\": {self.settings.name_box_x},")
        print(f"     \"name_box_y\": {self.settings.name_box_y},")
        print(f"     \"name_box_width\": {self.settings.name_box_width},")
        print(f"     \"name_box_height\": {self.settings.name_box_height},")
        print()
        print("   Adjust these values (in millimeters from top-left of A4 page)")
        print("   Save the file and re-run this script")
        print()

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("=" * 80)
        print("OCR POSITION FIXER")
        print("=" * 80)
        print()
        print("USAGE:")
        print("  py fix_ocr_position.py <path_to_scanned_omr_sheet.jpg>")
        print()
        print("EXAMPLE:")
        print("  py fix_ocr_position.py scanned_sheets/sheet_001.jpg")
        print()
        print("This tool will:")
        print("  1. Show you what OCR is currently extracting")
        print("  2. Create a visual debug image showing OCR box positions")
        print("  3. Help you adjust coordinates if names are wrong")
        print()
        return

    image_path = sys.argv[1]

    if not Path(image_path).exists():
        print(f"❌ ERROR: Image not found: {image_path}")
        return

    fixer = OCRPositionFixer(image_path)

    if not fixer.load_image_and_template():
        return

    # Show current extraction
    fixer.show_current_extraction()

    # Create visual debug image
    debug_image_path = str(Path(image_path).parent / "OCR_DEBUG.jpg")
    fixer.create_visual_debug_image(debug_image_path)

    # Show suggestions
    fixer.suggest_corrections()

    print()
    print("=" * 80)
    print("NEXT STEPS:")
    print("=" * 80)
    print()
    print("1. Open the debug image:")
    print(f"   {debug_image_path}")
    print()
    print("2. Check if GREEN box (name) and BLUE box (roll) are in correct positions")
    print()
    print("3. If WRONG:")
    print("   a. Run: py enhanced_omr_designer.py")
    print("   b. Go to 'OCR Boxes' tab")
    print("   c. Adjust X/Y coordinates")
    print("   d. Save template")
    print("   e. Re-run: py fix_ocr_position.py <your_image.jpg>")
    print()
    print("4. Once boxes are CORRECT, scan all your sheets!")
    print()

if __name__ == "__main__":
    main()
