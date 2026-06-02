"""
Check if row clustering is correct - might be detecting header row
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

print(f"\n{'='*80}")
print("ROW CLUSTERING ANALYSIS")
print(f"{'='*80}")

for logical_row_idx in range(4):
    cluster_id = row_order[logical_row_idx]
    row_center_y = row_centers[cluster_id]
    row_bubbles = [b for b in bubbles if b['row'] == cluster_id]

    print(f"\nLogical Row {logical_row_idx}:")
    print(f"  Cluster ID: {cluster_id}")
    print(f"  Center Y: {row_center_y:.1f}")
    print(f"  Bubble count: {len(row_bubbles)}")

    if row_bubbles:
        x_positions = [b['cx'] for b in row_bubbles]
        min_x = min(x_positions)
        max_x = max(x_positions)
        print(f"  X range: {min_x} - {max_x}")

        # Show first and last bubble positions
        sorted_bubbles = sorted(row_bubbles, key=lambda b: b['cx'])
        print(f"  First bubble: X={sorted_bubbles[0]['cx']}, Y={sorted_bubbles[0]['cy']}")
        print(f"  Last bubble: X={sorted_bubbles[-1]['cx']}, Y={sorted_bubbles[-1]['cy']}")

print(f"\n{'='*80}")
print("ANALYSIS:")
print(f"{'='*80}")
print("\nExpected layout (4 data rows for digits):")
print("  Row 0: First digit")
print("  Row 1: Second digit")
print("  Row 2: Third digit")
print("  Row 3: Fourth digit")

print("\nIf Row 0 has different X range, it might be:")
print("  - A header row with column labels (should be filtered out)")
print("  - A data row with fewer detected bubbles")

print(f"\nROI Height: {roi_size[1]} pixels")
print(f"Expected row spacing: ~{roi_size[1] / 5} pixels (if 4 data rows + 1 header)")
