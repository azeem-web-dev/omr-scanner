"""
Test Enhancements - Validate the improvements made to Phase 4
"""

import sys
import os

print("=" * 80)
print("TESTING PHASE 4 ENHANCEMENTS")
print("=" * 80)

tests_passed = 0
tests_failed = 0

def log_pass(msg):
    global tests_passed
    tests_passed += 1
    print(f"  [OK] {msg}")

def log_fail(msg):
    global tests_failed
    tests_failed += 1
    print(f"  [FAIL] {msg}")

# Test 1: Email Validation
print("\nTest 1: Email Validation")
try:
    from candidate_database import validate_email

    # Valid emails
    valid_emails = [
        "test@example.com",
        "user.name@domain.co.uk",
        "user+tag@example.com",
        "123@test.com",
    ]

    for email in valid_emails:
        is_valid, error = validate_email(email)
        if is_valid:
            log_pass(f"Valid email accepted: {email}")
        else:
            log_fail(f"Valid email rejected: {email} - {error}")

    # Invalid emails
    invalid_emails = [
        "notanemail",
        "@example.com",
        "user@",
        "user @example.com",
        "user@.com",
    ]

    for email in invalid_emails:
        is_valid, error = validate_email(email)
        if not is_valid:
            log_pass(f"Invalid email rejected: {email}")
        else:
            log_fail(f"Invalid email accepted: {email}")

    # Empty email should be OK (optional field)
    is_valid, error = validate_email("")
    if is_valid:
        log_pass("Empty email accepted (optional)")
    else:
        log_fail("Empty email should be accepted")

except Exception as e:
    log_fail(f"Email validation test error: {e}")

# Test 2: Phone Validation
print("\nTest 2: Phone Validation")
try:
    from candidate_database import validate_phone

    # Valid phones
    valid_phones = [
        "1234567890",
        "+1 234 567 8900",
        "(123) 456-7890",
        "+91-9876543210",
        "123 456 7890",
    ]

    for phone in valid_phones:
        is_valid, error = validate_phone(phone)
        if is_valid:
            log_pass(f"Valid phone accepted: {phone}")
        else:
            log_fail(f"Valid phone rejected: {phone} - {error}")

    # Invalid phones
    invalid_phones = [
        "123",  # Too short
        "abc123",  # Contains letters
        "123@456",  # Invalid character
    ]

    for phone in invalid_phones:
        is_valid, error = validate_phone(phone)
        if not is_valid:
            log_pass(f"Invalid phone rejected: {phone}")
        else:
            log_fail(f"Invalid phone accepted: {phone}")

    # Empty phone should be OK (optional field)
    is_valid, error = validate_phone("")
    if is_valid:
        log_pass("Empty phone accepted (optional)")
    else:
        log_fail("Empty phone should be accepted")

except Exception as e:
    log_fail(f"Phone validation test error: {e}")

# Test 3: Candidate validate() method
print("\nTest 3: Candidate validate() method")
try:
    from candidate_database import Candidate

    # Valid candidate
    c1 = Candidate("TEST001", "John Doe", email="john@example.com", contact="1234567890")
    is_valid, errors = c1.validate()
    if is_valid:
        log_pass("Valid candidate passes validation")
    else:
        log_fail(f"Valid candidate failed: {errors}")

    # Candidate with invalid email
    c2 = Candidate("TEST002", "Jane Doe", email="invalid-email", contact="1234567890")
    is_valid, errors = c2.validate()
    if not is_valid and any("email" in str(e).lower() for e in errors):
        log_pass("Invalid email caught by validate()")
    else:
        log_fail(f"Invalid email not caught: {errors}")

    # Candidate with invalid phone
    c3 = Candidate("TEST003", "Bob Smith", email="bob@example.com", contact="abc")
    is_valid, errors = c3.validate()
    if not is_valid and any("phone" in str(e).lower() or "format" in str(e).lower() for e in errors):
        log_pass("Invalid phone caught by validate()")
    else:
        log_fail(f"Invalid phone not caught: {errors}")

