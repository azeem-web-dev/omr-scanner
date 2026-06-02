"""
Automated Test Suite for Smart Scan OMR System V2.0
Tests all major components without GUI display
"""
import sys
import os
from pathlib import Path

# Test results tracking
tests_passed = 0
tests_failed = 0
errors = []

def test(name):
    """Decorator for test functions"""
    def decorator(func):
        def wrapper():
            global tests_passed, tests_failed, errors
            try:
                print(f"\n[TEST] {name}...", end=" ")
                func()
                print("PASSED")
                tests_passed += 1
            except Exception as e:
                print(f"FAILED: {e}")
                tests_failed += 1
                errors.append((name, str(e)))
        return wrapper
    return decorator


print("="*70)
print("Smart Scan OMR System V2.0 - Automated Test Suite")
print("="*70)

# ============ Test 1: Module Imports ============
@test("Module Imports")
def test_imports():
    import config
    import license_system
    import dialogs
    import models
    import omr_processor
    assert config.Config.APP_NAME == "Smart Scan OMR"

test_imports()

# ============ Test 2: Configuration System ============
@test("Configuration System")
def test_config():
    from config import Config, ExamSettings, Section

    # Test Config class
    assert Config.APP_NAME == "Smart Scan OMR"
    assert Config.VERSION == "2.0.0"
    assert Config.ORGANIZATION == "Rise Krishna Sai Polytechnic"

    # Test directory creation
    Config.ensure_directories()
    assert Config.CONFIG_DIR.exists()
    assert Config.CACHE_DIR.exists()
    assert Config.TEMPLATES_DIR.exists()
    assert Config.LOGS_DIR.exists()

test_config()

# ============ Test 3: Exam Settings ============
@test("Exam Settings Model")
def test_exam_settings():
    from config import ExamSettings, Section

    settings = ExamSettings()
    settings.name = "Test Exam"
    settings.total_questions = 100
    settings.marks_correct = 1.0
    settings.marks_wrong = -0.25
    settings.marks_skipped = 0.0

    # Add sections
    settings.sections = [
        Section("Section A", 1, 50, "#FF0000"),
        Section("Section B", 51, 100, "#00FF00")
    ]

    # Test serialization
    data = settings.to_dict()
    assert data['name'] == "Test Exam"
    assert data['total_questions'] == 100
    assert len(data['sections']) == 2

    # Test deserialization
    loaded = ExamSettings.from_dict(data)
    assert loaded.name == "Test Exam"
    assert loaded.total_questions == 100
    assert len(loaded.sections) == 2

test_exam_settings()

# ============ Test 4: Section Model ============
@test("Section Model")
def test_section():
    from config import Section

    section = Section("Physics", 1, 40, "#FF8C00")
    assert section.name == "Physics"
    assert section.question_count() == 40
    assert section.contains_question(1)
    assert section.contains_question(40)
    assert not section.contains_question(41)

    # Test serialization
    data = section.to_dict()
    loaded = Section.from_dict(data)
    assert loaded.name == section.name
    assert loaded.start_question == section.start_question

test_section()

# ============ Test 5: License Manager ============
@test("License Manager - Offline Verification")
def test_license():
    from license_system import LicenseManager

    # Test demo key verification
    is_valid, msg = LicenseManager.verify_offline("DEMO-2025-TEST-0001")
    assert is_valid, "Demo license should be valid"

    # Test invalid key
    is_valid, msg = LicenseManager.verify_offline("INVALID-KEY")
    assert not is_valid, "Invalid license should fail"

    # Test encryption/decryption
    test_key = "TEST-1234-5678-ABCD"
    encrypted = LicenseManager._encrypt_simple(test_key)
    decrypted = LicenseManager._decrypt_simple(encrypted)
    assert decrypted == test_key, "Encryption/decryption failed"

test_license()

# ============ Test 6: Domain Models ============
@test("Domain Models - StudentAnswer")
def test_student_answer():
    from models import StudentAnswer
    from config import ExamSettings

    settings = ExamSettings()
    settings.marks_correct = 1.0
    settings.marks_wrong = -0.25
    settings.marks_skipped = 0.0

    # Correct answer
    ans = StudentAnswer(
        question_number=1,
        student_answer="A",
        correct_answer="A",
        is_correct=True,
        marks_awarded=1.0,
        section="Physics"
    )
    assert ans.status == "Correct"

    # Incorrect answer
    ans2 = StudentAnswer(
        question_number=2,
        student_answer="B",
        correct_answer="A",
        is_correct=False,
        marks_awarded=-0.25,
        section="Physics"
    )
    assert ans2.status == "Incorrect"

    # Skipped answer
    ans3 = StudentAnswer(
        question_number=3,
        student_answer="NULL",
        correct_answer="A",
        is_correct=False,
        marks_awarded=0.0,
        section="Physics"
    )
    assert ans3.status == "Skipped"

test_student_answer()

