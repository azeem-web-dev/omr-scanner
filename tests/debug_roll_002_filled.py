"""
Debug script to analyze fill values on FILLED sheet 002
This will help us set the correct thresholds
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np
from sklearn.cluster import KMeans
from config import Config

def analyze_roll_number_bubbles(image_path):
    """Analyze bubble fill values on a sheet"""
    print("=" * 80)
    print(f"ANALYZING BUBBLE FILL VALUES: {image_path}")
    print("=" * 80)

    # Load image
    image = cv2.imread(image_path)
    if image is None:
        print(f"ERROR: Could not load {image_path}")
        return

    print(f"\nImage loaded: {image.shape}")

    # Resize to processing size
    resized = cv2.resize(image, Config.PROCESSING_SIZE, interpolation=cv2.INTER_LINEAR)
    print(f"Resized to: {resized.shape}")

    # Extract ROI
    x1, y1, x2, y2 = Config.ROI_ROLLNO
    roi_size = (680, 360)
    rollno_roi = resized[y1:y2, x1:x2]
    rollno_roi = cv2.resize(rollno_roi, roi_size, interpolation=cv2.INTER_LINEAR)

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

    if len(bubbles) < Config.ROLLNO_MIN_BUBBLES:
        print(f"\n❌ INSUFFICIENT BUBBLES: {len(bubbles)} < {Config.ROLLNO_MIN_BUBBLES}")
        return

    # Cluster into rows and columns
    cy_array = np.array([[b['cy']] for b in bubbles])
    kmeans_row = KMeans(n_clusters=Config.ROLLNO_ROWS, n_init=1, max_iter=100, random_state=42).fit(cy_array)
    row_labels = kmeans_row.labels_
    row_centers = kmeans_row.cluster_centers_.flatten()

    cx_array = np.array([[b['cx']] for b in bubbles])
    kmeans_col = KMeans(n_clusters=Config.ROLLNO_COLS, n_init=1, max_iter=100, random_state=42).fit(cx_array)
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

    # Analyze each row
    print("\n" + "=" * 80)
    print("ROW-BY-ROW ANALYSIS:")
    print("=" * 80)

    for row_idx in range(Config.ROLLNO_ROWS):
        print(f"\nRow {row_idx}:")

        row_fills = []
        for col_idx in range(Config.ROLLNO_COLS):
            b = grid[row_idx][col_idx]
            if b:
                row_fills.append((col_idx, b['fill']))
                print(f"  Col {col_idx}: {b['fill']} pixels")

        if row_fills:
            max_col, max_fill = max(row_fills, key=lambda x: x[1])
            min_col, min_fill = min(row_fills, key=lambda x: x[1])
            avg_fill = sum(f for c, f in row_fills) / len(row_fills)

            other_fills = [f for c, f in row_fills if c != max_col]
            avg_other = sum(other_fills) / len(other_fills) if other_fills else 0

            print(f"  MAX: Col {max_col} = {max_fill} pixels ⭐")
            print(f"  MIN: Col {min_col} = {min_fill} pixels")
            print(f"  AVG: {avg_fill:.0f} pixels")
            print(f"  AVG (excluding max): {avg_other:.0f} pixels")
            print(f"  Ratio (max/avg_other): {max_fill/avg_other:.2f}x" if avg_other > 0 else "  Ratio: N/A")

    # Overall statistics
    all_fills = [b['fill'] for b in bubbles]
    all_fills.sort(reverse=True)

    print("\n" + "=" * 80)
    print("OVERALL STATISTICS:")
    print("=" * 80)
    print(f"Total bubbles: {len(all_fills)}")
    print(f"Min fill: {min(all_fills)}")
    print(f"Max fill: {max(all_fills)}")
    print(f"Average fill: {np.mean(all_fills):.0f}")
    print(f"Median fill: {np.median(all_fills):.0f}")
    print(f"\nTop 10 fill values:")
    for i, fill in enumerate(all_fills[:10]):
        print(f"  {i+1}. {fill} pixels")

    print("\n" + "=" * 80)
    print("RECOMMENDED THRESHOLDS:")
    print("=" * 80)

    # Calculate recommended thresholds
    median = np.median(all_fills)
    top_quartile = np.percentile(all_fills, 75)

    print(f"\nBased on this sheet:")
    print(f"  Median fill: {median:.0f}")
    print(f"  75th percentile: {top_quartile:.0f}")
    print(f"\nSuggested thresholds:")
    print(f"  ABSOLUTE_MIN_FILL: {int(top_quartile * 0.9)}")
    print(f"  RELATIVE_FILL_RATIO: 1.2")

# Test both sheets
print("\n" + "🔍" * 40)
print("COMPARING EMPTY vs FILLED SHEETS")
print("🔍" * 40)

print("\n" + "📄" * 40)
print("SHEET 1: answer_key_page-0001.jpg (EMPTY - no bubbles filled)")
print("📄" * 40)
analyze_roll_number_bubbles("answer_key_page-0001.jpg")

print("\n\n" + "📝" * 40)
print("SHEET 2: answer_key_page-0002.jpg (FILLED - roll no 0123)")
print("📝" * 40)
analyze_roll_number_bubbles("answer_key_page-0002.jpg")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
