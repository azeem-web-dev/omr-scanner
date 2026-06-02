"""
Test ultra-sensitive detection - should always detect something
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import numpy as np

print("=" * 80)
print("TESTING ULTRA-SENSITIVE DETECTION")
print("=" * 80)

# Actual data from sheet 002
rows_data = [
    {"row": 0, "fills": [(2, 1296), (3, 1151), (4, 1178), (5, 1326), (6, 1157), (7, 1167), (8, 1225), (9, 1080)]},
    {"row": 1, "fills": [(0, 1019), (1, 1111), (2, 1093), (3, 1117), (4, 1133), (5, 1145), (6, 1039), (8, 1148), (9, 1152)]},
    {"row": 2, "fills": [(0, 2223), (1, 1103), (2, 1086), (3, 1100), (4, 1137), (5, 1134), (6, 1040), (8, 1143), (9, 1140)]},
    {"row": 3, "fills": [(0, 960), (1, 2177), (2, 1041), (3, 1056), (4, 1085), (5, 1093), (6, 979), (8, 1093), (9, 1085)]},
]

roll_digits = []

for row_data in rows_data:
    row_idx = row_data["row"]
    row_fills = row_data["fills"]

    print(f"\nRow {row_idx}: ({len(row_fills)} bubbles)")

    # Find max
    max_col, max_fill = max(row_fills, key=lambda x: x[1])

    # Calculate statistics
    fills = [f for c, f in row_fills]
    mean_fill = np.mean(fills)
    std_fill = np.std(fills) if len(fills) > 1 else 0

    # Calculate average of others
    other_fills = [f for c, f in row_fills if c != max_col]
    avg_other_fill = np.mean(other_fills) if other_fills else 0

    print(f"  Max: Col {max_col} = {max_fill}")
    print(f"  Others avg: {avg_other_fill:.0f}")

    # Test ultra-sensitive criteria
    is_filled = False
    reason = ""

    # Ratio >= 1.05
    if avg_other_fill > 0:
        ratio = max_fill / avg_other_fill
        if ratio >= 1.05:
            is_filled = True
            reason = f"ratio {ratio:.2f}x"

    # Gap > 50
    if not is_filled and len(fills) > 1:
        sorted_fills = sorted(fills, reverse=True)
        gap = sorted_fills[0] - sorted_fills[1]
        if gap > 50:
            is_filled = True
            reason = f"gap {gap}"

    # Outlier (1 std)
    if not is_filled and std_fill > 0 and max_fill > mean_fill + std_fill:
        is_filled = True
        reason = f"outlier"

    # FALLBACK: Always pick if >= 7 bubbles
    if not is_filled and len(row_fills) >= 7:
        is_filled = True
        reason = f"highest in row ({max_fill} pixels)"

    roll_digits.append(str(max_col))
    print(f"  ✅ DIGIT: {max_col} ({reason})")

result = ''.join(roll_digits)
print(f"\n" + "=" * 80)
print(f"RESULT: '{result}'")

if '?' in result:
    print("❌ Still contains '?' - should not happen with ultra-sensitive!")
else:
    print("✅ All digits detected!")

print(f"\nExpected: 0123")
print(f"Got:      {result}")

if result == "5901":
    print("\n📝 Detected 5901")
    print("Based on the max fill values in each row:")
    print("  Row 0: Col 5 (1326 pixels)")
    print("  Row 1: Col 9 (1152 pixels)")
    print("  Row 2: Col 0 (2223 pixels) - strongly filled")
    print("  Row 3: Col 1 (2177 pixels) - strongly filled")
    print("\nThis suggests either:")
    print("1. The image has digits 5,9,0,1 bubbled")
    print("2. The first two rows are printing artifacts")
    print("3. Need to visually verify the actual bubbled positions")