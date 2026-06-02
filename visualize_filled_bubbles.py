"""
Visualize which bubbles are actually filled in sheet 002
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

# Resize
resized = cv2.resize(image, Config.PROCESSING_SIZE)

# Extract roll number ROI
x1, y1, x2, y2 = Config.ROI_ROLLNO
roi_size = (680, 360)
rollno_roi = resized[y1:y2, x1:x2]
rollno_roi = cv2.resize(rollno_roi, roi_size)

# Save original ROI
cv2.imwrite("ROLL_ROI_ORIGINAL.jpg", rollno_roi)

# Preprocess
gray = cv2.cvtColor(rollno_roi, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (3, 3), 0)
_, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

# Save thresholded image
cv2.imwrite("ROLL_ROI_THRESH.jpg", thresh)

# Find contours
contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# Filter bubbles
bubbles = []
for cnt in contours:
    area = cv2.contourArea(cnt)
    if area > 50:
        x, y, w, h = cv2.boundingRect(cnt)
        aspect_ratio = float(w) / h if h > 0 else 0
        if 0.5 < aspect_ratio < 1.6:
            cx = x + w // 2
            cy = y + h // 2
            mask = np.zeros(thresh.shape, dtype=np.uint8)
            cv2.drawContours(mask, [cnt], -1, 255, -1)
            fill_val = cv2.countNonZero(mask & thresh)
            bubbles.append({'x': x, 'y': y, 'w': w, 'h': h, 'cx': cx, 'cy': cy, 'fill': fill_val})

print(f"Total bubbles: {len(bubbles)}")

# Sort bubbles by position (top to bottom, left to right)
bubbles_sorted = sorted(bubbles, key=lambda b: (b['cy'], b['cx']))

# Group by rows (approximately same Y position)
rows = []
current_row = []
last_cy = None

for b in bubbles_sorted:
    if last_cy is None or abs(b['cy'] - last_cy) < 30:
        current_row.append(b)
        last_cy = b['cy'] if last_cy is None else last_cy
    else:
        if current_row:
            rows.append(current_row)
        current_row = [b]
        last_cy = b['cy']

if current_row:
    rows.append(current_row)

print(f"\nDetected {len(rows)} rows")

# Visualize with fill values
debug_img = rollno_roi.copy()

for row_idx, row in enumerate(rows):
    if row_idx >= 4:  # Only process first 4 rows
        break

    # Sort bubbles in row by X position
    row_sorted = sorted(row, key=lambda b: b['cx'])

    print(f"\nRow {row_idx}: ({len(row_sorted)} bubbles)")

    for col_idx, b in enumerate(row_sorted):
        fill = b['fill']

        # Color code by fill value
        if fill > 2000:
            color = (0, 0, 255)  # Red for very strong fills
            label = f"{col_idx}:{fill}"
        elif fill > 1500:
            color = (0, 165, 255)  # Orange for strong fills
            label = f"{col_idx}:{fill}"
        elif fill > 1200:
            color = (0, 255, 255)  # Yellow for medium fills
            label = f"{col_idx}:{fill}"
        else:
            color = (200, 200, 200)  # Gray for weak fills
            label = f"{col_idx}"

        # Draw rectangle and label
        cv2.rectangle(debug_img, (b['x'], b['y']), (b['x']+b['w'], b['y']+b['h']), color, 2)
        cv2.putText(debug_img, label, (b['x'], b['y']-5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

        print(f"  Position {col_idx}: Fill={fill} pixels (cx={b['cx']})")

    # Show max
    max_bubble = max(row_sorted, key=lambda b: b['fill'])
    max_col = row_sorted.index(max_bubble)
    print(f"  → MAXIMUM at position {max_col}: {max_bubble['fill']} pixels")

# Save visualization
cv2.imwrite("FILL_VALUES_VISUALIZATION.jpg", debug_img)
print(f"\n{'='*80}")
print("Saved visualizations:")
print("  ROLL_ROI_ORIGINAL.jpg - Original roll number region")
print("  ROLL_ROI_THRESH.jpg - Thresholded (what system sees)")
print("  FILL_VALUES_VISUALIZATION.jpg - Color-coded by fill strength")
print("\nColor legend:")
print("  RED: Very strong fill (>2000 pixels)")
print("  ORANGE: Strong fill (>1500 pixels)")
print("  YELLOW: Medium fill (>1200 pixels)")
print("  GRAY: Weak fill (<1200 pixels)")
print(f"{'='*80}")
