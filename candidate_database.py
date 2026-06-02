"""
Candidate Database Management System
Phase 4: Manages candidate records with CRUD operations and Excel import/export
"""
import os
import json
import logging
import re
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional, List, Tuple

logger = logging.getLogger(__name__)


# Validation patterns
EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
PHONE_PATTERN = re.compile(r'^[\d\s\-\+\(\)]{7,20}$')  # Flexible phone format


def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    """
    Validate email format

    Args:
        email: Email address to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email or not email.strip():
        return True, None  # Empty email is OK (optional field)

    email = email.strip()
    if EMAIL_PATTERN.match(email):
        return True, None
    else:
        return False, f"Invalid email format: {email}"


def validate_phone(phone: str) -> Tuple[bool, Optional[str]]:
    """
    Validate phone number format

    Args:
        phone: Phone number to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone or not phone.strip():
        return True, None  # Empty phone is OK (optional field)

    phone = phone.strip()
    if PHONE_PATTERN.match(phone):
        return True, None
    else:
        return False, f"Invalid phone format: {phone} (use digits, spaces, +, -, (, ))"


@dataclass
class Candidate:
    """
    Represents a candidate/student record

    Attributes:
        roll_no: Unique identifier (required)
        name: Full name (required)
        father_name: Father's/Guardian's name
        group: Academic group (e.g., Science, Commerce, Arts)
        section: Class section (e.g., A, B, C)
        contact: Phone number or mobile
        email: Email address
        other_fields: Additional custom fields (flexible)
    """
    roll_no: str
    name: str
    father_name: str = ""
    group: str = ""
    section: str = ""
    contact: str = ""
    email: str = ""
    other_fields: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validate and normalize data"""
        self.roll_no = str(self.roll_no).strip().upper()
        self.name = self.name.strip()
        self.email = self.email.strip() if self.email else ""
        self.contact = self.contact.strip() if self.contact else ""

        # Required field validation
        if not self.roll_no:
            raise ValueError("Roll number cannot be empty")
        if not self.name:
            raise ValueError("Name cannot be empty")

        # Optional field validation (with warnings)
        if self.email:
            is_valid, error_msg = validate_email(self.email)
            if not is_valid:
                logger.warning(error_msg)
                # Don't raise error, just log warning for backward compatibility

        if self.contact:
            is_valid, error_msg = validate_phone(self.contact)
            if not is_valid:
                logger.warning(error_msg)
                # Don't raise error, just log warning for backward compatibility

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Candidate':
        """Create Candidate from dictionary"""
        # Make a copy to avoid modifying original
        data_copy = data.copy()
        other_fields = data_copy.pop('other_fields', {})
        return cls(**data_copy, other_fields=other_fields)

    def validate(self) -> Tuple[bool, List[str]]:
        """
        Validate all candidate fields

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Check required fields
        if not self.roll_no:
            errors.append("Roll number is required")
        if not self.name:
            errors.append("Name is required")

        # Validate email if provided
        if self.email:
            is_valid, error_msg = validate_email(self.email)
            if not is_valid:
                errors.append(error_msg)

        # Validate phone if provided
        if self.contact:
            is_valid, error_msg = validate_phone(self.contact)
            if not is_valid:
                errors.append(error_msg)

        return (len(errors) == 0, errors)

    def matches_search(self, query: str, fields: Optional[List[str]] = None) -> bool:
        """
        Check if candidate matches search query

        Args:
            query: Search term (case-insensitive)
            fields: List of fields to search in (default: all)

        Returns:
            True if any field contains the query
        """
        query_lower = query.lower()

        if fields is None:
            fields = ['roll_no', 'name', 'father_name', 'group', 'section', 'contact', 'email']

        for field_name in fields:
            value = getattr(self, field_name, "")
            if query_lower in str(value).lower():
                return True

        # Search in other_fields
        for key, value in self.other_fields.items():
            if query_lower in str(value).lower():
                return True

        return False

    def __str__(self) -> str:
        """String representation"""
        parts = [f"{self.roll_no} - {self.name}"]
        if self.group or self.section:
            parts.append(f"({self.group}/{self.section})")
        return " ".join(parts)

    def __repr__(self) -> str:
        return f"Candidate(roll_no='{self.roll_no}', name='{self.name}')"


