"""
Test OCR with the actual OMR sheet image provided
"""
import cv2
import numpy as np
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 80)
print("TESTING WITH YOUR ACTUAL OMR SHEET")
print("=" * 80)
print()

# Ask for image path
print("I need to test with your actual scanned OMR sheet.")
print("Please save your OMR sheet image and provide the path.")
print()
image_path = input("Enter path to your OMR sheet image: ").strip()

if not image_path:
    print()
    print("No image provided. Here's how to test:")
    print()
    print("1. Save your OMR sheet image (the one with 'AZEEM' on it)")
    print("2. Run: py test_with_your_sheet.py")
    print("3. Enter the path when prompted")
    print()
    sys.exit(0)

# Load image
from pathlib import Path
if not Path(image_path).exists():
    print(f"ERROR: File not found: {image_path}")
    sys.exit(1)

img = cv2.imread(image_path)
if img is None:
    print(f"ERROR: Could not load image: {image_path}")
    sys.exit(1)

print(f"Image loaded: {img.shape[1]} x {img.shape[0]} pixels")
print()

# Load template
from config import ExamSettings
settings = ExamSettings.load_template('exam_templates/aptitude.json')

print("Current OCR coordinates:")
print(f"  name_box_x: {settings.name_box_x} mm")
print(f"  name_box_y: {settings.name_box_y} mm")
print(f"  name_box_width: {settings.name_box_width} mm")
print(f"  name_box_height: {settings.name_box_height} mm")
print()

# Calculate pixel coordinates
img_height, img_width = img.shape[:2]
scale_x = img_width / 210.0
scale_y = img_height / 297.0

print(f"Scale: {scale_x:.2f} px/mm (X), {scale_y:.2f} px/mm (Y)")
print()

# Name box pixels
name_x1 = int(settings.name_box_x * scale_x)
name_y1 = int(settings.name_box_y * scale_y)
name_x2 = int((settings.name_box_x + settings.name_box_width) * scale_x)
name_y2 = int((settings.name_box_y + settings.name_box_height) * scale_y)

print("Name box in pixels:")
print(f"  X1={name_x1}, Y1={name_y1}, X2={name_x2}, Y2={name_y2}")
print()

# Extract ROI
name_roi = img[name_y1:name_y2, name_x1:name_x2]

# Save ROI for inspection
roi_path = str(Path(image_path).parent / "NAME_ROI_DEBUG.jpg")
cv2.imwrite(roi_path, name_roi)
print(f"Saved name ROI to: {roi_path}")
print("OPEN THIS IMAGE to see what OCR is reading!")
print()

# Try OCR
from ocr_engine import get_ocr_engine
ocr = get_ocr_engine()

if not ocr.is_available():
    print("ERROR: OCR engine not available!")
    sys.exit(1)

print("Extracting text with OCR...")
name_box_coords = (name_x1, name_y1, name_x2, name_y2)
name, conf = ocr.extract_name(img, name_box_coords)

print()
print("=" * 80)
print("OCR RESULT")
print("=" * 80)
if name:
    print(f"Extracted: '{name}'")
    print(f"Confidence: {conf:.2%}")
else:
    print("NO TEXT EXTRACTED")
print()

# Create debug image
img_debug = img.copy()
cv2.rectangle(img_debug, (name_x1, name_y1), (name_x2, name_y2), (0, 255, 0), 4)
cv2.putText(img_debug, f"NAME BOX: {name if name else 'EMPTY'}",
            (name_x1, name_y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

debug_path = str(Path(image_path).parent / "OCR_LOCATION_DEBUG.jpg")
cv2.imwrite(debug_path, img_debug)
print(f"Saved debug image to: {debug_path}")
print()

print("=" * 80)
print("WHAT TO DO NEXT")
print("=" * 80)
print()
print("1. Open NAME_ROI_DEBUG.jpg - this shows what OCR is seeing")
print("   - Should show 'AZEEM' clearly")
print("   - If it shows something else, coordinates are still wrong")
print()
print("2. Open OCR_LOCATION_DEBUG.jpg - shows green box on full sheet")
print("   - Green box should cover 'AZEEM'")
print("   - If not, we need to adjust coordinates more")
print()
print("3. Tell me:")
print("   a. What does NAME_ROI_DEBUG.jpg show?")
print("   b. What did OCR extract?")
print("   c. Where is the green box pointing in OCR_LOCATION_DEBUG.jpg?")
print()
