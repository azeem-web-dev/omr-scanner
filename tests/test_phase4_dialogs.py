"""
Test Phase 4: Dialog Integration
Verifies that Phase 4 dialogs can be imported and instantiated
"""

import sys
from candidate_database import CandidateDatabase, Candidate

# Test dialog imports
print("=" * 60)
print("Phase 4 Dialog Test")
print("=" * 60)

print("\n1. Testing imports...")
try:
    from dialogs import CandidateEditorDialog, ExcelImportWizard
    print("   - CandidateEditorDialog: OK")
    print("   - ExcelImportWizard: OK")
except Exception as e:
    print(f"   ERROR: {e}")
    sys.exit(1)

print("\n2. Testing CandidateEditorDialog instantiation (without showing)...")
try:
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)

    # Test adding new candidate
    dialog = CandidateEditorDialog(parent=None)
    print("   - New candidate dialog created: OK")

    # Test editing existing candidate
    test_candidate = Candidate("TEST001", "Test Name", "Test Father", "Science", "A")
    edit_dialog = CandidateEditorDialog(candidate=test_candidate, parent=None)
    print("   - Edit candidate dialog created: OK")

    print("\n3. Testing ExcelImportWizard instantiation (without showing)...")
    db = CandidateDatabase("test_candidates.json")
    wizard = ExcelImportWizard(db, parent=None)
    print("   - Excel import wizard created: OK")

    print("\n" + "=" * 60)
    print("Phase 4 Dialog Test: PASSED")
    print("=" * 60)
    print("\nAll dialog classes can be imported and instantiated successfully!")
    print("Note: Dialogs were not shown (GUI test would require display)")
    print("=" * 60)

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
finally:
    # Don't start event loop, just test instantiation
    pass
