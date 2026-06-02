"""
Enable OCR Boxes in Exam Templates
Quick script to enable OCR name extraction in existing exam templates
"""
import json
from pathlib import Path
import sys
import io

# Set UTF-8 encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def enable_ocr_in_template(template_path: str):
    """Enable OCR boxes in an exam template file"""

    template_file = Path(template_path)

    if not template_file.exists():
        print(f"❌ ERROR: Template file not found: {template_path}")
        return False

    try:
        # Load existing template
        with open(template_file, 'r', encoding='utf-8') as f:
            template = json.load(f)

        print(f"📄 Loaded template: {template_file.name}")
        print(f"   Exam: {template.get('name', 'Unknown')}")
        print()

        # Check if OCR is already enabled
        if template.get('enable_ocr_boxes', False):
            print("✅ OCR boxes are already enabled!")
            print()
            return True

        # Enable OCR boxes
        template['enable_ocr_boxes'] = True

        # Add default OCR box coordinates if not present
        if 'name_box_x' not in template:
            template['name_box_label'] = 'Name:'
            template['name_box_x'] = 70.0
            template['name_box_y'] = 25.0
            template['name_box_width'] = 90.0
            template['name_box_height'] = 8.0

        if 'roll_ocr_box_x' not in template:
            template['roll_ocr_box_label'] = 'Roll No:'
            template['roll_ocr_box_x'] = 70.0
            template['roll_ocr_box_y'] = 35.0
            template['roll_ocr_box_width'] = 40.0
            template['roll_ocr_box_height'] = 8.0

        # Save updated template
        with open(template_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, indent=2)

        print("✅ OCR boxes have been enabled!")
        print()
        print("OCR Box Settings:")
        print(f"  Name Box: {template['name_box_x']}mm x {template['name_box_y']}mm")
        print(f"            (Width: {template['name_box_width']}mm, Height: {template['name_box_height']}mm)")
        print(f"  Roll Box: {template['roll_ocr_box_x']}mm x {template['roll_ocr_box_y']}mm")
        print(f"            (Width: {template['roll_ocr_box_width']}mm, Height: {template['roll_ocr_box_height']}mm)")
        print()
        return True

    except Exception as e:
        print(f"❌ ERROR: Failed to update template: {e}")
        return False


def enable_ocr_in_all_templates(templates_dir: str = "exam_templates"):
    """Enable OCR in all template files in a directory"""

    templates_path = Path(templates_dir)

    if not templates_path.exists():
        print(f"❌ ERROR: Templates directory not found: {templates_dir}")
        print("   Creating directory...")
        templates_path.mkdir(parents=True, exist_ok=True)
        return

    # Find all JSON template files
    template_files = list(templates_path.glob("*.json"))

    if not template_files:
        print(f"⚠️  No template files found in: {templates_dir}")
        return

    print(f"Found {len(template_files)} template file(s)")
    print("=" * 80)
    print()

    success_count = 0
    for template_file in template_files:
        if enable_ocr_in_template(str(template_file)):
            success_count += 1
        print()

    print("=" * 80)
    print(f"✅ Successfully updated {success_count}/{len(template_files)} template(s)")


def main():
    """Main function"""
    print("=" * 80)
    print("OCR BOXES ENABLER")
    print("Enable OCR name extraction in your exam templates")
    print("=" * 80)
    print()

    if len(sys.argv) > 1:
        # Enable OCR in specific template file
        template_path = sys.argv[1]
        enable_ocr_in_template(template_path)
    else:
        # Enable OCR in all templates in exam_templates directory
        print("Mode: Enable OCR in all exam templates")
        print()

        # Check if exam_templates exists
        templates_dir = Path("exam_templates")
        if not templates_dir.exists():
            print("Creating exam_templates directory...")
            templates_dir.mkdir(parents=True, exist_ok=True)

        enable_ocr_in_all_templates("exam_templates")

    print()
    print("Next steps:")
    print("  1. Open enhanced_omr_designer.py to adjust OCR box positions if needed")
    print("  2. Generate a new OMR sheet PDF with OCR boxes visible")
    print("  3. Print and scan a test sheet")
    print("  4. Run ocr_diagnostic_tool.py to test extraction")
    print("  5. Start scanning with OCR enabled!")
    print()
    print("Note: Make sure EasyOCR is installed:")
    print("  py -m pip install easyocr")
    print()


if __name__ == "__main__":
    main()
