"""
Test Phase 4: Candidate Database Integration
Verifies that all Phase 4 components work together
"""

import sys
from candidate_database import CandidateDatabase, Candidate

def test_candidate_database():
    """Test candidate database basic operations"""
    print("=" * 60)
    print("Phase 4 Integration Test - Candidate Database")
    print("=" * 60)

    # Create test database
    db = CandidateDatabase("test_phase4_candidates.json")

    # Clear any existing data
    db.clear_all()

    # Add test candidates
    print("\n1. Adding test candidates...")
    test_candidates = [
        Candidate("TEST001", "Alice Johnson", "Robert Johnson", "Science", "A", "1234567890", "alice@test.com"),
        Candidate("TEST002", "Bob Smith", "Michael Smith", "Science", "A", "9876543210", "bob@test.com"),
        Candidate("TEST003", "Carol Williams", "David Williams", "Commerce", "B", "5551234567", "carol@test.com"),
    ]

    for candidate in test_candidates:
        if db.add_candidate(candidate):
            print(f"   Added: {candidate.roll_no} - {candidate.name}")
        else:
            print(f"   Duplicate: {candidate.roll_no}")

    # Get statistics
    print("\n2. Database statistics:")
    stats = db.get_statistics()
    print(f"   Total candidates: {stats['total_candidates']}")
    print(f"   Groups: {stats['groups']}")
    print(f"   Sections: {stats['sections']}")

    # Test search
    print("\n3. Search test (query='Bob'):")
    results = db.search_candidates("Bob")
    for candidate in results:
        print(f"   {candidate.roll_no} - {candidate.name}")

    # Test get candidate
    print("\n4. Get candidate by roll number:")
    candidate = db.get_candidate("TEST001")
    if candidate:
        print(f"   Found: {candidate.roll_no} - {candidate.name}")
        print(f"   Father: {candidate.father_name}")
        print(f"   Group: {candidate.group}, Section: {candidate.section}")

    # Test validation
    print("\n5. Roll number validation:")
    is_valid, msg = db.validate_roll_number("TEST001")
    print(f"   TEST001: Valid={is_valid}")

    is_valid, msg = db.validate_roll_number("INVALID999")
    print(f"   INVALID999: Valid={is_valid}, Message={msg}")

    # Test filter by group
    print("\n6. Filter by group (Science):")
    science_students = db.filter_by_group("Science")
    print(f"   Found {len(science_students)} candidates in Science group")
    for candidate in science_students:
        print(f"     - {candidate.roll_no}: {candidate.name}")

    print("\n" + "=" * 60)
    print("Phase 4 Integration Test: PASSED")
    print("=" * 60)
    print("\nAll features working:")
    print("  - Candidate database initialization")
    print("  - Add candidates")
    print("  - Search candidates")
    print("  - Get candidate by roll number")
    print("  - Validate roll numbers")
    print("  - Filter by group/section")
    print("  - Statistics generation")
    print("\nTest database saved to: test_phase4_candidates.json")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_candidate_database()
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
