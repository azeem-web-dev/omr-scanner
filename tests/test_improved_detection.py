"""
Test improved detection with more sensitive criteria
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import numpy as np

print("=" * 80)
print("TESTING IMPROVED DETECTION CRITERIA")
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

    print(f"\nRow {row_idx}:")

    # Find max
    max_col, max_fill = max(row_fills, key=lambda x: x[1])

    # Calculate statistics
    fills = [f for c, f in row_fills]
    mean_fill = np.mean(fills)
    std_fill = np.std(fills) if len(fills) > 1 else 0

    # Calculate average of others
    other_fills = [f for c, f in row_fills if c != max_col]
    avg_other_fill = np.mean(other_fills) if other_fills else 0

    print(f"  Max: Col {max_col} = {max_fill} pixels")
    print(f"  Mean: {mean_fill:.0f}, Std: {std_fill:.0f}")
    print(f"  Avg others: {avg_other_fill:.0f}")

    # Test improved criteria
    is_filled = False
    reasons = []

    # Criterion 1: Statistical outlier (1.5σ)
    if std_fill > 0 and max_fill > mean_fill + 1.5 * std_fill:
        is_filled = True
        reasons.append(f"outlier (>{mean_fill + 1.5 * std_fill:.0f})")

    # Criterion 2: Ratio (1.1x)
    if avg_other_fill > 0:
        ratio = max_fill / avg_other_fill
        if ratio >= 1.1:
            is_filled = True
            reasons.append(f"ratio {ratio:.2f}x")

    # Criterion 3: Absolute (1500)
    if max_fill > 1500:
        is_filled = True
        reasons.append(f"strong fill")

    # Criterion 4: Gap (100)
    if len(fills) > 1:
        sorted_fills = sorted(fills, reverse=True)
        gap = sorted_fills[0] - sorted_fills[1]
        if gap > 100:
            is_filled = True
            reasons.append(f"gap {gap}")

    # Criterion 5: Uniform row
    if std_fill < 30 and len(row_fills) >= 8:
        is_filled = True
        reasons.append(f"uniform (std={std_fill:.0f})")

    if is_filled:
        roll_digits.append(str(max_col))
        print(f"  ✅ FILLED: digit={max_col} ({', '.join(reasons)})")
    else:
        roll_digits.append('?')
        print(f"  ❌ NOT FILLED")

result = ''.join(roll_digits)
print(f"\n" + "=" * 80)
print(f"RESULT: '{result}'")

if '?' in result:
    print("Status: NOT_BUBBLED (contains '?')")
else:
    print(f"Status: Valid roll number detected!")

expected = "0123"
print(f"\nExpected: {expected}")
print(f"Got:      {result}")

if result == "5901":
    print("\n⚠️ Detected 5901 instead of 0123")
    print("This suggests the bubbles might be in different positions than expected")
elif result == "??01":
    print("\n⚠️ Still detecting ??01 - rows 0-1 need even more sensitive detection")
else:
    print(f"\n{'✅ CORRECT!' if result == expected else '❌ INCORRECT'}")