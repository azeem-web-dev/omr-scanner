"""
Static Code Analysis for Phase 4
Checks for potential bugs without running the code
"""

import ast
import sys

print("=" * 80)
print("STATIC CODE ANALYSIS - PHASE 4")
print("=" * 80)

issues_found = []
warnings_found = []

def check_file(filename):
    """Check a Python file for potential issues"""
    print(f"\nAnalyzing: {filename}")
    print("-" * 80)

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            code = f.read()

        # Parse the AST
        tree = ast.parse(code, filename=filename)

        # Check for common issues
        issues = []

        # 1. Check for bare except clauses
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    issues.append(f"Line {node.lineno}: Bare except clause (catches all exceptions)")

        # 2. Check for potential None comparisons
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare):
                if any(isinstance(op, (ast.Eq, ast.NotEq)) for op in node.ops):
                    for comparator in node.comparators:
                        if isinstance(comparator, ast.Constant) and comparator.value is None:
                            # This is actually OK (comparing to None)
                            pass

        # 3. Check for missing return statements in non-void functions
        # This is complex and might have false positives, so we skip it

        # 4. Check for TODO/FIXME comments
        for i, line in enumerate(code.split('\n'), 1):
            if 'TODO' in line or 'FIXME' in line:
                warnings_found.append(f"{filename}:{i}: {line.strip()}")

        if issues:
            for issue in issues:
                issues_found.append(f"{filename}: {issue}")
                print(f"  [ISSUE] {issue}")
        else:
            print(f"  [OK] No issues found")

        return True

    except SyntaxError as e:
        issues_found.append(f"{filename}: Syntax error at line {e.lineno}: {e.msg}")
        print(f"  [ERROR] Syntax error: {e}")
        return False
    except Exception as e:
        issues_found.append(f"{filename}: Analysis error: {e}")
        print(f"  [ERROR] Analysis error: {e}")
        return False

# Files to analyze
files_to_check = [
    'candidate_database.py',
    'scanner_v2.py',
    'models.py',
]

print("\n" + "=" * 80)
print("CHECKING FILES")
print("=" * 80)

all_ok = True
for filename in files_to_check:
    if not check_file(filename):
        all_ok = False

# Additional manual checks
print("\n" + "=" * 80)
print("MANUAL CHECKS")
print("=" * 80)

print("\n1. Checking scanner_v2.py for Phase 4 integration...")

# Check if imports are present
try:
    with open('scanner_v2.py', 'r', encoding='utf-8') as f:
        content = f.read()

    checks = {
        'from candidate_database import': 'CandidateDatabase import',
        'from dialogs import CandidateEditorDialog': 'CandidateEditorDialog import',
        'from dialogs import.*ExcelImportWizard': 'ExcelImportWizard import',
        'self.candidate_db = CandidateDatabase': 'candidate_db initialization',
        'def _manage_candidates': '_manage_candidates method',
        'def _add_candidate': '_add_candidate method',
        'def _import_candidates_from_excel': '_import_candidates_from_excel method',
        'def _export_candidates_to_excel': '_export_candidates_to_excel method',
        'result.candidate_name': 'Result enrichment',
    }

    for pattern, description in checks.items():
        if pattern in content:
            print(f"  [OK] Found: {description}")
        else:
            issues_found.append(f"scanner_v2.py: Missing {description}")
            print(f"  [ISSUE] Missing: {description}")

except Exception as e:
    print(f"  [ERROR] Could not check scanner_v2.py: {e}")

print("\n2. Checking models.py for Phase 4 fields...")

try:
    with open('models.py', 'r', encoding='utf-8') as f:
        content = f.read()

    phase4_fields = [
        'candidate_name',
        'father_name',
        'group',
        'section_code',
    ]

    for field in phase4_fields:
        if field in content:
            print(f"  [OK] Found field: {field}")
        else:
            issues_found.append(f"models.py: Missing Phase 4 field: {field}")
            print(f"  [ISSUE] Missing field: {field}")

except Exception as e:
    print(f"  [ERROR] Could not check models.py: {e}")

# Check for common runtime issues
print("\n3. Checking for potential runtime issues...")

# Check if QInputDialog is imported (needed for search dialog)
try:
    with open('scanner_v2.py', 'r', encoding='utf-8') as f:
        content = f.read()

    if 'QInputDialog' in content:
        # Check if it's in imports
        if 'from PyQt6.QtWidgets import' in content and 'QInputDialog' in content.split('from PyQt6.QtWidgets import')[1].split('\n')[0]:
            print(f"  [OK] QInputDialog properly imported")
        else:
            # Check if it's used
            if '_search_candidates_dialog' in content and 'QInputDialog' in content:
                warnings_found.append("QInputDialog used but might not be imported")
                print(f"  [WARNING] QInputDialog used but check imports")
            else:
                print(f"  [OK] QInputDialog import OK")
    else:
        if '_search_candidates_dialog' in content:
            issues_found.append("_search_candidates_dialog uses QInputDialog but it's not imported")
            print(f"  [ISSUE] QInputDialog not imported but method uses it")

except Exception as e:
    print(f"  [ERROR] Could not check imports: {e}")

# Final Report
print("\n" + "=" * 80)
print("STATIC ANALYSIS RESULTS")
print("=" * 80)
print(f"Issues Found: {len(issues_found)}")
print(f"Warnings Found: {len(warnings_found)}")

if issues_found:
    print("\nISSUES:")
    for issue in issues_found:
        print(f"  - {issue}")

if warnings_found:
    print("\nWARNINGS:")
    for warning in warnings_found:
        print(f"  - {warning}")

if not issues_found and not warnings_found:
    print("\n[OK] NO ISSUES OR WARNINGS FOUND!")
elif not issues_found:
    print("\n[OK] No critical issues found (only warnings)")

print("=" * 80)

sys.exit(0 if not issues_found else 1)
