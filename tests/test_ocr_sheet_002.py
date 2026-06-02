"""
Test OCR vs Bubbled Roll Number Comparison with Sheet 002
Expected Results:
- Bubbled Roll No: 0123
- OCR Roll No: 1234
- Should show YELLOW MISMATCH warning
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
from config import Config, ExamSettings
from omr_processor import OMRProcessor

# Import OCR engine
try:
    from ocr_engine import get_ocr_engine, is_ocr_available
    OCR_ENABLED = is_ocr_available()
except ImportError:
    OCR_ENABLED = False
    print("⚠️ OCR engine not available")

print("=" * 80)
print("TESTING OCR vs BUBBLED ROLL NUMBER COMPARISON")
print("Sheet: answer_key_page-0002.jpg")
print("=" * 80)

# Load the image
image_path = "answer_key_page-0002.jpg"
img = cv2.imread(image_path)

if img is None:
    print(f"❌ ERROR: Could not load image from {image_path}")
    sys.exit(1)

print(f"\n✓ Image loaded: {img.shape}")

# Resize to processing size
resized = cv2.resize(img, Config.PROCESSING_SIZE, interpolation=cv2.INTER_LINEAR)
print(f"✓ Resized to: {resized.shape}")

# ========== STEP 1: Extract Bubbled Roll Number ==========
print("\n" + "-" * 80)
print("STEP 1: EXTRACTING BUBBLED ROLL NUMBER")
print("-" * 80)

bubbled_roll = OMRProcessor.extract_rollno_digits(resized, Config.ROI_ROLLNO)
print(f"\n🔵 Bubbled Roll Number: {bubbled_roll}")

if bubbled_roll == "NOT_BUBBLED":
    print("   Status: NOT BUBBLED (empty bubbles)")
elif bubbled_roll:
    print("   Status: Successfully extracted from bubbles")
else:
    print("   Status: Failed to extract")

# ========== STEP 2: Extract OCR Roll Number ==========
print("\n" + "-" * 80)
print("STEP 2: EXTRACTING OCR ROLL NUMBER (HANDWRITTEN)")
print("-" * 80)

ocr_roll = None
ocr_confidence = 0.0

if OCR_ENABLED:
    try:
        ocr_engine = get_ocr_engine()
        if ocr_engine.is_available():
            # Calculate OCR box coordinates (from exam template)
            img_height, img_width = img.shape[:2]

            # PDF size in mm (A4: 210 x 297 mm)
            pdf_width_mm = 210.0
            pdf_height_mm = 297.0

            # Scale factors
            scale_x = img_width / pdf_width_mm
            scale_y = img_height / pdf_height_mm

            # Roll OCR box coordinates (mm to pixels)
            roll_ocr_box_x = 90.0
            roll_ocr_box_y = 30.0
            roll_ocr_box_width = 60.0
            roll_ocr_box_height = 6.0

            roll_x1 = int(roll_ocr_box_x * scale_x)
            roll_y1 = int(roll_ocr_box_y * scale_y)
            roll_x2 = int((roll_ocr_box_x + roll_ocr_box_width) * scale_x)
            roll_y2 = int((roll_ocr_box_y + roll_ocr_box_height) * scale_y)
            roll_ocr_box_coords = (roll_x1, roll_y1, roll_x2, roll_y2)

            print(f"OCR Box Coordinates: ({roll_x1}, {roll_y1}, {roll_x2}, {roll_y2})")

            # Save ROI for debugging
            roll_roi = img[roll_y1:roll_y2, roll_x1:roll_x2]
            cv2.imwrite("ROLL_OCR_ROI_DEBUG.jpg", roll_roi)
            print("✓ Saved ROI debug image: ROLL_OCR_ROI_DEBUG.jpg")

            # Extract roll number
            ocr_roll, ocr_confidence = ocr_engine.extract_roll_number(img, roll_ocr_box_coords)

            print(f"\n📝 OCR Roll Number: {ocr_roll}")
            print(f"   Confidence: {ocr_confidence:.1f}%")

    except Exception as e:
        print(f"❌ OCR Extraction Error: {e}")
else:
    print("❌ OCR engine not available - skipping OCR extraction")

# ========== STEP 3: Compare Roll Numbers ==========
print("\n" + "=" * 80)
print("STEP 3: COMPARING ROLL NUMBERS")
print("=" * 80)

print(f"\n📊 Comparison Results:")
print(f"   Bubbled Roll No:  {bubbled_roll}")
print(f"   OCR Roll No:      {ocr_roll}")

# Normalize for comparison
def normalize_roll_number(roll_no: str) -> str:
    """Normalize roll number for comparison"""
    if not roll_no or roll_no == "NOT_BUBBLED":
        return ""
    return "".join(c for c in roll_no.upper() if c.isalnum())

bubbled_normalized = normalize_roll_number(bubbled_roll) if bubbled_roll else ""
ocr_normalized = normalize_roll_number(ocr_roll) if ocr_roll else ""

print(f"\n   Normalized Bubbled: '{bubbled_normalized}'")
print(f"   Normalized OCR:     '{ocr_normalized}'")

# Determine color and status
if bubbled_roll == "NOT_BUBBLED":
    color = "🔴 RED"
    status = "NOT_BUBBLED"
    message = "Roll number was not properly bubbled on the OMR sheet"
elif ocr_roll and bubbled_normalized and ocr_normalized and bubbled_normalized != ocr_normalized:
    color = "🟡 YELLOW"
    status = "MISMATCH"
    message = f"Bubbled='{bubbled_roll}' vs OCR='{ocr_roll}' (confidence: {ocr_confidence:.1f}%)"
else:
    color = "⚪ NORMAL"
    status = "MATCH or NO OCR"
    message = "Roll numbers match or OCR not available"

print(f"\n" + "=" * 80)
print("FINAL RESULT:")
print("=" * 80)
print(f"Color:   {color}")
print(f"Status:  {status}")
print(f"Message: {message}")

# ========== EXPECTED vs ACTUAL ==========
print("\n" + "=" * 80)
print("VERIFICATION:")
print("=" * 80)

expected_bubbled = "0123"
expected_ocr = "1234"
expected_color = "🟡 YELLOW"
expected_status = "MISMATCH"

print(f"\nExpected:")
print(f"  Bubbled: {expected_bubbled}")
print(f"  OCR:     {expected_ocr}")
print(f"  Color:   {expected_color}")
print(f"  Status:  {expected_status}")

print(f"\nActual:")
print(f"  Bubbled: {bubbled_roll}")
print(f"  OCR:     {ocr_roll}")
print(f"  Color:   {color}")
print(f"  Status:  {status}")

# Check results
tests_passed = 0
tests_failed = 0

if bubbled_roll == expected_bubbled:
    print(f"\n✅ Bubbled roll number: CORRECT")
    tests_passed += 1
else:
    print(f"\n❌ Bubbled roll number: INCORRECT (expected '{expected_bubbled}', got '{bubbled_roll}')")
    tests_failed += 1

if ocr_roll == expected_ocr:
    print(f"✅ OCR roll number: CORRECT")
    tests_passed += 1
else:
    print(f"❌ OCR roll number: INCORRECT (expected '{expected_ocr}', got '{ocr_roll}')")
    tests_failed += 1

if status == expected_status:
    print(f"✅ Mismatch detection: CORRECT")
    tests_passed += 1
else:
    print(f"❌ Mismatch detection: INCORRECT (expected '{expected_status}', got '{status}')")
    tests_failed += 1

if color == expected_color:
    print(f"✅ Color coding: CORRECT")
    tests_passed += 1
else:
    print(f"❌ Color coding: INCORRECT (expected '{expected_color}', got '{color}')")
    tests_failed += 1

print("\n" + "=" * 80)
if tests_failed == 0:
    print("🎉 ALL TESTS PASSED!")
    print("=" * 80)
    print("\nThe OCR comparison feature is working correctly:")
    print("✅ Bubbled roll number extracted correctly (0123)")
    print("✅ OCR roll number extracted correctly (1234)")
    print("✅ Mismatch detected correctly")
    print("✅ Yellow warning will be displayed in results table")
else:
    print(f"⚠️ {tests_failed} TEST(S) FAILED")
    print("=" * 80)

print("\n")
