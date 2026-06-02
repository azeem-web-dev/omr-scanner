"""
Debug script to test roll number extraction and see actual fill values
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np
from sklearn.cluster import KMeans
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def debug_extract_rollno(image_path):
    """Extract roll number with detailed debugging"""
    print("=" * 80)
    print(f"DEBUGGING ROLL NUMBER EXTRACTION")
    print(f"Image: {image_path}")
    print("=" * 80)

    # Load image
    image = cv2.imread(image_path)
    if image is None:
        print(f"ERROR: Could not load image from {image_path}")
        return

    print(f"Image loaded: {image.shape}")

    # Resize to processing size
    resized = cv2.resize(image, Config.PROCESSING_SIZE, interpolation=cv2.INTER_LINEAR)
    print(f"Resized to: {resized.shape}")

    # Extract ROI
    x1, y1, x2, y2 = Config.ROI_ROLLNO
    print(f"\nROI coordinates: ({x1}, {y1}, {x2}, {y2})")

    roi_size = (680, 360)
    rollno_roi = resized[y1:y2, x1:x2]
    rollno_roi = cv2.resize(rollno_roi, roi_size, interpolation=cv2.INTER_LINEAR)
    print(f"Roll ROI size: {rollno_roi.shape}")

    # Preprocess
    gray = cv2.cvtColor(rollno_roi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Find contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    print(f"\nTotal contours found: {len(contours)}")

    # Filter bubbles
    area_thresh = 50
    aspect_ratio_range = (0.5, 1.6)
    bubbled_contours = []

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > area_thresh:
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = float(w) / h if h > 0 else 0
            if aspect_ratio_range[0] < aspect_ratio < aspect_ratio_range[1]:
                bubbled_contours.append(cnt)

    print(f"Bubbles after filtering: {len(bubbled_contours)}")

    # Calculate fill values
    bubbles = []
    for cnt in bubbled_contours:
        x, y, w, h = cv2.boundingRect(cnt)
        cx = x + w // 2
        cy = y + h // 2
        mask = np.zeros(thresh.shape, dtype=np.uint8)
        cv2.drawContours(mask, [cnt], -1, 255, -1)
        fill_val = cv2.countNonZero(mask & thresh)
        bubbles.append({'cnt': cnt, 'cx': cx, 'cy': cy, 'fill': fill_val})

    # Print all fill values sorted
    print(f"\nAll detected bubble fill values (sorted):")
    fill_values = sorted([b['fill'] for b in bubbles], reverse=True)
    for i, fill in enumerate(fill_values):
        print(f"  Bubble {i+1}: {fill} pixels")

    if len(bubbles) < Config.ROLLNO_MIN_BUBBLES:
        print(f"\n❌ INSUFFICIENT BUBBLES: {len(bubbles)} < {Config.ROLLNO_MIN_BUBBLES}")
        return None

    # Cluster into rows and columns
    cy_array = np.array([[b['cy']] for b in bubbles])
    kmeans_row = KMeans(
        n_clusters=Config.ROLLNO_ROWS,
        n_init=1,
        max_iter=100,
        random_state=42
    ).fit(cy_array)
    row_labels = kmeans_row.labels_
    row_centers = kmeans_row.cluster_centers_.flatten()

    cx_array = np.array([[b['cx']] for b in bubbles])
    kmeans_col = KMeans(
        n_clusters=Config.ROLLNO_COLS,
        n_init=1,
        max_iter=100,
        random_state=42
    ).fit(cx_array)
    col_labels = kmeans_col.labels_
    col_centers = kmeans_col.cluster_centers_.flatten()

    # Assign row/col to each bubble
    for i, b in enumerate(bubbles):
        b['row'] = row_labels[i]
        b['col'] = col_labels[i]

    # Sort rows and columns
    row_order = np.argsort(row_centers)
    col_order = np.argsort(col_centers)

    # Create grid
    grid = [[None for _ in range(Config.ROLLNO_COLS)] for _ in range(Config.ROLLNO_ROWS)]
    for b in bubbles:
        row_idx = np.where(row_order == b['row'])[0][0]
        col_idx = np.where(col_order == b['col'])[0][0]
        grid[row_idx][col_idx] = b

    # Extract roll number with smart detection
    print(f"\n" + "=" * 80)
    print("TESTING SMART FILL DETECTION:")
    print("=" * 80)

    ABSOLUTE_MIN_FILL = 1600
    RELATIVE_FILL_RATIO = 1.3

    roll_digits = []
    has_valid_digit = False

    for row_idx in range(Config.ROLLNO_ROWS):
        # Get all fill values for this row
        row_fills = []
        for col_idx in range(Config.ROLLNO_COLS):
            b = grid[row_idx][col_idx]
            if b:
                row_fills.append((col_idx, b['fill']))

        if not row_fills:
            roll_digits.append('?')
            print(f"Row {row_idx}: No bubbles found")
            continue

        # Find max fill and its digit
        max_col, max_fill = max(row_fills, key=lambda x: x[1])

        # Calculate average fill of OTHER bubbles (excluding max)
        other_fills = [f for c, f in row_fills if c != max_col]
        avg_other_fill = sum(other_fills) / len(other_fills) if other_fills else 0

        # Check if this bubble is actually filled (not just an outline)
        is_filled = (
            max_fill >= ABSOLUTE_MIN_FILL and
            max_fill >= (avg_other_fill * RELATIVE_FILL_RATIO)
        )

        print(f"\nRow {row_idx}:")
        print(f"  Max bubble: col={max_col}, fill={max_fill}")
        print(f"  Other bubbles avg: {avg_other_fill:.0f}")
        print(f"  Absolute check: {max_fill} >= {ABSOLUTE_MIN_FILL} = {max_fill >= ABSOLUTE_MIN_FILL}")
        print(f"  Relative check: {max_fill} >= {avg_other_fill * RELATIVE_FILL_RATIO:.0f} = {max_fill >= (avg_other_fill * RELATIVE_FILL_RATIO)}")

        if is_filled:
            roll_digits.append(str(max_col))
            has_valid_digit = True
            print(f"  → FILLED: digit = {max_col} ✓")
        else:
            roll_digits.append('?')
            print(f"  → NOT FILLED (empty outline) ✗")

    result = ''.join(roll_digits)

    print(f"\n" + "=" * 80)
    print("FINAL RESULT:")
    print("=" * 80)

    # Check if should be NOT_BUBBLED
    if not has_valid_digit or result.count('?') == len(roll_digits):
        print(f"Result: NOT_BUBBLED (no valid digits)")
        print("✓✓✓ CORRECT - Empty sheet detected!")
    elif '?' in result:
        print(f"Result: NOT_BUBBLED (partially bubbled: {result})")
        print("✓✓✓ CORRECT - Partial bubbling detected!")
    else:
        print(f"Result: {result}")
        print("This would be treated as a valid roll number")

    print("\n" + "=" * 80)

if __name__ == "__main__":
    # Test with the answer key page
    image_path = "answer_key_page-0001.jpg"
    debug_extract_rollno(image_path)