class CandidateDatabase:
    """
    Manages candidate records with CRUD operations and persistence

    Features:
        - JSON-based persistence
        - CRUD operations (Create, Read, Update, Delete)
        - Search and filtering (by name, roll number, group, section)
        - Excel import/export with field mapping
        - Validation and statistics
        - Bulk operations
    """

    def __init__(self, db_file_path: str = "candidates.json"):
        """
        Initialize candidate database

        Args:
            db_file_path: Path to JSON file for persistence
        """
        self.db_file_path = db_file_path
        self.candidates: Dict[str, Candidate] = {}  # roll_no -> Candidate

        # Ensure directory exists
        db_dir = os.path.dirname(self.db_file_path)
        if db_dir and not os.path.exists(db_dir):
            try:
                os.makedirs(db_dir, exist_ok=True)
                logger.info(f"Created directory: {db_dir}")
            except Exception as e:
                logger.warning(f"Could not create directory {db_dir}: {e}")

        self._load()

    def _load(self):
        """Load candidates from JSON file"""
        if os.path.exists(self.db_file_path):
            try:
                with open(self.db_file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for roll_no, candidate_data in data.items():
                        self.candidates[roll_no] = Candidate.from_dict(candidate_data)
                logger.info(f"Loaded {len(self.candidates)} candidates from {self.db_file_path}")
            except Exception as e:
                logger.error(f"Failed to load candidate database: {e}")
                self.candidates = {}
        else:
            logger.info(f"No existing database found at {self.db_file_path}, starting with empty database")

    def _save(self):
        """Save candidates to JSON file"""
        try:
            data = {roll_no: candidate.to_dict() for roll_no, candidate in self.candidates.items()}
            with open(self.db_file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(self.candidates)} candidates to {self.db_file_path}")
        except Exception as e:
            logger.error(f"Failed to save candidate database: {e}")
            raise

    # ==================== CRUD Operations ====================

    def add_candidate(self, candidate: Candidate) -> bool:
        """
        Add new candidate

        Args:
            candidate: Candidate object to add

        Returns:
            True if added successfully, False if duplicate roll number
        """
        if candidate.roll_no in self.candidates:
            logger.warning(f"Cannot add candidate: Roll number {candidate.roll_no} already exists")
            return False

        self.candidates[candidate.roll_no] = candidate
        self._save()
        logger.info(f"Added candidate: {candidate}")
        return True

    def update_candidate(self, roll_no: str, candidate: Candidate) -> bool:
        """
        Update existing candidate

        Args:
            roll_no: Original roll number (in case it changed)
            candidate: Updated candidate object

        Returns:
            True if updated successfully, False if original roll number not found
        """
        roll_no_normalized = str(roll_no).strip().upper()

        if roll_no_normalized not in self.candidates:
            logger.warning(f"Cannot update: Roll number {roll_no} not found")
            return False

        # If roll number changed, remove old entry
        if roll_no_normalized != candidate.roll_no:
            del self.candidates[roll_no_normalized]

        self.candidates[candidate.roll_no] = candidate
        self._save()
        logger.info(f"Updated candidate: {candidate}")
        return True

    def delete_candidate(self, roll_no: str) -> bool:
        """
        Delete candidate by roll number

        Args:
            roll_no: Roll number to delete

        Returns:
            True if deleted, False if not found
        """
        roll_no_normalized = str(roll_no).strip().upper()

        if roll_no_normalized not in self.candidates:
            logger.warning(f"Cannot delete: Roll number {roll_no} not found")
            return False

        candidate = self.candidates[roll_no_normalized]
        del self.candidates[roll_no_normalized]
        self._save()
        logger.info(f"Deleted candidate: {candidate}")
        return True

    def get_candidate(self, roll_no: str) -> Optional[Candidate]:
        """
        Get candidate by roll number

        Args:
            roll_no: Roll number to lookup

        Returns:
            Candidate object if found, None otherwise
        """
        roll_no_normalized = str(roll_no).strip().upper()
        return self.candidates.get(roll_no_normalized)

    def get_all_candidates(self) -> List[Candidate]:
        """
        Get all candidates sorted by roll number

        Returns:
            List of all candidates
        """
        return sorted(self.candidates.values(), key=lambda c: c.roll_no)

    # ==================== Search and Filter ====================

    def search_candidates(self, query: str, fields: Optional[List[str]] = None) -> List[Candidate]:
        """
        Search candidates by query string

        Args:
            query: Search term (case-insensitive, partial match)
            fields: List of fields to search in (default: all)

        Returns:
            List of matching candidates sorted by roll number
        """
        if not query:
            return self.get_all_candidates()

        results = [c for c in self.candidates.values() if c.matches_search(query, fields)]
        return sorted(results, key=lambda c: c.roll_no)

    def filter_by_group(self, group: str) -> List[Candidate]:
        """
        Filter candidates by group

        Args:
            group: Group name to filter by

        Returns:
            List of candidates in the specified group
        """
        results = [c for c in self.candidates.values() if c.group == group]
        return sorted(results, key=lambda c: c.roll_no)

    def filter_by_section(self, section: str) -> List[Candidate]:
        """
        Filter candidates by section

        Args:
            section: Section name to filter by

        Returns:
            List of candidates in the specified section
        """
        results = [c for c in self.candidates.values() if c.section == section]
        return sorted(results, key=lambda c: c.roll_no)

    def filter_by_group_and_section(self, group: Optional[str] = None, section: Optional[str] = None) -> List[Candidate]:
        """
        Filter by group and/or section

        Args:
            group: Group name to filter by (optional)
            section: Section name to filter by (optional)

        Returns:
            List of matching candidates
        """
        results = list(self.candidates.values())

        if group:
            results = [c for c in results if c.group == group]

        if section:
            results = [c for c in results if c.section == section]

        return sorted(results, key=lambda c: c.roll_no)

    # ==================== Validation ====================

    def validate_roll_number(self, roll_no: str) -> Tuple[bool, Optional[str]]:
        """
        Validate if roll number exists in database

        Args:
            roll_no: Roll number to validate

        Returns:
            Tuple of (is_valid, error_message)
            - is_valid: True if roll number exists, False otherwise
            - error_message: Descriptive error message if invalid, None if valid
        """
        roll_no_normalized = str(roll_no).strip().upper()

        if roll_no_normalized in self.candidates:
            return True, None

        return False, f"Roll number '{roll_no}' not found in candidate database"

    def check_duplicate(self, roll_no: str) -> bool:
        """
        Check if roll number already exists

        Args:
            roll_no: Roll number to check

        Returns:
            True if duplicate exists, False otherwise
        """
        roll_no_normalized = str(roll_no).strip().upper()
        return roll_no_normalized in self.candidates

    # ==================== Statistics ====================

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get database statistics

        Returns:
            Dictionary with statistics:
            - total_candidates: Total number of candidates
            - groups: Dict of group -> count
            - sections: Dict of section -> count
            - unique_groups: Number of unique groups
            - unique_sections: Number of unique sections
        """
        groups = {}
        sections = {}

        for candidate in self.candidates.values():
            if candidate.group:
                groups[candidate.group] = groups.get(candidate.group, 0) + 1
            if candidate.section:
                sections[candidate.section] = sections.get(candidate.section, 0) + 1

        return {
            'total_candidates': len(self.candidates),
            'groups': groups,
            'sections': sections,
            'unique_groups': len(groups),
            'unique_sections': len(sections)
        }

    def get_unique_groups(self) -> List[str]:
        """
        Get list of unique groups

        Returns:
            Sorted list of group names
        """
        groups = set(c.group for c in self.candidates.values() if c.group)
        return sorted(groups)

    def get_unique_sections(self) -> List[str]:
        """
        Get list of unique sections

        Returns:
            Sorted list of section names
        """
        sections = set(c.section for c in self.candidates.values() if c.section)
        return sorted(sections)

    # ==================== Bulk Operations ====================

    def add_candidates_bulk(self, candidates: List[Candidate], skip_duplicates: bool = True) -> Tuple[int, int]:
        """
        Add multiple candidates at once

        Args:
            candidates: List of Candidate objects to add
            skip_duplicates: If True, skip duplicate roll numbers; if False, update them

        Returns:
            Tuple of (added_count, skipped_count)
        """
        added = 0
        skipped = 0

        for candidate in candidates:
            if candidate.roll_no in self.candidates:
                if skip_duplicates:
                    skipped += 1
                    logger.debug(f"Skipped duplicate: {candidate.roll_no}")
                    continue
                else:
                    # Update existing
                    self.candidates[candidate.roll_no] = candidate
                    added += 1
                    logger.debug(f"Updated existing: {candidate.roll_no}")
            else:
                self.candidates[candidate.roll_no] = candidate
                added += 1
                logger.debug(f"Added new: {candidate.roll_no}")

        self._save()
        logger.info(f"Bulk add complete: {added} added, {skipped} skipped")
        return added, skipped

    def delete_candidates_bulk(self, roll_numbers: List[str]) -> int:
        """
        Delete multiple candidates

        Args:
            roll_numbers: List of roll numbers to delete

        Returns:
            Number of candidates deleted
        """
        deleted = 0
        for roll_no in roll_numbers:
            roll_no_normalized = str(roll_no).strip().upper()
            if roll_no_normalized in self.candidates:
                del self.candidates[roll_no_normalized]
                deleted += 1

        if deleted > 0:
            self._save()
            logger.info(f"Bulk delete complete: {deleted} candidates deleted")

        return deleted

    def clear_all(self) -> int:
        """
        Delete all candidates

        Returns:
            Number of candidates deleted
        """
        count = len(self.candidates)
        self.candidates.clear()
        self._save()
        logger.info(f"Cleared all candidates: {count} deleted")
        return count

    # ==================== Excel Import/Export ====================

    def import_from_excel(
        self,
        file_path: str,
        field_mapping: Dict[str, str],
        skip_duplicates: bool = True,
        start_row: int = 2
    ) -> Dict[str, Any]:
        """
        Import candidates from Excel file

        Args:
            file_path: Path to Excel file (.xlsx or .xls)
            field_mapping: Dict mapping Excel column letters to Candidate fields
                          Example: {'A': 'roll_no', 'B': 'name', 'C': 'father_name'}
            skip_duplicates: Whether to skip duplicate roll numbers
            start_row: Row number to start reading from (1-indexed, typically 2 if header in row 1)

        Returns:
            Dict with import results:
            {
                'added': int,           # Number of candidates added
                'skipped': int,         # Number of duplicates skipped
                'errors': List[str],    # List of error messages
                'total_rows': int       # Total rows processed
            }
        """
        try:
            import openpyxl

            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet = workbook.active

            candidates_to_add = []
            errors = []
            total_rows = 0

            for row_idx, row in enumerate(sheet.iter_rows(min_row=start_row), start=start_row):
                total_rows += 1

                try:
                    # Extract fields based on mapping
                    candidate_data = {}
                    for col_letter, field_name in field_mapping.items():
                        col_idx = openpyxl.utils.column_index_from_string(col_letter) - 1
                        if col_idx < len(row):
                            cell_value = row[col_idx].value
                            if cell_value is not None:
                                candidate_data[field_name] = str(cell_value).strip()

                    # Ensure required fields
                    if 'roll_no' not in candidate_data or not candidate_data['roll_no']:
                        errors.append(f"Row {row_idx}: Missing roll number")
                        continue

                    if 'name' not in candidate_data or not candidate_data['name']:
                        errors.append(f"Row {row_idx}: Missing name")
                        continue

                    # Create candidate
                    candidate = Candidate(**candidate_data)

                    # Validate candidate (check email/phone format)
                    is_valid, validation_errors = candidate.validate()
                    if not is_valid:
                        # Still add candidate but log validation warnings
                        for val_error in validation_errors:
                            errors.append(f"Row {row_idx} WARNING: {val_error}")

                    candidates_to_add.append(candidate)

                except ValueError as e:
                    # Field validation errors (required fields, etc.)
                    errors.append(f"Row {row_idx} ERROR: {str(e)}")
                except Exception as e:
                    # Other errors
                    errors.append(f"Row {row_idx} ERROR: Unexpected error - {str(e)}")

            workbook.close()

            # Bulk add
            added, skipped = self.add_candidates_bulk(candidates_to_add, skip_duplicates)

            logger.info(f"Excel import complete: {added} added, {skipped} skipped, {len(errors)} errors")

            return {
                'added': added,
                'skipped': skipped,
                'errors': errors,
                'total_rows': total_rows
            }

        except ImportError:
            error_msg = "openpyxl library not installed. Install with: pip install openpyxl"
            logger.error(error_msg)
            return {
                'added': 0,
                'skipped': 0,
                'errors': [error_msg],
                'total_rows': 0
            }
        except Exception as e:
            error_msg = f"Import failed: {str(e)}"
            logger.error(error_msg)
            return {
                'added': 0,
                'skipped': 0,
                'errors': [error_msg],
                'total_rows': 0
            }

    def export_to_excel(self, file_path: str, include_other_fields: bool = False):
        """
        Export candidates to Excel file

        Args:
            file_path: Path to save Excel file
            include_other_fields: Whether to include custom fields (not implemented yet)

        Raises:
            Exception if export fails
        """
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill

            workbook = openpyxl.Workbook()
            sheet = workbook.active
            sheet.title = "Candidates"

            # Headers
            headers = ['Roll No', 'Name', 'Father Name', 'Group', 'Section', 'Contact', 'Email']
            for col_idx, header in enumerate(headers, start=1):
                cell = sheet.cell(row=1, column=col_idx, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")

            # Data
            for row_idx, candidate in enumerate(self.get_all_candidates(), start=2):
                sheet.cell(row=row_idx, column=1, value=candidate.roll_no)
                sheet.cell(row=row_idx, column=2, value=candidate.name)
                sheet.cell(row=row_idx, column=3, value=candidate.father_name)
                sheet.cell(row=row_idx, column=4, value=candidate.group)
                sheet.cell(row=row_idx, column=5, value=candidate.section)
                sheet.cell(row=row_idx, column=6, value=candidate.contact)
                sheet.cell(row=row_idx, column=7, value=candidate.email)

            # Auto-size columns
            for col in sheet.columns:
                max_length = 0
                # Check if column has any cells before accessing
                if col and len(col) > 0:
                    column = col[0].column_letter
                    for cell in col:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                    sheet.column_dimensions[column].width = min(max_length + 2, 50)

            workbook.save(file_path)
            logger.info(f"Exported {len(self.candidates)} candidates to {file_path}")

        except ImportError:
            error_msg = "openpyxl library not installed. Install with: pip install openpyxl"
            logger.error(error_msg)
            raise ImportError(error_msg)
        except Exception as e:
            logger.error(f"Excel export failed: {e}")
            raise

    # ==================== Helper Methods ====================

    def __len__(self) -> int:
        """Return number of candidates"""
        return len(self.candidates)

    def __contains__(self, roll_no: str) -> bool:
        """Check if roll number exists"""
        roll_no_normalized = str(roll_no).strip().upper()
        return roll_no_normalized in self.candidates

    def __repr__(self) -> str:
        return f"CandidateDatabase(file='{self.db_file_path}', count={len(self.candidates)})"


# ==================== Standalone Helper Functions ====================

def create_sample_candidates() -> List[Candidate]:
    """
    Create sample candidates for testing

    Returns:
        List of 10 sample candidates
    """
    samples = [
        Candidate("12345", "John Doe", "Robert Doe", "Science", "A", "1234567890", "john@example.com"),
        Candidate("12346", "Jane Smith", "Michael Smith", "Science", "A", "9876543210", "jane@example.com"),
        Candidate("12347", "Bob Johnson", "William Johnson", "Science", "B", "5551234567", "bob@example.com"),
        Candidate("12348", "Alice Williams", "Thomas Williams", "Commerce", "A", "5559876543", "alice@example.com"),
        Candidate("12349", "Charlie Brown", "David Brown", "Commerce", "B", "5555555555", "charlie@example.com"),
        Candidate("12350", "Diana Davis", "Richard Davis", "Arts", "A", "5551111111", "diana@example.com"),
        Candidate("12351", "Eve Miller", "Joseph Miller", "Arts", "A", "5552222222", "eve@example.com"),
        Candidate("12352", "Frank Wilson", "Christopher Wilson", "Science", "C", "5553333333", "frank@example.com"),
        Candidate("12353", "Grace Moore", "Daniel Moore", "Commerce", "C", "5554444444", "grace@example.com"),
        Candidate("12354", "Henry Taylor", "Matthew Taylor", "Science", "B", "5556666666", "henry@example.com"),
    ]
    return samples


def validate_excel_file(file_path: str) -> Tuple[bool, str]:
    """
    Validate if file is a valid Excel file

    Args:
        file_path: Path to file

    Returns:
        Tuple of (is_valid, message)
    """
    if not os.path.exists(file_path):
        return False, "File does not exist"

    if not file_path.lower().endswith(('.xlsx', '.xls')):
        return False, "File must be an Excel file (.xlsx or .xls)"

    try:
        import openpyxl
        workbook = openpyxl.load_workbook(file_path, read_only=True)
        workbook.close()
        return True, "Valid Excel file"
    except ImportError:
        return False, "openpyxl library not installed"
    except Exception as e:
        return False, f"Invalid Excel file: {str(e)}"


# ==================== Main (for testing) ====================

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    print("=" * 60)
    print("Candidate Database Management System - Test")
    print("=" * 60)

    # Create test database
    db = CandidateDatabase("test_candidates.json")

    # Add sample candidates
    print("\n1. Adding sample candidates...")
    samples = create_sample_candidates()
    added, skipped = db.add_candidates_bulk(samples)
    print(f"   Added: {added}, Skipped: {skipped}")

    # Show statistics
    print("\n2. Database statistics:")
    stats = db.get_statistics()
    print(f"   Total candidates: {stats['total_candidates']}")
    print(f"   Groups: {stats['groups']}")
    print(f"   Sections: {stats['sections']}")

    # Search test
    print("\n3. Search test (query='John'):")
    results = db.search_candidates("John")
    for candidate in results:
        print(f"   {candidate}")

    # Filter test
    print("\n4. Filter by group (Science):")
    results = db.filter_by_group("Science")
    print(f"   Found {len(results)} candidates in Science group")

    # Validation test
    print("\n5. Roll number validation:")
    is_valid, msg = db.validate_roll_number("12345")
    print(f"   12345: Valid={is_valid}")
    is_valid, msg = db.validate_roll_number("99999")
    print(f"   99999: Valid={is_valid}, Message={msg}")

    print("\n" + "=" * 60)
    print("Test complete! Check test_candidates.json for saved data.")
    print("=" * 60)
