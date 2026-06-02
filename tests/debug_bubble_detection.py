"""
Debug why sheet 002 with bubbled roll number shows as NOT_BUBBLED
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np
from sklearn.cluster import KMeans
from config import Config
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def debug_roll_detection(image_path):
    """Debug roll number detection step by step"""
    print("=" * 80)
    print(f"DEBUGGING ROLL NUMBER DETECTION: {image_path}")
    print("=" * 80)

    # Load image
    image = cv2.imread(image_path)
    if image is None:
        print(f"ERROR: Could not load {image_path}")
        return

    print(f"\n1. Image loaded: {image.shape}")

    # Resize to processing size
    resized = cv2.resize(image, Config.PROCESSING_SIZE, interpolation=cv2.INTER_LINEAR)
    print(f"2. Resized to: {resized.shape}")

    # Extract ROI
    x1, y1, x2, y2 = Config.ROI_ROLLNO
    print(f"3. ROI coordinates: ({x1}, {y1}, {x2}, {y2})")

    roi_size = (680, 360)
    rollno_roi = resized[y1:y2, x1:x2]

    # Check if ROI is valid
    if rollno_roi.size == 0:
        print("ERROR: ROI is empty!")
        return

    print(f"4. ROI extracted: {rollno_roi.shape}")

    # Save ROI for inspection
    cv2.imwrite("DEBUG_ROI_ORIGINAL.jpg", rollno_roi)
    print("   Saved: DEBUG_ROI_ORIGINAL.jpg")

    rollno_roi = cv2.resize(rollno_roi, roi_size, interpolation=cv2.INTER_LINEAR)
    print(f"5. ROI resized to: {rollno_roi.shape}")

    # Preprocess
    gray = cv2.cvtColor(rollno_roi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Save preprocessed images
    cv2.imwrite("DEBUG_GRAY.jpg", gray)
    cv2.imwrite("DEBUG_THRESH.jpg", thresh)
    print("   Saved: DEBUG_GRAY.jpg, DEBUG_THRESH.jpg")

    # Find contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    print(f"\n6. Total contours found: {len(contours)}")

    # Analyze contour areas
    areas = [cv2.contourArea(c) for c in contours]
    if areas:
        print(f"   Area range: {min(areas):.0f} to {max(areas):.0f}")
        print(f"   Area distribution:")
        for i in range(0, int(max(areas)), 100):
            count = sum(1 for a in areas if i <= a < i+100)
            if count > 0:
                print(f"      {i:4d}-{i+99:4d}: {'*' * count} ({count})")

    # Filter bubbles with relaxed criteria
    area_thresh = 50
    aspect_ratio_range = (0.5, 1.6)
    bubbled_contours = []

    print(f"\n7. Filtering with area > {area_thresh} and aspect ratio {aspect_ratio_range}")

    for i, cnt in enumerate(contours):
        area = cv2.contourArea(cnt)
        if area > area_thresh:
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = float(w) / h if h > 0 else 0

            if i < 10:  # Show first 10 for debugging
                print(f"   Contour {i}: area={area:.0f}, aspect={aspect_ratio:.2f}", end="")

            if aspect_ratio_range[0] < aspect_ratio < aspect_ratio_range[1]:
                bubbled_contours.append(cnt)
                if i < 10:
                    print(" ✓ ACCEPTED")
            else:
                if i < 10:
                    print(" ✗ REJECTED (aspect)")
        elif i < 10:
            print(f"   Contour {i}: area={area:.0f} ✗ REJECTED (too small)")

    print(f"\n8. Bubbles after filtering: {len(bubbled_contours)}")

    if len(bubbled_contours) < 20:
        print(f"   ⚠️ WARNING: Need at least 20 bubbles, only found {len(bubbled_contours)}")
        print(f"   This will likely result in NOT_BUBBLED!")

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

    if bubbles:
        fills = [b['fill'] for b in bubbles]
        print(f"\n9. Fill values:")
        print(f"   Min: {min(fills)}, Max: {max(fills)}, Mean: {np.mean(fills):.0f}")

    # Draw detected bubbles on image
    debug_img = rollno_roi.copy()
    for b in bubbles:
        cv2.circle(debug_img, (b['cx'], b['cy']), 15, (0, 255, 0), 2)
        cv2.putText(debug_img, str(b['fill']), (b['cx']-20, b['cy']-20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)

    cv2.imwrite("DEBUG_BUBBLES_DETECTED.jpg", debug_img)
    print("\n   Saved: DEBUG_BUBBLES_DETECTED.jpg (green circles = detected bubbles)")

    # Check if we have enough bubbles to proceed
    MIN_BUBBLES = 20  # We need at least 4 rows * 5 cols minimum
    if len(bubbles) < MIN_BUBBLES:
        print(f"\n❌ FAILURE: Only {len(bubbles)} bubbles found, need at least {MIN_BUBBLES}")
        print("   This is why it returns NOT_BUBBLED!")
        return "NOT_BUBBLED"

    # Continue with clustering if enough bubbles
    print(f"\n10. Attempting clustering with {len(bubbles)} bubbles...")

    try:
        # Cluster into 4 rows
        cy_array = np.array([[b['cy']] for b in bubbles])
        kmeans_row = KMeans(n_clusters=4, n_init=1, max_iter=100, random_state=42).fit(cy_array)

        # Cluster into 10 columns
        cx_array = np.array([[b['cx']] for b in bubbles])
        kmeans_col = KMeans(n_clusters=10, n_init=1, max_iter=100, random_state=42).fit(cx_array)

        print("   ✓ Clustering successful")

        # Create grid and extract digits
        # ... (rest of the algorithm)

    except Exception as e:
        print(f"   ❌ Clustering failed: {e}")
        return "NOT_BUBBLED"

    print("\n" + "=" * 80)
    print("DEBUG COMPLETE - Check generated images for visual inspection")
    print("=" * 80)

# Run debug on sheet 002
debug_roll_detection("answer_key_page-0002.jpg")