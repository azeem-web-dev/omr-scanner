"""
Test new threshold with sheet 002 data
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 80)
print("TESTING NEW THRESHOLD LOGIC")
print("=" * 80)

# Actual data from sheet 002
rows_data = [
    {"row": 0, "max_col": 5, "max_fill": 1326, "avg_other": 1179, "ratio": 1.12},
    {"row": 1, "max_col": 9, "max_fill": 1152, "avg_other": 1101, "ratio": 1.05},
    {"row": 2, "max_col": 0, "max_fill": 2223, "avg_other": 1110, "ratio": 2.00},
    {"row": 3, "max_col": 1, "max_fill": 2177, "avg_other": 1049, "ratio": 2.08},
]

print("\nTesting with RELATIVE_FILL_RATIO = 1.5:")
print("-" * 80)

roll_digits = []
THRESHOLD = 1.5

for data in rows_data:
    is_filled = data["ratio"] >= THRESHOLD
    digit = str(data["max_col"]) if is_filled else '?'
    roll_digits.append(digit)

    status = "✓ FILLED" if is_filled else "✗ NOT FILLED"
    print(f"Row {data['row']}: ratio={data['ratio']:.2f}x, threshold={THRESHOLD}x → digit='{digit}' {status}")

result = ''.join(roll_digits)
has_question_marks = '?' in result

print(f"\nResult: '{result}'")

if has_question_marks:
    print("Status: NOT_BUBBLED (contains '?')")
    print("⚠️ PROBLEM: Expected '0123' but got '??01'")
else:
    print(f"Status: Valid roll number")

print("\n" + "=" * 80)
print("TRYING LOWER THRESHOLD = 1.15:")
print("=" * 80)

roll_digits_2 = []
THRESHOLD_2 = 1.15

for data in rows_data:
    is_filled = data["ratio"] >= THRESHOLD_2
    digit = str(data["max_col"]) if is_filled else '?'
    roll_digits_2.append(digit)

    status = "✓ FILLED" if is_filled else "✗ NOT FILLED"
    print(f"Row {data['row']}: ratio={data['ratio']:.2f}x, threshold={THRESHOLD_2}x → digit='{digit}' {status}")

result_2 = ''.join(roll_digits_2)
has_question_marks_2 = '?' in result_2

print(f"\nResult: '{result_2}'")

if not has_question_marks_2:
    print("✅ SUCCESS: All digits detected!")
    print(f"Roll number: {result_2}")
    if result_2 == "5901":
        print("⚠️ But this is '5901', not '0123'!")
        print("The image might have different bubbles filled than expected.")
else:
    print(f"Status: NOT_BUBBLED (contains '?')")

print("\n" + "=" * 80)
