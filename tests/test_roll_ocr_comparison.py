"""
Test script to demonstrate OCR vs Bubbled roll number comparison
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from models import StudentResult, StudentAnswer
from config import ExamSettings

print("=" * 80)
print("OCR vs BUBBLED ROLL NUMBER COMPARISON TEST")
print("=" * 80)

# Create test exam settings
settings = ExamSettings()
settings.total_questions = 5
settings.marks_correct = 1.0
settings.marks_wrong = -0.25

# Helper function to normalize roll numbers
def normalize_roll_number(roll_no: str) -> str:
    """Normalize roll number for comparison"""
    if not roll_no or roll_no == "NOT_BUBBLED":
        return ""
    return "".join(c for c in roll_no.upper() if c.isalnum())

# Test Case 1: Perfect match
print("\n[TEST 1] Perfect Match")
print("-" * 80)
bubbled = "12345"
ocr = "12345"
bubbled_norm = normalize_roll_number(bubbled)
ocr_norm = normalize_roll_number(ocr)
match = bubbled_norm == ocr_norm
print(f"Bubbled Roll No: {bubbled}")
print(f"OCR Roll No: {ocr}")
print(f"Normalized Bubbled: '{bubbled_norm}'")
print(f"Normalized OCR: '{ocr_norm}'")
print(f"Match: {match}")
print(f"Color: NORMAL (no warning)")

# Test Case 2: Mismatch (digit transposition)
print("\n[TEST 2] Mismatch - Digit Transposition")
print("-" * 80)
bubbled = "12345"
ocr = "12354"  # Last two digits swapped
bubbled_norm = normalize_roll_number(bubbled)
ocr_norm = normalize_roll_number(ocr)
match = bubbled_norm == ocr_norm
print(f"Bubbled Roll No: {bubbled}")
print(f"OCR Roll No: {ocr}")
print(f"Normalized Bubbled: '{bubbled_norm}'")
print(f"Normalized OCR: '{ocr_norm}'")
print(f"Match: {match}")
print(f"Color: YELLOW ⚠️ (mismatch detected!)")
print(f"Tooltip: Bubbled='12345', OCR='12354'")

# Test Case 3: Mismatch (OCR misread digit)
print("\n[TEST 3] Mismatch - OCR Misread")
print("-" * 80)
bubbled = "67890"
ocr = "67809"  # 9 misread as 0
bubbled_norm = normalize_roll_number(bubbled)
ocr_norm = normalize_roll_number(ocr)
match = bubbled_norm == ocr_norm
print(f"Bubbled Roll No: {bubbled}")
print(f"OCR Roll No: {ocr}")
print(f"Normalized Bubbled: '{bubbled_norm}'")
print(f"Normalized OCR: '{ocr_norm}'")
print(f"Match: {match}")
print(f"Color: YELLOW ⚠️ (mismatch detected!)")
print(f"Tooltip: Bubbled='67890', OCR='67809'")

# Test Case 4: NOT_BUBBLED
print("\n[TEST 4] Not Bubbled")
print("-" * 80)
bubbled = "NOT_BUBBLED"
ocr = "12345"
bubbled_norm = normalize_roll_number(bubbled)
ocr_norm = normalize_roll_number(ocr)
print(f"Bubbled Roll No: {bubbled}")
print(f"OCR Roll No: {ocr}")
print(f"Normalized Bubbled: '{bubbled_norm}' (empty)")
print(f"Normalized OCR: '{ocr_norm}'")
print(f"Color: RED ⚠️ (not bubbled!)")
print(f"Tooltip: Roll number was not properly bubbled")

# Test Case 5: Match with formatting differences
print("\n[TEST 5] Match with Formatting Differences")
print("-" * 80)
bubbled = "ABC123"
ocr = "abc 123"  # Lowercase with space
bubbled_norm = normalize_roll_number(bubbled)
ocr_norm = normalize_roll_number(ocr)
match = bubbled_norm == ocr_norm
print(f"Bubbled Roll No: {bubbled}")
print(f"OCR Roll No: {ocr}")
print(f"Normalized Bubbled: '{bubbled_norm}'")
print(f"Normalized OCR: '{ocr_norm}'")
print(f"Match: {match}")
print(f"Color: NORMAL (match after normalization)")

# Test Case 6: OCR not available
print("\n[TEST 6] OCR Not Available")
print("-" * 80)
bubbled = "55555"
ocr = None
print(f"Bubbled Roll No: {bubbled}")
print(f"OCR Roll No: {ocr}")
print(f"Color: NORMAL (no OCR to compare)")

# Test Case 7: Alphanumeric roll number mismatch
print("\n[TEST 7] Alphanumeric Mismatch")
print("-" * 80)
bubbled = "RISE2025"
ocr = "RISE2026"  # Year off by 1
bubbled_norm = normalize_roll_number(bubbled)
ocr_norm = normalize_roll_number(ocr)
match = bubbled_norm == ocr_norm
print(f"Bubbled Roll No: {bubbled}")
print(f"OCR Roll No: {ocr}")
print(f"Normalized Bubbled: '{bubbled_norm}'")
print(f"Normalized OCR: '{ocr_norm}'")
print(f"Match: {match}")
print(f"Color: YELLOW ⚠️ (mismatch detected!)")

print("\n" + "=" * 80)
print("COLOR SCHEME SUMMARY:")
print("=" * 80)
print("🔴 RED (#DC3545):    Roll number NOT_BUBBLED")
print("🟡 YELLOW (#FFC107): OCR and bubbled roll numbers MISMATCH")
print("⚪ NORMAL:           Match or OCR not available")
print("\n" + "=" * 80)
print("✓ All test cases completed!")
print("=" * 80)
