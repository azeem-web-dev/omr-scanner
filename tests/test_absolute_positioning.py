"""
Test absolute positioning column assignment
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np
from sklearn.cluster import KMeans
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

print(f"Total bubbles: {len(bubbles)}")

# Cluster rows
cy_array = np.array([[b['cy']] for b in bubbles])
kmeans_row = KMeans(n_clusters=4, n_init=1, max_iter=100, random_state=42).fit(cy_array)
row_labels = kmeans_row.labels_
row_centers = kmeans_row.cluster_centers_.flatten()

for i, b in enumerate(bubbles):
    b['row'] = row_labels[i]

row_order = np.argsort(row_centers)

# ABSOLUTE POSITIONING
grid = [[None for _ in range(10)] for _ in range(4)]
col_width = roi_size[0] / 10  # 68 pixels per column

print(f"\n{'='*80}")
print("ABSOLUTE POSITIONING (Uniform Grid)")
print(f"{'='*80}")
print(f"Column width: {col_width} pixels")

for logical_row_idx in range(4):
    cluster_id = row_order[logical_row_idx]
    row_bubbles = [b for b in bubbles if b['row'] == cluster_id]

    if not row_bubbles:
        continue

    print(f"\nRow {logical_row_idx}: {len(row_bubbles)} bubbles")

    for b in row_bubbles:
        # Calculate column index
        col_idx = int((b['cx'] + col_width / 2) / col_width)
        col_idx = max(0, min(9, col_idx))

        b['col_idx'] = col_idx

        if grid[logical_row_idx][col_idx] is None:
            grid[logical_row_idx][col_idx] = b
            print(f"  Bubble at X={b['cx']} → Column {col_idx}, Fill={b['fill']}")
        else:
            print(f"  Bubble at X={b['cx']} → Column {col_idx} (collision, fill={b['fill']} vs {grid[logical_row_idx][col_idx]['fill']})")
            if b['fill'] > grid[logical_row_idx][col_idx]['fill']:
                grid[logical_row_idx][col_idx] = b
                print(f"    → Replaced with higher fill")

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

    if not row_fills:
        roll_digits.append('?')
        continue

    max_col, max_fill = max(row_fills, key=lambda x: x[1])

    fills = [f for c, f in row_fills]
    other_fills = [f for c, f in row_fills if c != max_col]
    avg_other = np.mean(other_fills) if other_fills else 0

    is_filled = False
    reason = ""

    if avg_other > 0:
        ratio = max_fill / avg_other
        if ratio >= 1.05:
            is_filled = True
            reason = f"ratio {ratio:.2f}x"

    if not is_filled and len(row_fills) >= 7:
        is_filled = True
        reason = f"highest ({max_fill} pixels)"

    if is_filled:
        roll_digits.append(str(max_col))
        print(f"\nRow {row_idx}: Detected digit {max_col} ({reason})")
        for col_idx, fill in row_fills:
            marker = " ← MAX" if col_idx == max_col else ""
            print(f"  Column {col_idx}: {fill} pixels{marker}")
    else:
        roll_digits.append('?')

result = ''.join(roll_digits)
print(f"\n{'='*80}")
print(f"FINAL RESULT: {result}")
print(f"EXPECTED: 1234")
print(f"MATCH: {'✅ YES!' if result == '1234' else '❌ NO'}")
print(f"{'='*80}")
