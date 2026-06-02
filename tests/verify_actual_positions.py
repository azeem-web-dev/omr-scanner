"""
Verify the actual X positions of filled bubbles to understand the offset
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np
from config import Config

# Load image
image_path = "answer_key_page-0002.jpg"
image = cv2.imread(image_path)
resized = cv2.resize(image, Config.PROCESSING_SIZE)

# Extract ROI
x1, y1, x2, y2 = Config.ROI_ROLLNO
roi_size = (680, 360)
rollno_roi = resized[y1:y2, x1:x2]
rollno_roi = cv2.resize(rollno_roi, roi_size)

print(f"ROI size: {roi_size[0]} x {roi_size[1]} pixels")
print(f"Expected column width: {roi_size[0] / 10} pixels")
print(f"\n{'='*80}")
print("EXPECTED COLUMN BOUNDARIES (for 10 columns):")
print(f"{'='*80}")

for col in range(11):
    x_pos = (col / 10.0) * roi_size[0]
    print(f"Column {col if col < 10 else 'end'} boundary: X = {x_pos:.1f}")

print(f"\n{'='*80}")
print("ACTUAL DETECTED BUBBLE POSITIONS (Sheet 002):")
print(f"{'='*80}")

# Show the actual positions from previous detection
rows_data = [
    {"row": 0, "positions": [204, 270, 316, 383, 433, 498, 545, 594, 645]},
    {"row": 1, "positions": [63, 135, 209, 281, 354, 427, 500, 573, 646]},
    {"row": 2, "positions": [63, 135, 209, 281, 354, 427, 500, 573, 646]},
    {"row": 3, "positions": [63, 135, 208, 281, 354, 427, 500, 573, 646]},
]

for row_data in rows_data:
    row_idx = row_data["row"]
    positions = row_data["positions"]

    print(f"\nRow {row_idx}: {len(positions)} bubbles detected")

    for i, x_pos in enumerate(positions):
        # Calculate which column this SHOULD be based on uniform spacing
        expected_col = int((x_pos / roi_size[0]) * 10)
        expected_col = max(0, min(9, expected_col))

        print(f"  Bubble {i}: X={x_pos} → Expected column: {expected_col}")

print(f"\n{'='*80}")
print("ANALYSIS:")
print(f"{'='*80}")
print("\nIf bubbles at positions ①②③④ are filled, they should be at:")
print("  Column 1, Column 2, Column 3, Column 4")
print("\nBased on uniform spacing (68 pixels per column):")
print(f"  Column 1 center: ~{68*1.5:.0f} pixels")
print(f"  Column 2 center: ~{68*2.5:.0f} pixels")
print(f"  Column 3 center: ~{68*3.5:.0f} pixels")
print(f"  Column 4 center: ~{68*4.5:.0f} pixels")
