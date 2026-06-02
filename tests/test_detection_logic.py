"""
Test the actual detection logic to see why it's returning NOT_BUBBLED
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np
from sklearn.cluster import KMeans
from config import Config

def test_full_detection(image_path):
    """Run the full detection algorithm with detailed output"""
    print("=" * 80)
    print("TESTING FULL DETECTION ALGORITHM")
    print("=" * 80)

    # Load and preprocess
    image = cv2.imread(image_path)
    resized = cv2.resize(image, Config.PROCESSING_SIZE)
    x1, y1, x2, y2 = Config.ROI_ROLLNO
    roi_size = (680, 360)
    rollno_roi = resized[y1:y2, x1:x2]
    rollno_roi = cv2.resize(rollno_roi, roi_size)

    # Preprocess
    gray = cv2.cvtColor(rollno_roi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Find and filter contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    bubbled_contours = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 50:
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = float(w) / h if h > 0 else 0
            if 0.5 < aspect_ratio < 1.6:
                bubbled_contours.append(cnt)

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

    print(f"Bubbles detected: {len(bubbles)}")

    if len(bubbles) < 20:
        print("NOT ENOUGH BUBBLES!")
        return "NOT_BUBBLED"

    # Cluster
    cy_array = np.array([[b['cy']] for b in bubbles])
    kmeans_row = KMeans(n_clusters=4, n_init=1, max_iter=100, random_state=42).fit(cy_array)
    row_labels = kmeans_row.labels_
    row_centers = kmeans_row.cluster_centers_.flatten()

    cx_array = np.array([[b['cx']] for b in bubbles])
    kmeans_col = KMeans(n_clusters=10, n_init=1, max_iter=100, random_state=42).fit(cx_array)
    col_labels = kmeans_col.labels_
    col_centers = kmeans_col.cluster_centers_.flatten()

    # Assign row/col
    for i, b in enumerate(bubbles):
        b['row'] = row_labels[i]
        b['col'] = col_labels[i]

    # Sort rows and columns
    row_order = np.argsort(row_centers)
    col_order = np.argsort(col_centers)

    # Create grid
    grid = [[None for _ in range(10)] for _ in range(4)]
    for b in bubbles:
        row_idx = np.where(row_order == b['row'])[0][0]
        col_idx = np.where(col_order == b['col'])[0][0]
        grid[row_idx][col_idx] = b

    # NOW TEST DETECTION LOGIC
    print("\n" + "=" * 80)
    print("TESTING EACH ROW:")
    print("=" * 80)

    roll_digits = []
    has_valid_digit = False

    for row_idx in range(4):
        print(f"\nRow {row_idx}:")

        # Get all fill values for this row
        row_fills = []
        for col_idx in range(10):
            b = grid[row_idx][col_idx]
            if b:
                row_fills.append((col_idx, b['fill']))
                print(f"  Col {col_idx}: {b['fill']} pixels")

        print(f"  Total bubbles in row: {len(row_fills)}")

        # Check the problematic condition
        if not row_fills:
            print("  ❌ NO BUBBLES IN ROW!")
            roll_digits.append('?')
            continue

        if len(row_fills) < 5:
            print(f"  ❌ INSUFFICIENT BUBBLES: {len(row_fills)} < 5")
            roll_digits.append('?')
            continue

        # Find max fill
        max_col, max_fill = max(row_fills, key=lambda x: x[1])
        fills = [f for c, f in row_fills]
        mean_fill = np.mean(fills)
        std_fill = np.std(fills) if len(fills) > 1 else 0

        print(f"  Max: Col {max_col} = {max_fill} pixels")
        print(f"  Mean: {mean_fill:.0f}, Std: {std_fill:.0f}")

        # Test each criterion
        is_filled = False
        reasons = []

        # Criterion 1: Statistical outlier
        if std_fill > 0 and max_fill > mean_fill + 2 * std_fill:
            is_filled = True
            reasons.append(f"statistical outlier")

        # Criterion 2: Ratio
        other_fills = [f for c, f in row_fills if c != max_col]
        if other_fills:
            avg_other = np.mean(other_fills)
            ratio = max_fill / avg_other
            if ratio >= 1.2:
                is_filled = True
                reasons.append(f"ratio {ratio:.2f}x")

        # Criterion 3: Absolute
        if max_fill > 1800:
            is_filled = True
            reasons.append(f"strong fill")

        # Criterion 4: Gap
        if len(fills) > 1:
            sorted_fills = sorted(fills, reverse=True)
            gap = sorted_fills[0] - sorted_fills[1]
            if gap > 200:
                is_filled = True
                reasons.append(f"gap {gap}")

        if is_filled:
            roll_digits.append(str(max_col))
            has_valid_digit = True
            print(f"  ✅ FILLED: digit={max_col} ({', '.join(reasons)})")
        else:
            roll_digits.append('?')
            print(f"  ❌ NOT FILLED")

    result = ''.join(roll_digits)
    print(f"\n" + "=" * 80)
    print(f"RESULT: '{result}'")

    if '?' in result:
        print("Contains '?' → NOT_BUBBLED")
        return "NOT_BUBBLED"
    elif not has_valid_digit:
        print("No valid digits → NOT_BUBBLED")
        return "NOT_BUBBLED"
    else:
        print(f"Valid roll number: {result}")
        return result

# Test
result = test_full_detection("answer_key_page-0002.jpg")
print(f"\nFINAL: {result}")