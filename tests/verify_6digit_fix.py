"""
Verification Script for 6-Digit Roll Number Fix
================================================

This script verifies that the designer correctly exports 6-digit roll number
configurations to scanner templates.

Usage: py verify_6digit_fix.py
"""

import json
import sys
from pathlib import Path

def verify_scanner_template(scanner_file):
    """Verify scanner template has correct roll grid configuration"""

    print(f"\n{'='*60}")
    print(f"Verifying Scanner Template: {scanner_file}")
    print(f"{'='*60}\n")

    if not Path(scanner_file).exists():
        print(f"❌ ERROR: File not found: {scanner_file}")
        return False

    try:
        with open(scanner_file, 'r') as f:
            config = json.load(f)

        # Check critical fields
        roll_rows = config.get('roll_grid_rows')
        roll_cols = config.get('roll_grid_cols')
        total_questions = config.get('total_questions')

        print(f"📋 Template Configuration:")
        print(f"   - Name: {config.get('name', 'N/A')}")
        print(f"   - Total Questions: {total_questions}")
        print(f"   - Roll Grid Rows: {roll_rows}")
        print(f"   - Roll Grid Columns: {roll_cols}")
        print(f"   - Roll Grid Position: ({config.get('roll_grid_x', 'N/A')}, {config.get('roll_grid_y', 'N/A')})")
        print(f"   - Roll Grid Size: {config.get('roll_grid_width', 'N/A')}mm × {config.get('roll_grid_height', 'N/A')}mm")

        # Verify 6-digit configuration
        if roll_rows == 6 and roll_cols == 10:
            print(f"\n✅ SUCCESS: Template correctly configured for 6-digit roll numbers!")
            print(f"   Scanner will detect 6 digits (0-5 positions, each with 10 bubbles 0-9)")
            return True
        elif roll_rows == 4 and roll_cols == 10:
            print(f"\n⚠️  WARNING: Template configured for 4-digit roll numbers")
            print(f"   If you need 6 digits, re-save the design in Ultra OMR Designer")
            return False
        else:
            print(f"\n⚠️  UNKNOWN: Roll grid is {roll_rows} × {roll_cols}")
            print(f"   Verify this matches your intended design")
            return roll_rows is not None and roll_cols is not None

    except json.JSONDecodeError as e:
        print(f"❌ ERROR: Invalid JSON in {scanner_file}: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def main():
    """Main verification routine"""

    print("\n" + "="*60)
    print("6-DIGIT ROLL NUMBER CONFIGURATION VERIFIER")
    print("="*60)

    # Check for scanner templates in common locations
    templates_dir = Path("exam_templates")
    scanner_templates = list(templates_dir.glob("*_scanner.json")) if templates_dir.exists() else []

    if scanner_templates:
        print(f"\nFound {len(scanner_templates)} scanner template(s):")
        for template in scanner_templates:
            print(f"  - {template.name}")

        print("\nVerifying each template...\n")
        results = []
        for template in scanner_templates:
            result = verify_scanner_template(str(template))
            results.append((template.name, result))

        # Summary
        print("\n" + "="*60)
        print("VERIFICATION SUMMARY")
        print("="*60)
        for name, passed in results:
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"{status}: {name}")

        all_passed = all(result for _, result in results)

        if all_passed:
            print("\n🎉 All templates verified successfully!")
        else:
            print("\n⚠️  Some templates need attention. See details above.")

    else:
        print("\n⚠️  No scanner templates found in exam_templates/ directory")
        print("\nTo create a scanner template:")
        print("1. Open Ultra OMR Designer")
        print("2. Load or create your design with 6-digit roll number")
        print("3. Verify 'Roll Number Rows' is set to 6")
        print("4. Click '💾 Save Design'")
        print("5. This creates both design.json and design_scanner.json")
        print("6. Run this script again to verify")

    print("\n" + "="*60)
    print("MANUAL VERIFICATION STEPS")
    print("="*60)
    print("\n1. Open your design in Ultra OMR Designer")
    print("2. Check Roll Number section shows: Rows = 6, Columns = 10")
    print("3. Save the design (creates _scanner.json file)")
    print("4. In Scanner, load the _scanner.json file")
    print("5. Scan a test sheet - should detect all 6 digits")
    print("\nExpected output in scanner: 6-digit roll number (e.g., 123456)")
    print("Incorrect output: 4-digit roll number (e.g., 1234)")

    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    main()
