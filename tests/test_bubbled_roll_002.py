"""
Quick test: Extract bubbled roll number from sheet 002
Expected: 0123
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import cv2
from config import Config
from omr_processor import OMRProcessor

print("=" * 80)
print("TESTING BUBBLED ROLL NUMBER EXTRACTION - SHEET 002")
print("=" * 80)

# Load image
img = cv2.imread("answer_key_page-0002.jpg")
if img is None:
    print("ERROR: Could not load image")
    sys.exit(1)

print(f"\n✓ Image loaded: {img.shape}")

# Resize
resized = cv2.resize(img, Config.PROCESSING_SIZE, interpolation=cv2.INTER_LINEAR)
print(f"✓ Resized to: {resized.shape}")

# Extract roll number from bubbles
print("\nExtracting bubbled roll number...")
bubbled_roll = OMRProcessor.extract_rollno_digits(resized, Config.ROI_ROLLNO)

print("\n" + "=" * 80)
print("RESULT:")
print("=" * 80)
print(f"Bubbled Roll Number: {bubbled_roll}")

expected = "0123"
if bubbled_roll == expected:
    print(f"✅ CORRECT! (expected: {expected})")
else:
    print(f"❌ INCORRECT (expected: {expected}, got: {bubbled_roll})")

print("\n" + "=" * 80)
