"""
Test auto-load functionality
"""
import sys
from pathlib import Path
from app_settings import get_app_settings
from config import ExamSettings

print("=" * 60)
print("TESTING AUTO-LOAD FUNCTIONALITY")
print("=" * 60)

# Test 1: Check settings file
print("\n1. Checking settings file...")
settings = get_app_settings()
print(f"   Settings loaded: OK")
print(f"   Auto-load template enabled: {settings.should_auto_load_template()}")
print(f"   Auto-load design enabled: {settings.should_auto_load_design()}")

# Test 2: Check last template
print("\n2. Checking last exam template...")
last_template = settings.get_last_exam_template()
print(f"   Last template path: {last_template}")
if last_template:
    template_path = Path(last_template)
    print(f"   Path exists: {template_path.exists()}")
    if template_path.exists():
        print(f"   Absolute path: {template_path.absolute()}")

        # Test 3: Try loading the template
        print("\n3. Attempting to load template...")
        try:
            exam_settings = ExamSettings.load_template(str(template_path))
            print(f"   Template loaded successfully!")
            print(f"   Template name: {exam_settings.name}")
            print(f"   Total questions: {exam_settings.total_questions}")
            print(f"   OCR enabled: {exam_settings.enable_ocr_boxes}")
        except Exception as e:
            print(f"   ERROR loading template: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"   ERROR: Template file does not exist!")
else:
    print("   No template saved in settings")

# Test 4: Check last OMR design
print("\n4. Checking last OMR design...")
last_design = settings.get_last_omr_design()
print(f"   Last design path: {last_design}")
if last_design:
    design_path = Path(last_design)
    print(f"   Path exists: {design_path.exists()}")
    if design_path.exists():
        print(f"   Absolute path: {design_path.absolute()}")
else:
    print("   No design saved in settings")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
