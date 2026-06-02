"""
Test final fix with Y-based row grouping + absolute column positioning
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

# Preprocess
gray = cv2.cvtColor(rollno_roi, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (3, 3), 0)
_, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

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
            bubbles.append({'cx': cx, 'cy': cy, 'fill': fill_val})

print(f"Total bubbles: {len(bubbles)}\n")

# Y-based row grouping
bubbles_sorted_by_y = sorted(bubbles, key=lambda b: b['cy'])

row_groups = []
current_row = []
last_cy = None

for b in bubbles_sorted_by_y:
    if last_cy is None or abs(b['cy'] - last_cy) < 30:
        current_row.append(b)
        if last_cy is None:
            last_cy = b['cy']
    else:
        if len(current_row) >= 5:
            row_groups.append(current_row)
        current_row = [b]
        last_cy = b['cy']

if current_row and len(current_row) >= 5:
    row_groups.append(current_row)

# Take 4 rows with most bubbles
row_groups = sorted(row_groups, key=lambda r: len(r), reverse=True)[:4]
# Sort by Y position
row_groups = sorted(row_groups, key=lambda r: np.mean([b['cy'] for b in r]))

print(f"{'='*80}")
print("ROW GROUPING")
print(f"{'='*80}")

for row_idx, row_group in enumerate(row_groups):
    avg_y = np.mean([b['cy'] for b in row_group])
    print(f"Row {row_idx}: {len(row_group)} bubbles at Y≈{avg_y:.0f}")
    for b in row_group:
        b['row'] = row_idx

# Absolute column positioning
grid = [[None for _ in range(10)] for _ in range(4)]
col_width = roi_size[0] / 10

print(f"\n{'='*80}")
print("COLUMN ASSIGNMENT")
print(f"{'='*80}")

for logical_row_idx in range(len(row_groups)):
    row_bubbles = [b for b in bubbles if b.get('row') == logical_row_idx]

    print(f"\nRow {logical_row_idx}:")

    for b in row_bubbles:
        col_idx = int((b['cx'] + col_width / 2) / col_width)
        col_idx = max(0, min(9, col_idx))

        if grid[logical_row_idx][col_idx] is None:
            grid[logical_row_idx][col_idx] = b
            print(f"  X={b['cx']} → Column {col_idx}, Fill={b['fill']}")
        else:
            if b['fill'] > grid[logical_row_idx][col_idx]['fill']:
                grid[logical_row_idx][col_idx] = b

# Detect roll number
print(f"\n{'='*80}")
print("ROLL NUMBER DETECTION")
print(f"{'='*80}")

roll_digits = []
for row_idx in range(4):
    row_fills = []
    for col_idx in range(10):
        b = grid[row_idx][col_idx]
        if b:
            row_fills.append((col_idx, b['fill']))

    if not row_fills or len(row_fills) < 5:
        roll_digits.append('?')
        continue

    max_col, max_fill = max(row_fills, key=lambda x: x[1])

    fills = [f for c, f in row_fills]
    other_fills = [f for c, f in row_fills if c != max_col]
    avg_other = np.mean(other_fills) if other_fills else 0

    is_filled = False
    if avg_other > 0 and max_fill / avg_other >= 1.05:
        is_filled = True
    if not is_filled and len(row_fills) >= 7:
        is_filled = True

    if is_filled:
        roll_digits.append(str(max_col))
        print(f"\nRow {row_idx}: Digit {max_col} (fill={max_fill})")
    else:
        roll_digits.append('?')

result = ''.join(roll_digits)
print(f"\n{'='*80}")
print(f"FINAL RESULT: {result}")
print(f"EXPECTED: 1234")
print(f"MATCH: {'✅ CORRECT!' if result == '1234' else '❌ INCORRECT'}")
print(f"{'='*80}")
