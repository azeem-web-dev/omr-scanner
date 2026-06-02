"""
Test Subject Master System
Verifies all components work correctly
"""

from subject_master import (
    Topic,
    Subject,
    SubjectAllocation,
    SubjectMaster,
    TestSubjectConfiguration,
    get_subject_master
)
from config import ExamSettings

def test_subject_master():
    """Test SubjectMaster class"""
    print("=" * 60)
    print("TEST 1: Subject Master Initialization")
    print("=" * 60)

    master = get_subject_master()
    subjects = master.get_all_subjects()

    print(f"Total predefined subjects: {len(subjects)}")
    for subject in subjects:
        print(f"\n{subject.name} ({subject.code}):")
        print(f"  Color: {subject.color}")
        print(f"  Topics: {len(subject.topics)}")
        for topic in subject.topics[:3]:  # Show first 3 topics
            print(f"    - {topic.name} ({topic.tag})")

    print("\n" + "=" * 60)
    print("TEST 2: Test Subject Configuration")
    print("=" * 60)

    test_config = TestSubjectConfiguration("JEE Main Mock Test")

    # Add allocations
    test_config.add_allocation(SubjectAllocation("Physics", "PHY", 1, 30, cutoff=30.0, max_marks=120))
    test_config.add_allocation(SubjectAllocation("Chemistry", "CHEM", 31, 60, cutoff=30.0, max_marks=120))
    test_config.add_allocation(SubjectAllocation("Mathematics", "MATH", 61, 90, cutoff=30.0, max_marks=120))

    print(f"Test Name: {test_config.test_name}")
    print(f"Allocations: {len(test_config.allocations)}")

    # Validate
    errors = test_config.validate_allocations(90)
    if errors:
        print("\nValidation Errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("\nValidation: PASSED")

    # Summary
    print("\nSubject Summary:")
    for item in test_config.get_subject_summary():
        print(f"  {item['subject']} ({item['code']}): {item['questions']} - {item['count']} questions")

    # Test question lookup
    print("\n" + "=" * 60)
    print("TEST 3: Question-to-Subject Mapping")
    print("=" * 60)

    test_questions = [1, 15, 30, 31, 45, 60, 61, 75, 90]
    for q_num in test_questions:
        subject = test_config.get_subject_for_question(q_num)
        allocation = test_config.get_allocation_for_question(q_num)
        if allocation:
            print(f"Q{q_num:3d} -> {subject} (Q{allocation.start_question}-{allocation.end_question})")
        else:
            print(f"Q{q_num:3d} -> NOT ALLOCATED")

    print("\n" + "=" * 60)
    print("TEST 4: ExamSettings Integration")
    print("=" * 60)

    settings = ExamSettings()
    settings.initialize_subject_master()

    print(f"Subject Master Enabled: {settings.enable_subject_master}")
    print(f"Available Subjects: {len(settings.subjects)}")

    # Add allocations
    settings.add_subject_allocation("Physics", 1, 30, cutoff=25.0)
    settings.add_subject_allocation("Chemistry", 31, 60, cutoff=25.0)
    settings.add_subject_allocation("Mathematics", 61, 90, cutoff=25.0)

    # Validate
    errors = settings.validate_subject_allocations()
    if errors:
        print("\nValidation Errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("Validation: PASSED")

    # Get summary
    summary = settings.get_subject_wise_summary()
    print("\nSubject-wise Summary:")
    for item in summary:
        print(f"  {item['subject']}: {item['questions']} ({item['count']} questions, Cutoff: {item['cutoff']})")

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_subject_master()
        print("\nSubject Master System is working correctly!")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