# ============ Test 7: StudentResult Model ============
@test("Domain Models - StudentResult")
def test_student_result():
    from models import StudentResult, StudentAnswer
    from config import Section

    # Create test answers
    answers = [
        StudentAnswer(i+1, "A", "A", True, 1.0, "Physics")
        for i in range(10)
    ]
    answers.extend([
        StudentAnswer(i+11, "B", "A", False, -0.25, "Chemistry")
        for i in range(5)
    ])

    result = StudentResult(
        roll_number="TEST001",
        answers=answers,
        image_index=0
    )

    assert result.correct_count == 10
    assert result.incorrect_count == 5
    assert result.skipped_count == 0
    assert result.total_score == 10 * 1.0 + 5 * (-0.25)

    # Test section scoring
    physics_section = Section("Physics", 1, 10, "#FF0000")
    physics_score = result.section_score(physics_section)
    assert physics_score == 10.0

test_student_result()

# ============ Test 8: Results Manager ============
@test("Results Manager")
def test_results_manager():
    from models import ResultsManager, StudentResult, StudentAnswer
    from config import ExamSettings, Section

    settings = ExamSettings()
    settings.total_questions = 20
    settings.marks_correct = 1.0
    settings.marks_wrong = 0.0
    settings.marks_skipped = 0.0
    settings.sections = [
        Section("Section A", 1, 10, "#FF0000"),
        Section("Section B", 11, 20, "#00FF00")
    ]

    manager = ResultsManager(settings)

    # Add test results
    for i in range(3):
        answers = [
            StudentAnswer(j+1, "A", "A", True, 1.0, None)
            for j in range(20)
        ]
        result = StudentResult(f"ROLL{i:03d}", answers, i)
        manager.add_result(result)

    assert len(manager.results) == 3

    # Test statistics
    stats = manager.get_statistics()
    assert stats['total_students'] == 3
    assert stats['highest_score'] == 20.0

    # Test topper
    topper = manager.get_topper()
    assert topper is not None

test_results_manager()

# ============ Test 9: OMR Processor - Basic Functions ============
@test("OMR Processor - Utilities")
def test_omr_processor():
    from omr_processor import OMRProcessor
    import numpy as np

    # Create dummy image
    test_image = np.zeros((1000, 1000, 3), dtype=np.uint8)

    # Test would require actual OMR images, so we just verify the class exists
    assert hasattr(OMRProcessor, 'extract_rollno_digits')
    assert hasattr(OMRProcessor, 'detect_answers')

test_omr_processor()

# ============ Test 10: Template Save/Load ============
@test("Template Save and Load")
def test_template_save_load():
    from config import ExamSettings, Section
    import tempfile
    import os

    # Create test settings
    settings = ExamSettings()
    settings.name = "Template Test"
    settings.total_questions = 50
    settings.marks_correct = 2.0
    settings.marks_wrong = -0.5
    settings.marks_skipped = 0.0
    settings.sections = [
        Section("Math", 1, 25, "#0000FF"),
        Section("English", 26, 50, "#FF0000")
    ]

    # Save to temp file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_path = f.name

    try:
        settings.save_template(temp_path)
        assert os.path.exists(temp_path), "Template file not created"

        # Load from temp file
        loaded = ExamSettings.load_template(temp_path)
        assert loaded.name == settings.name
        assert loaded.total_questions == settings.total_questions
        assert loaded.marks_correct == settings.marks_correct
        assert len(loaded.sections) == len(settings.sections)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

test_template_save_load()

# ============ Test 11: Marking Calculation ============
@test("Marking Calculation")
def test_marking():
    from models import calculate_marks
    from config import ExamSettings

    settings = ExamSettings()
    settings.marks_correct = 4.0
    settings.marks_wrong = -1.0
    settings.marks_skipped = 0.0

    # Correct answer
    is_correct, marks = calculate_marks("A", "A", settings)
    assert is_correct == True
    assert marks == 4.0

    # Wrong answer
    is_correct, marks = calculate_marks("B", "A", settings)
    assert is_correct == False
    assert marks == -1.0

    # Skipped answer
    is_correct, marks = calculate_marks("NULL", "A", settings)
    assert is_correct == False
    assert marks == 0.0

test_marking()

# ============ Test 12: Configuration Validation ============
@test("Configuration Validation")
def test_config_validation():
    from config import Config

    # Test ROI coordinates
    assert len(Config.ROI_ROLLNO) == 4
    assert len(Config.ROI_ANSWERS) == 4

    # Test constants
    assert Config.PDF_DPI > 0
    assert Config.MAX_IMAGE_DIM > 0
    assert isinstance(Config.PROCESSING_SIZE, tuple)
    assert len(Config.PROCESSING_SIZE) == 2

    # Test color definitions
    assert isinstance(Config.THEME_COLORS, dict)
    assert 'background' in Config.THEME_COLORS

test_config_validation()

# ============ Test Summary ============
print("\n" + "="*70)
print("TEST SUMMARY")
print("="*70)
print(f"Total Tests Run: {tests_passed + tests_failed}")
print(f"Passed: {tests_passed}")
print(f"Failed: {tests_failed}")

if tests_failed > 0:
    print("\nFailed Tests:")
    for name, error in errors:
        print(f"  - {name}: {error}")
    sys.exit(1)
else:
    print("\nAll tests passed successfully!")
    print("\nSystem is ready for use. You can now run:")
    print("  py scanner_v2.py")
    sys.exit(0)
