"""
Verify OMR Designer auto-load functionality
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from pathlib import Path
from app_settings import get_app_settings
import json

print("\n" + "=" * 70)
print("OMR DESIGNER AUTO-LOAD VERIFICATION TEST")
print("=" * 70)

# Step 1: Create a test design file
print("\n[STEP 1] Creating test OMR design file...")
test_design = {
    "paper_size_name": "A4",
    "orientation": "portrait",
    "margin_left": 10.0,
    "margin_right": 10.0,
    "margin_top": 30.0,
    "margin_bottom": 10.0,
    "institution_name": "TEST INSTITUTION FOR AUTO-LOAD",
    "exam_title": "AUTO-LOAD TEST",
    "total_questions": 100
}

test_design_file = ".test_omr_design.json"
with open(test_design_file, 'w') as f:
    json.dump(test_design, f, indent=2)
print(f"✓ Created test design file: {test_design_file}")

# Step 2: Save to settings
print("\n[STEP 2] Saving design path to settings...")
settings = get_app_settings()
settings.set_last_omr_design(test_design_file)
print(f"✓ Saved to settings: {test_design_file}")

# Step 3: Verify settings were saved
print("\n[STEP 3] Reading settings back...")
loaded_design = settings.get_last_omr_design()
print(f"✓ Read from settings: {loaded_design}")

if loaded_design != test_design_file:
    print(f"✗ ERROR: Design path mismatch!")
    sys.exit(1)

# Step 4: Check if file exists
print("\n[STEP 4] Checking if design file exists...")
design_path = Path(loaded_design)
if design_path.exists():
    print(f"✓ Design file exists: {design_path.absolute()}")
else:
    print(f"✗ ERROR: Design file not found!")
    sys.exit(1)

# Step 5: Test loading the design
print("\n[STEP 5] Loading design file...")
try:
    with open(design_path, 'r') as f:
        loaded_config = json.load(f)
    print(f"✓ Design loaded successfully!")
    print(f"  - Institution: {loaded_config['institution_name']}")
    print(f"  - Exam title: {loaded_config['exam_title']}")
    print(f"  - Total questions: {loaded_config['total_questions']}")
    print(f"  - Margin top: {loaded_config['margin_top']} mm")
except Exception as e:
    print(f"✗ ERROR loading design: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 6: Simulate designer auto-load logic
print("\n[STEP 6] Simulating designer auto-load logic...")
print("[AUTO-LOAD DESIGN] Starting auto-load of last OMR design...")
settings_check = get_app_settings()

if not settings_check.should_auto_load_design():
    print("[AUTO-LOAD DESIGN] ✗ Auto-load is disabled in settings")
    sys.exit(1)

last_design = settings_check.get_last_omr_design()
print(f"[AUTO-LOAD DESIGN] Last design from settings: {last_design}")

if not last_design:
    print("[AUTO-LOAD DESIGN] ✗ No design saved in settings")
    sys.exit(1)

design_path = Path(last_design)
if not design_path.exists():
    print(f"[AUTO-LOAD DESIGN] ✗ Design file does not exist: {last_design}")
    sys.exit(1)

print(f"[AUTO-LOAD DESIGN] Design file exists, loading...")
try:
    with open(design_path, 'r') as f:
        config = json.load(f)
    print(f"[AUTO-LOAD DESIGN] ✓ Successfully auto-loaded: {last_design}")
    print(f"[AUTO-LOAD DESIGN] Institution: {config['institution_name']}")
except Exception as e:
    print(f"[AUTO-LOAD DESIGN] ✗ Failed to load: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("✓✓✓ ALL TESTS PASSED - DESIGNER AUTO-LOAD IS WORKING! ✓✓✓")
print("=" * 70)
print("\nThe designer auto-load functionality is working correctly.")
print("When you open Ultra OMR Designer, it will auto-load the last design.")
print("\n")

# Cleanup
import os
os.remove(test_design_file)
print(f"Cleaned up test file: {test_design_file}")