except Exception as e:
    log_fail(f"Candidate validation test error: {e}")

# Test 4: Directory Creation
print("\nTest 4: Directory Creation for Database Path")
try:
    from candidate_database import CandidateDatabase

    test_path = "test_subdir/test_db.json"

    # Remove if exists
    if os.path.exists("test_subdir"):
        import shutil
        shutil.rmtree("test_subdir")

    # Create database (should create directory)
    db = CandidateDatabase(test_path)

    if os.path.exists("test_subdir"):
        log_pass("Directory created for database path")
    else:
        log_fail("Directory not created")

    # Clean up
    if os.path.exists("test_subdir"):
        import shutil
        shutil.rmtree("test_subdir")

except Exception as e:
    log_fail(f"Directory creation test error: {e}")

# Test 5: Enhanced Error Messages
print("\nTest 5: Enhanced Error Messages in Excel Import")
try:
    from candidate_database import CandidateDatabase

    # This is a conceptual test - we'd need a real Excel file
    # Just verify the methods exist
    db = CandidateDatabase("test_enhanced.json")

    # Check that import_from_excel exists and has the right signature
    import inspect
    sig = inspect.signature(db.import_from_excel)
    params = list(sig.parameters.keys())

    if 'file_path' in params and 'field_mapping' in params:
        log_pass("import_from_excel has correct parameters")
    else:
        log_fail(f"import_from_excel missing parameters: {params}")

    # Clean up
    if os.path.exists("test_enhanced.json"):
        os.remove("test_enhanced.json")

except Exception as e:
    log_fail(f"Error message enhancement test error: {e}")

# Test 6: Backward Compatibility
print("\nTest 6: Backward Compatibility")
try:
    from candidate_database import Candidate, CandidateDatabase

    # Old-style candidate (without email/phone validation)
    c1 = Candidate("OLD001", "Old Style")
    log_pass("Old-style candidate still works")

    # Candidate with only required fields
    c2 = Candidate("MIN001", "Minimal Data")
    log_pass("Minimal candidate still works")

    # Database operations
    db = CandidateDatabase("test_compat.json")
    db.add_candidate(c1)
    db.add_candidate(c2)

    if len(db) == 2:
        log_pass("Old operations still work")
    else:
        log_fail(f"Expected 2 candidates, got {len(db)}")

    # Clean up
    if os.path.exists("test_compat.json"):
        os.remove("test_compat.json")

except Exception as e:
    log_fail(f"Backward compatibility test error: {e}")

# Test 7: Validation doesn't block invalid email/phone
print("\nTest 7: Validation Warnings Don't Block Operations")
try:
    from candidate_database import Candidate, CandidateDatabase

    # Create candidate with invalid email (should work with warning)
    c = Candidate("WARN001", "Warning Test", email="invalid-email")

    # Should still be created (validation is warning-only)
    if c.email == "invalid-email":
        log_pass("Invalid email creates candidate with warning")
    else:
        log_fail("Invalid email blocked candidate creation")

    # Should still be addable to database
    db = CandidateDatabase("test_warnings.json")
    result = db.add_candidate(c)

    if result:
        log_pass("Candidate with invalid email added to database")
    else:
        log_fail("Candidate with invalid email rejected by database")

    # Clean up
    if os.path.exists("test_warnings.json"):
        os.remove("test_warnings.json")

except Exception as e:
    log_fail(f"Validation warning test error: {e}")

# Final Report
print("\n" + "=" * 80)
print("ENHANCEMENT TEST RESULTS")
print("=" * 80)
print(f"Tests Passed: {tests_passed}")
print(f"Tests Failed: {tests_failed}")

if tests_failed == 0:
    print("\n[OK] ALL ENHANCEMENT TESTS PASSED!")
    print("=" * 80)
else:
    print(f"\n[WARNING] {tests_failed} test(s) failed")
    print("=" * 80)

sys.exit(0 if tests_failed == 0 else 1)
