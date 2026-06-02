# Phase 4: Candidate Database Management - In-Depth Implementation Plan

**Document Version:** 1.0
**Date:** October 17, 2025
**Phase:** 4 of 10
**Priority:** HIGH
**Estimated Time:** 2-3 hours
**Status:** Planning Complete → Implementation Ready

---

## TABLE OF CONTENTS

1. [Executive Summary](#executive-summary)
2. [Current System Analysis](#current-system-analysis)
3. [Phase 4 Objectives](#phase-4-objectives)
4. [Architecture Design](#architecture-design)
5. [Data Structures](#data-structures)
6. [Core Module: candidate_database.py](#core-module-candidate_databasepy)
7. [Excel Import Wizard](#excel-import-wizard)
8. [UI Integration](#ui-integration)
9. [Search and Filtering](#search-and-filtering)
10. [Validation Integration](#validation-integration)
11. [Implementation Steps](#implementation-steps)
12. [Testing Strategy](#testing-strategy)
13. [File Changes Summary](#file-changes-summary)
14. [Success Metrics](#success-metrics)

---

## EXECUTIVE SUMMARY

Phase 4 introduces a comprehensive **Candidate Database Management System** to match Addmen OMR Software's candidate tracking capabilities. This system will:

- Store candidate records (roll number, name, father's name, group, section, contact, email)
- Import candidate data from Excel files with intelligent field mapping
- Validate scanned sheets against the database
- Provide search, filter, and bulk operations
- Integrate with the quality validation system (Phase 3)

**Key Advantages:**
- ✅ Prevents invalid candidates from being processed
- ✅ Auto-populates candidate information in results
- ✅ Enables group/section-wise analysis
- ✅ Supports bulk import from institutional databases
- ✅ Matches Addmen's candidate verification features

---

## CURRENT SYSTEM ANALYSIS

### What We Have (Before Phase 4)

**Roll Number Detection:**
- ✅ Custom roll number grids (Phase 1)
- ✅ Flexible character sets per row
- ✅ Detects roll numbers from bubbled grids

**Result Generation:**
- ✅ Creates StudentResult objects with roll numbers
- ✅ Exports to CSV/Excel/JSON/XML
- ✅ Answer-level analysis

**Quality Validation (Phase 3):**
- ✅ `validate_roll_number()` - Checks for blank roll numbers
- ✅ `validate_candidate_in_database()` - Placeholder for database check
- ⚠️ **NOT INTEGRATED** - No actual database to validate against

### What We're Missing

**Candidate Management:**
- ❌ No candidate database storage
- ❌ No candidate information beyond roll number
- ❌ No Excel import capability
- ❌ No search/filter functionality
- ❌ No validation against enrolled candidates

**Problems This Causes:**
1. **Invalid candidates can be processed** - No way to catch typos or fake roll numbers
2. **Missing candidate information** - Results only have roll numbers, not names
3. **Manual data entry** - No bulk import from institutional systems
4. **Limited analysis** - Can't filter by group, section, or other attributes
5. **No audit trail** - Can't track which candidates appeared for exam

---

## PHASE 4 OBJECTIVES

### Primary Goals

1. **Candidate Storage**
   - Create `Candidate` dataclass with all required fields
   - Implement `CandidateDatabase` class for CRUD operations
   - Support JSON persistence (future: SQLite option)

2. **Excel Import**
   - Intelligent field mapping wizard
   - Support multiple Excel formats
   - Validation during import (duplicates, required fields)
   - Preview before final import

3. **UI Integration**
   - Candidate database panel in scanner UI
   - Add/Edit/Delete candidate dialogs
   - Search and filter controls
   - Bulk operations (import, delete selected)

4. **Validation Integration**
   - Connect Phase 3's `validate_candidate_in_database()` to real database
   - Reject sheets with invalid roll numbers (optional mode)
   - Warn about missing candidates

5. **Result Enrichment**
   - Auto-populate candidate names in results
   - Add group/section information
   - Enable group-wise reports

### Secondary Goals (Optional/Future)

- ECAS online integration
- Photo upload for candidates
- Barcode generation for sheets
- Candidate history tracking

---

## ARCHITECTURE DESIGN

### Module Structure

```
candidate_database.py (NEW)
├── Candidate (dataclass)
│   ├── roll_no: str
│   ├── name: str
│   ├── father_name: str
│   ├── group: str
│   ├── section: str
│   ├── contact: str
│   ├── email: str
│   └── other_fields: Dict[str, Any]
│
└── CandidateDatabase (class)
    ├── __init__(db_file_path)
    ├── add_candidate(candidate)
    ├── update_candidate(roll_no, candidate)
    ├── delete_candidate(roll_no)
    ├── get_candidate(roll_no)
    ├── get_all_candidates()
    ├── search_candidates(query, fields)
    ├── filter_by_group(group)
    ├── filter_by_section(section)
    ├── import_from_excel(file_path, field_mapping)
    ├── export_to_excel(file_path)
    ├── validate_roll_number(roll_no)
    ├── get_statistics()
    └── _save() / _load()
```

### UI Structure

```
scanner_v2.py (MODIFY)
└── Add "Candidate Database" tab
    ├── Search bar (roll number, name, group, section)
    ├── Filter dropdowns (group, section)
    ├── Candidates table (QTableWidget)
    ├── Buttons: Add, Edit, Delete, Import from Excel, Export, Clear All
    └── Statistics panel (total candidates, groups, sections)

dialogs.py (MODIFY)
├── CandidateEditorDialog (NEW)
│   ├── Roll number field (read-only in edit mode)
│   ├── Name, Father's Name fields
│   ├── Group, Section dropdowns (with custom entry)
│   ├── Contact, Email fields
│   └── Other fields (dynamic key-value pairs)
│
└── ExcelImportWizard (NEW)
    ├── Page 1: File Selection
    ├── Page 2: Field Mapping
    │   ├── Excel columns preview (first 5 rows)
    │   ├── Field mapping dropdowns
    │   └── Auto-detect suggestions
    ├── Page 3: Validation & Preview
    │   ├── Show validation errors (duplicates, missing required fields)
    │   └── Preview import (first 10 records)
    └── Page 4: Import Progress & Results
```

### Data Flow

```
Excel File
    ↓
ExcelImportWizard (field mapping)
    ↓
Validation (duplicates, required fields)
    ↓
CandidateDatabase.import_from_excel()
    ↓
JSON persistence (candidates.json)
    ↓
Scanner UI refresh
    ↓
Available for validation during scanning
    ↓
Quality Validator checks roll numbers
    ↓
Results enriched with candidate info
```

---

## DATA STRUCTURES

### Candidate Dataclass

**File:** `candidate_database.py`

```python
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional
import json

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
        if not self.roll_no:
            raise ValueError("Roll number cannot be empty")
        if not self.name:
            raise ValueError("Name cannot be empty")

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Candidate':
        """Create Candidate from dictionary"""
        other_fields = data.pop('other_fields', {})
        return cls(**data, other_fields=other_fields)

    def matches_search(self, query: str, fields: list = None) -> bool:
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
        return f"{self.roll_no} - {self.name} ({self.group}/{self.section})"
```

### CandidateDatabase Class

**File:** `candidate_database.py`

```python
class CandidateDatabase:
    """
    Manages candidate records with CRUD operations and persistence
    """

    def __init__(self, db_file_path: str = "candidates.json"):
        """
        Initialize candidate database

        Args:
            db_file_path: Path to JSON file for persistence
        """
        self.db_file_path = db_file_path
        self.candidates: Dict[str, Candidate] = {}  # roll_no -> Candidate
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

    # CRUD Operations
    def add_candidate(self, candidate: Candidate) -> bool:
        """Add new candidate (returns False if duplicate)"""
        if candidate.roll_no in self.candidates:
            return False
        self.candidates[candidate.roll_no] = candidate
        self._save()
        return True

    def update_candidate(self, roll_no: str, candidate: Candidate) -> bool:
        """Update existing candidate"""
        if roll_no not in self.candidates:
            return False
        # If roll number changed, remove old entry
        if roll_no != candidate.roll_no:
            del self.candidates[roll_no]
        self.candidates[candidate.roll_no] = candidate
        self._save()
        return True

    def delete_candidate(self, roll_no: str) -> bool:
        """Delete candidate by roll number"""
        if roll_no not in self.candidates:
            return False
        del self.candidates[roll_no]
        self._save()
        return True

    def get_candidate(self, roll_no: str) -> Optional[Candidate]:
        """Get candidate by roll number"""
        return self.candidates.get(roll_no)

    def get_all_candidates(self) -> List[Candidate]:
        """Get all candidates sorted by roll number"""
        return sorted(self.candidates.values(), key=lambda c: c.roll_no)

    # Search and Filter
    def search_candidates(self, query: str, fields: list = None) -> List[Candidate]:
        """Search candidates by query string"""
        if not query:
            return self.get_all_candidates()

        results = [c for c in self.candidates.values() if c.matches_search(query, fields)]
        return sorted(results, key=lambda c: c.roll_no)

    def filter_by_group(self, group: str) -> List[Candidate]:
        """Filter candidates by group"""
        results = [c for c in self.candidates.values() if c.group == group]
        return sorted(results, key=lambda c: c.roll_no)

    def filter_by_section(self, section: str) -> List[Candidate]:
        """Filter candidates by section"""
        results = [c for c in self.candidates.values() if c.section == section]
        return sorted(results, key=lambda c: c.roll_no)

    def filter_by_group_and_section(self, group: str = None, section: str = None) -> List[Candidate]:
        """Filter by group and/or section"""
        results = list(self.candidates.values())
        if group:
            results = [c for c in results if c.group == group]
        if section:
            results = [c for c in results if c.section == section]
        return sorted(results, key=lambda c: c.roll_no)

    # Validation
    def validate_roll_number(self, roll_no: str) -> Tuple[bool, Optional[str]]:
        """
        Validate if roll number exists in database

        Returns:
            Tuple of (is_valid, error_message)
        """
        roll_no_normalized = str(roll_no).strip().upper()
        if roll_no_normalized in self.candidates:
            return True, None
        return False, f"Roll number '{roll_no}' not found in database"

    # Statistics
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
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
        """Get list of unique groups"""
        groups = set(c.group for c in self.candidates.values() if c.group)
        return sorted(groups)

    def get_unique_sections(self) -> List[str]:
        """Get list of unique sections"""
        sections = set(c.section for c in self.candidates.values() if c.section)
        return sorted(sections)

    # Bulk Operations
    def add_candidates_bulk(self, candidates: List[Candidate], skip_duplicates: bool = True) -> Tuple[int, int]:
        """
        Add multiple candidates at once

        Returns:
            Tuple of (added_count, skipped_count)
        """
        added = 0
        skipped = 0

        for candidate in candidates:
            if candidate.roll_no in self.candidates:
                if skip_duplicates:
                    skipped += 1
                    continue
                else:
                    # Update existing
                    self.candidates[candidate.roll_no] = candidate
                    added += 1
            else:
                self.candidates[candidate.roll_no] = candidate
                added += 1

        self._save()
        return added, skipped

    def delete_candidates_bulk(self, roll_numbers: List[str]) -> int:
        """Delete multiple candidates (returns count deleted)"""
        deleted = 0
        for roll_no in roll_numbers:
            if roll_no in self.candidates:
                del self.candidates[roll_no]
                deleted += 1

        if deleted > 0:
            self._save()

        return deleted

    def clear_all(self) -> int:
        """Delete all candidates (returns count deleted)"""
        count = len(self.candidates)
        self.candidates.clear()
        self._save()
        return count

    # Excel Import/Export
    def import_from_excel(self, file_path: str, field_mapping: Dict[str, str],
                          skip_duplicates: bool = True, start_row: int = 2) -> Dict[str, Any]:
        """
        Import candidates from Excel file

        Args:
            file_path: Path to Excel file
            field_mapping: Dict mapping Excel columns to Candidate fields
                          Example: {'A': 'roll_no', 'B': 'name', 'C': 'father_name'}
            skip_duplicates: Whether to skip duplicate roll numbers
            start_row: Row number to start reading from (1-indexed, typically 2 if header in row 1)

        Returns:
            Dict with import results: {
                'added': int,
                'skipped': int,
                'errors': List[str],
                'total_rows': int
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
                    candidates_to_add.append(candidate)

                except Exception as e:
                    errors.append(f"Row {row_idx}: {str(e)}")

            workbook.close()

            # Bulk add
            added, skipped = self.add_candidates_bulk(candidates_to_add, skip_duplicates)

            return {
                'added': added,
                'skipped': skipped,
                'errors': errors,
                'total_rows': total_rows
            }

        except Exception as e:
            logger.error(f"Excel import failed: {e}")
            return {
                'added': 0,
                'skipped': 0,
                'errors': [f"Import failed: {str(e)}"],
                'total_rows': 0
            }

    def export_to_excel(self, file_path: str, include_other_fields: bool = False):
        """Export candidates to Excel file"""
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
                column = col[0].column_letter
                for cell in col:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                sheet.column_dimensions[column].width = min(max_length + 2, 50)

            workbook.save(file_path)
            logger.info(f"Exported {len(self.candidates)} candidates to {file_path}")

        except Exception as e:
            logger.error(f"Excel export failed: {e}")
            raise
```

**Estimated Size:** ~500-600 lines

---

## EXCEL IMPORT WIZARD

### ExcelImportWizard Dialog

**File:** `dialogs.py` (add new class)

```python
class ExcelImportWizard(QWizard):
    """
    Multi-page wizard for importing candidates from Excel

    Pages:
        1. File Selection
        2. Field Mapping
        3. Validation & Preview
        4. Import Progress & Results
    """

    def __init__(self, candidate_db: CandidateDatabase, parent=None):
        super().__init__(parent)
        self.candidate_db = candidate_db
        self.setWindowTitle("Import Candidates from Excel")
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)

        # Add pages
        self.addPage(self._create_file_selection_page())
        self.addPage(self._create_field_mapping_page())
        self.addPage(self._create_validation_page())
        self.addPage(self._create_import_page())

        self.resize(800, 600)

    def _create_file_selection_page(self):
        """Page 1: Select Excel file"""
        page = QWizardPage()
        page.setTitle("Select Excel File")
        page.setSubTitle("Choose the Excel file containing candidate data")

        layout = QVBoxLayout(page)

        # File selector
        file_layout = QHBoxLayout()
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("Click Browse to select Excel file...")
        file_layout.addWidget(self.file_path_edit)

        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self._browse_excel_file)
        file_layout.addWidget(btn_browse)

        layout.addLayout(file_layout)

        # Start row
        layout.addWidget(QLabel("Data starts at row:"))
        self.spin_start_row = QSpinBox()
        self.spin_start_row.setMinimum(1)
        self.spin_start_row.setMaximum(1000000)
        self.spin_start_row.setValue(2)  # Default: row 2 (assuming header in row 1)
        layout.addWidget(self.spin_start_row)

        # Info
        info_label = QLabel(
            "Tip: If your Excel file has headers in row 1, set 'Data starts at row' to 2.\n"
            "Supported formats: .xlsx, .xls"
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        layout.addStretch()

        return page

    def _create_field_mapping_page(self):
        """Page 2: Map Excel columns to Candidate fields"""
        page = QWizardPage()
        page.setTitle("Map Fields")
        page.setSubTitle("Map Excel columns to candidate fields")

        layout = QVBoxLayout(page)

        # Preview table (first 5 rows)
        layout.addWidget(QLabel("Excel Preview (first 5 rows):"))
        self.preview_table = QTableWidget()
        self.preview_table.setMaximumHeight(200)
        layout.addWidget(self.preview_table)

        # Mapping controls
        layout.addWidget(QLabel("Field Mapping:"))

        mapping_widget = QWidget()
        mapping_layout = QFormLayout(mapping_widget)

        self.mapping_combos = {}
        required_fields = ['roll_no', 'name']
        optional_fields = ['father_name', 'group', 'section', 'contact', 'email']

        for field in required_fields + optional_fields:
            combo = QComboBox()
            combo.addItem("-- Not Mapped --", None)
            self.mapping_combos[field] = combo

            label = field.replace('_', ' ').title()
            if field in required_fields:
                label += " *"

            mapping_layout.addRow(label, combo)

        layout.addWidget(mapping_widget)

        # Auto-detect button
        btn_auto_detect = QPushButton("Auto-Detect Mappings")
        btn_auto_detect.clicked.connect(self._auto_detect_mappings)
        layout.addWidget(btn_auto_detect)

        layout.addStretch()

        # Populate preview when page is shown
        page.initializePage = self._initialize_mapping_page

        return page

    def _create_validation_page(self):
        """Page 3: Validate and preview import"""
        page = QWizardPage()
        page.setTitle("Validate Data")
        page.setSubTitle("Review validation results before importing")

        layout = QVBoxLayout(page)

        # Validation results
        layout.addWidget(QLabel("Validation Results:"))
        self.validation_text = QTextEdit()
        self.validation_text.setReadOnly(True)
        self.validation_text.setMaximumHeight(150)
        layout.addWidget(self.validation_text)

        # Options
        self.check_skip_duplicates = QCheckBox("Skip duplicate roll numbers (keep existing)")
        self.check_skip_duplicates.setChecked(True)
        layout.addWidget(self.check_skip_duplicates)

        # Preview table
        layout.addWidget(QLabel("Import Preview (first 10 records):"))
        self.import_preview_table = QTableWidget()
        layout.addWidget(self.import_preview_table)

        # Initialize when shown
        page.initializePage = self._initialize_validation_page

        return page

    def _create_import_page(self):
        """Page 4: Perform import and show results"""
        page = QWizardPage()
        page.setTitle("Import Complete")
        page.setSubTitle("Candidate data has been imported")

        layout = QVBoxLayout(page)

        # Progress bar
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)

        # Results text
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        layout.addWidget(self.results_text)

        # Initialize when shown
        page.initializePage = self._perform_import

        return page

    def _browse_excel_file(self):
        """Browse for Excel file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Excel File",
            "",
            "Excel Files (*.xlsx *.xls)"
        )
        if file_path:
            self.file_path_edit.setText(file_path)

    def _initialize_mapping_page(self):
        """Load Excel preview and populate column combos"""
        file_path = self.file_path_edit.text()
        if not file_path or not os.path.exists(file_path):
            return

        try:
            import openpyxl

            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet = workbook.active

            # Get first 5 rows
            rows_data = []
            for row_idx, row in enumerate(sheet.iter_rows(max_row=5, values_only=True)):
                rows_data.append(row)

            workbook.close()

            if not rows_data:
                return

            # Populate preview table
            self.preview_table.setRowCount(len(rows_data))
            self.preview_table.setColumnCount(len(rows_data[0]))

            # Column headers (A, B, C, ...)
            col_headers = [openpyxl.utils.get_column_letter(i+1) for i in range(len(rows_data[0]))]
            self.preview_table.setHorizontalHeaderLabels(col_headers)

            for row_idx, row in enumerate(rows_data):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if value is not None else "")
                    self.preview_table.setItem(row_idx, col_idx, item)

            # Populate mapping combos with column options
            for combo in self.mapping_combos.values():
                combo.clear()
                combo.addItem("-- Not Mapped --", None)
                for col_letter in col_headers:
                    combo.addItem(f"Column {col_letter}", col_letter)

        except Exception as e:
            QMessageBox.warning(self, "Preview Error", f"Failed to preview Excel file:\n{str(e)}")

    def _auto_detect_mappings(self):
        """Auto-detect field mappings based on header row"""
        file_path = self.file_path_edit.text()
        if not file_path:
            return

        try:
            import openpyxl

            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet = workbook.active

            # Get first row (headers)
            header_row = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True))

            workbook.close()

            # Mapping rules (case-insensitive partial match)
            mapping_rules = {
                'roll_no': ['roll', 'id', 'number', 'regno', 'admission'],
                'name': ['name', 'student', 'candidate'],
                'father_name': ['father', 'parent', 'guardian'],
                'group': ['group', 'stream', 'branch'],
                'section': ['section', 'class', 'division'],
                'contact': ['contact', 'phone', 'mobile', 'telephone'],
                'email': ['email', 'mail']
            }

            detected = {}

            for col_idx, header_value in enumerate(header_row):
                if header_value is None:
                    continue

                header_lower = str(header_value).lower().strip()
                col_letter = openpyxl.utils.get_column_letter(col_idx + 1)

                # Try to match with rules
                for field, keywords in mapping_rules.items():
                    if any(keyword in header_lower for keyword in keywords):
                        if field not in detected:  # First match wins
                            detected[field] = col_letter
                            break

            # Apply detected mappings
            for field, col_letter in detected.items():
                combo = self.mapping_combos[field]
                index = combo.findData(col_letter)
                if index >= 0:
                    combo.setCurrentIndex(index)

            if detected:
                QMessageBox.information(
                    self,
                    "Auto-Detection Complete",
                    f"Detected {len(detected)} field mappings:\n" +
                    "\n".join([f"- {k.replace('_', ' ').title()} → Column {v}" for k, v in detected.items()])
                )
            else:
                QMessageBox.warning(self, "Auto-Detection", "Could not auto-detect any field mappings.")

        except Exception as e:
            QMessageBox.warning(self, "Auto-Detection Error", f"Failed to auto-detect mappings:\n{str(e)}")

    def _initialize_validation_page(self):
        """Validate mappings and show preview"""
        # Get mappings
        field_mapping = {}
        for field, combo in self.mapping_combos.items():
            col_letter = combo.currentData()
            if col_letter:
                field_mapping[col_letter] = field

        # Check required fields
        if 'roll_no' not in field_mapping.values():
            self.validation_text.setPlainText("ERROR: Roll Number field is not mapped (required)")
            return

        if 'name' not in field_mapping.values():
            self.validation_text.setPlainText("ERROR: Name field is not mapped (required)")
            return

        # Try to read some records and validate
        file_path = self.file_path_edit.text()
        start_row = self.spin_start_row.value()

        try:
            import openpyxl

            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet = workbook.active

            candidates_preview = []
            errors = []
            duplicates = []

            for row_idx, row in enumerate(sheet.iter_rows(min_row=start_row, max_row=start_row+9), start=start_row):
                try:
                    candidate_data = {}
                    for col_letter, field_name in field_mapping.items():
                        col_idx = openpyxl.utils.column_index_from_string(col_letter) - 1
                        if col_idx < len(row):
                            cell_value = row[col_idx].value
                            if cell_value is not None:
                                candidate_data[field_name] = str(cell_value).strip()

                    if 'roll_no' not in candidate_data:
                        errors.append(f"Row {row_idx}: Missing roll number")
                        continue

                    if 'name' not in candidate_data:
                        errors.append(f"Row {row_idx}: Missing name")
                        continue

                    # Check for duplicates in existing database
                    if self.candidate_db.get_candidate(candidate_data['roll_no']):
                        duplicates.append(candidate_data['roll_no'])

                    candidate = Candidate(**candidate_data)
                    candidates_preview.append(candidate)

                except Exception as e:
                    errors.append(f"Row {row_idx}: {str(e)}")

            workbook.close()

            # Show validation results
            validation_text = []
            validation_text.append(f"✓ Mapped {len(field_mapping)} fields")
            validation_text.append(f"✓ Preview: {len(candidates_preview)} valid records (from first 10 rows)")

            if duplicates:
                validation_text.append(f"⚠ Found {len(duplicates)} duplicate roll numbers: {', '.join(duplicates)}")

            if errors:
                validation_text.append(f"\n✗ Errors found ({len(errors)}):")
                for error in errors[:5]:  # Show first 5 errors
                    validation_text.append(f"  - {error}")
                if len(errors) > 5:
                    validation_text.append(f"  ... and {len(errors)-5} more")

            self.validation_text.setPlainText("\n".join(validation_text))

            # Populate preview table
            if candidates_preview:
                self.import_preview_table.setRowCount(len(candidates_preview))
                self.import_preview_table.setColumnCount(7)
                self.import_preview_table.setHorizontalHeaderLabels([
                    'Roll No', 'Name', 'Father Name', 'Group', 'Section', 'Contact', 'Email'
                ])

                for row_idx, candidate in enumerate(candidates_preview):
                    self.import_preview_table.setItem(row_idx, 0, QTableWidgetItem(candidate.roll_no))
                    self.import_preview_table.setItem(row_idx, 1, QTableWidgetItem(candidate.name))
                    self.import_preview_table.setItem(row_idx, 2, QTableWidgetItem(candidate.father_name))
                    self.import_preview_table.setItem(row_idx, 3, QTableWidgetItem(candidate.group))
                    self.import_preview_table.setItem(row_idx, 4, QTableWidgetItem(candidate.section))
                    self.import_preview_table.setItem(row_idx, 5, QTableWidgetItem(candidate.contact))
                    self.import_preview_table.setItem(row_idx, 6, QTableWidgetItem(candidate.email))

        except Exception as e:
            self.validation_text.setPlainText(f"Validation failed:\n{str(e)}")

    def _perform_import(self):
        """Actually perform the import"""
        self.progress_bar.setValue(0)
        self.results_text.setPlainText("Importing candidates...\n")

        # Get parameters
        file_path = self.file_path_edit.text()
        start_row = self.spin_start_row.value()
        skip_duplicates = self.check_skip_duplicates.isChecked()

        # Get field mapping
        field_mapping = {}
        for field, combo in self.mapping_combos.items():
            col_letter = combo.currentData()
            if col_letter:
                field_mapping[col_letter] = field

        # Perform import
        try:
            self.progress_bar.setValue(30)

            result = self.candidate_db.import_from_excel(
                file_path,
                field_mapping,
                skip_duplicates=skip_duplicates,
                start_row=start_row
            )

            self.progress_bar.setValue(100)

            # Show results
            results_text = []
            results_text.append("Import Complete!\n")
            results_text.append(f"✓ Added: {result['added']} candidates")
            results_text.append(f"⊘ Skipped: {result['skipped']} duplicates")
            results_text.append(f"Total rows processed: {result['total_rows']}")

            if result['errors']:
                results_text.append(f"\n✗ Errors ({len(result['errors'])}):")
                for error in result['errors'][:10]:
                    results_text.append(f"  - {error}")
                if len(result['errors']) > 10:
                    results_text.append(f"  ... and {len(result['errors'])-10} more")

            self.results_text.setPlainText("\n".join(results_text))

        except Exception as e:
            self.progress_bar.setValue(0)
            self.results_text.setPlainText(f"Import failed:\n{str(e)}")
```

**Estimated Size:** ~400 lines

---

## UI INTEGRATION

### Scanner UI Changes

**File:** `scanner_v2.py` (modifications)

**1. Add Candidate Database Tab**

```python
# In __init__ method, add:
self.candidate_db = CandidateDatabase("candidates.json")

# In tabs creation:
tabs.addTab(self._create_candidate_database_tab(), "Candidate Database")

def _create_candidate_database_tab(self):
    """Create candidate database management tab"""
    widget = QWidget()
    layout = QVBoxLayout(widget)

    # Search and filter controls
    controls_layout = QHBoxLayout()

    # Search bar
    self.candidate_search_edit = QLineEdit()
    self.candidate_search_edit.setPlaceholderText("Search by roll number, name, group, section...")
    self.candidate_search_edit.textChanged.connect(self._filter_candidates)
    controls_layout.addWidget(QLabel("Search:"))
    controls_layout.addWidget(self.candidate_search_edit)

    # Group filter
    self.candidate_group_combo = QComboBox()
    self.candidate_group_combo.addItem("All Groups")
    self.candidate_group_combo.currentTextChanged.connect(self._filter_candidates)
    controls_layout.addWidget(QLabel("Group:"))
    controls_layout.addWidget(self.candidate_group_combo)

    # Section filter
    self.candidate_section_combo = QComboBox()
    self.candidate_section_combo.addItem("All Sections")
    self.candidate_section_combo.currentTextChanged.connect(self._filter_candidates)
    controls_layout.addWidget(QLabel("Section:"))
    controls_layout.addWidget(self.candidate_section_combo)

    layout.addLayout(controls_layout)

    # Candidates table
    self.candidates_table = QTableWidget()
    self.candidates_table.setColumnCount(7)
    self.candidates_table.setHorizontalHeaderLabels([
        'Roll No', 'Name', 'Father Name', 'Group', 'Section', 'Contact', 'Email'
    ])
    self.candidates_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    self.candidates_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    self.candidates_table.doubleClicked.connect(self._edit_candidate)
    layout.addWidget(self.candidates_table)

    # Buttons
    buttons_layout = QHBoxLayout()

    btn_add = QPushButton("Add Candidate")
    btn_add.clicked.connect(self._add_candidate)
    buttons_layout.addWidget(btn_add)

    btn_edit = QPushButton("Edit Selected")
    btn_edit.clicked.connect(self._edit_candidate)
    buttons_layout.addWidget(btn_edit)

    btn_delete = QPushButton("Delete Selected")
    btn_delete.clicked.connect(self._delete_candidates)
    buttons_layout.addWidget(btn_delete)

    buttons_layout.addStretch()

    btn_import = QPushButton("Import from Excel")
    btn_import.clicked.connect(self._import_candidates_from_excel)
    buttons_layout.addWidget(btn_import)

    btn_export = QPushButton("Export to Excel")
    btn_export.clicked.connect(self._export_candidates_to_excel)
    buttons_layout.addWidget(btn_export)

    btn_clear = QPushButton("Clear All")
    btn_clear.clicked.connect(self._clear_all_candidates)
    buttons_layout.addWidget(btn_clear)

    layout.addLayout(buttons_layout)

    # Statistics panel
    self.candidate_stats_label = QLabel()
    layout.addWidget(self.candidate_stats_label)

    # Initial load
    self._refresh_candidates_table()
    self._update_candidate_stats()

    return widget

def _refresh_candidates_table(self, candidates=None):
    """Refresh candidates table"""
    if candidates is None:
        candidates = self.candidate_db.get_all_candidates()

    self.candidates_table.setRowCount(len(candidates))

    for row_idx, candidate in enumerate(candidates):
        self.candidates_table.setItem(row_idx, 0, QTableWidgetItem(candidate.roll_no))
        self.candidates_table.setItem(row_idx, 1, QTableWidgetItem(candidate.name))
        self.candidates_table.setItem(row_idx, 2, QTableWidgetItem(candidate.father_name))
        self.candidates_table.setItem(row_idx, 3, QTableWidgetItem(candidate.group))
        self.candidates_table.setItem(row_idx, 4, QTableWidgetItem(candidate.section))
        self.candidates_table.setItem(row_idx, 5, QTableWidgetItem(candidate.contact))
        self.candidates_table.setItem(row_idx, 6, QTableWidgetItem(candidate.email))

def _filter_candidates(self):
    """Filter candidates based on search and filter controls"""
    search_query = self.candidate_search_edit.text().strip()
    group_filter = self.candidate_group_combo.currentText()
    section_filter = self.candidate_section_combo.currentText()

    # Get candidates
    if search_query:
        candidates = self.candidate_db.search_candidates(search_query)
    else:
        candidates = self.candidate_db.get_all_candidates()

    # Apply group filter
    if group_filter != "All Groups":
        candidates = [c for c in candidates if c.group == group_filter]

    # Apply section filter
    if section_filter != "All Sections":
        candidates = [c for c in candidates if c.section == section_filter]

    self._refresh_candidates_table(candidates)

def _update_candidate_stats(self):
    """Update statistics label"""
    stats = self.candidate_db.get_statistics()

    groups_text = ", ".join([f"{g}: {count}" for g, count in sorted(stats['groups'].items())])
    sections_text = ", ".join([f"{s}: {count}" for s, count in sorted(stats['sections'].items())])

    stats_html = f"""
    <b>Total Candidates:</b> {stats['total_candidates']} |
    <b>Groups ({stats['unique_groups']}):</b> {groups_text if groups_text else 'None'} |
    <b>Sections ({stats['unique_sections']}):</b> {sections_text if sections_text else 'None'}
    """

    self.candidate_stats_label.setText(stats_html)

    # Update filter combos
    self.candidate_group_combo.clear()
    self.candidate_group_combo.addItem("All Groups")
    self.candidate_group_combo.addItems(self.candidate_db.get_unique_groups())

    self.candidate_section_combo.clear()
    self.candidate_section_combo.addItem("All Sections")
    self.candidate_section_combo.addItems(self.candidate_db.get_unique_sections())

def _add_candidate(self):
    """Add new candidate"""
    dialog = CandidateEditorDialog(parent=self)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        candidate = dialog.get_candidate()
        if self.candidate_db.add_candidate(candidate):
            self._refresh_candidates_table()
            self._update_candidate_stats()
            QMessageBox.information(self, "Success", f"Added candidate: {candidate.roll_no}")
        else:
            QMessageBox.warning(self, "Duplicate", f"Roll number {candidate.roll_no} already exists!")

def _edit_candidate(self):
    """Edit selected candidate"""
    selected_rows = self.candidates_table.selectionModel().selectedRows()
    if not selected_rows:
        QMessageBox.warning(self, "No Selection", "Please select a candidate to edit")
        return

    row_idx = selected_rows[0].row()
    roll_no = self.candidates_table.item(row_idx, 0).text()

    candidate = self.candidate_db.get_candidate(roll_no)
    if not candidate:
        return

    dialog = CandidateEditorDialog(candidate=candidate, parent=self)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        updated_candidate = dialog.get_candidate()
        if self.candidate_db.update_candidate(roll_no, updated_candidate):
            self._refresh_candidates_table()
            self._update_candidate_stats()
            QMessageBox.information(self, "Success", "Candidate updated successfully")

def _delete_candidates(self):
    """Delete selected candidates"""
    selected_rows = self.candidates_table.selectionModel().selectedRows()
    if not selected_rows:
        QMessageBox.warning(self, "No Selection", "Please select candidates to delete")
        return

    roll_numbers = [self.candidates_table.item(row.row(), 0).text() for row in selected_rows]

    reply = QMessageBox.question(
        self,
        "Confirm Delete",
        f"Delete {len(roll_numbers)} candidate(s)?",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )

    if reply == QMessageBox.StandardButton.Yes:
        deleted = self.candidate_db.delete_candidates_bulk(roll_numbers)
        self._refresh_candidates_table()
        self._update_candidate_stats()
        QMessageBox.information(self, "Success", f"Deleted {deleted} candidate(s)")

def _import_candidates_from_excel(self):
    """Import candidates from Excel"""
    wizard = ExcelImportWizard(self.candidate_db, parent=self)
    wizard.exec()
    self._refresh_candidates_table()
    self._update_candidate_stats()

def _export_candidates_to_excel(self):
    """Export candidates to Excel"""
    file_path, _ = QFileDialog.getSaveFileName(
        self,
        "Export Candidates",
        "candidates.xlsx",
        "Excel Files (*.xlsx)"
    )

    if file_path:
        try:
            self.candidate_db.export_to_excel(file_path)
            QMessageBox.information(self, "Success", f"Exported to {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", str(e))

def _clear_all_candidates(self):
    """Clear all candidates"""
    reply = QMessageBox.question(
        self,
        "Confirm Clear",
        "Delete ALL candidates from database?\n\nThis action cannot be undone!",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )

    if reply == QMessageBox.StandardButton.Yes:
        count = self.candidate_db.clear_all()
        self._refresh_candidates_table()
        self._update_candidate_stats()
        QMessageBox.information(self, "Success", f"Deleted {count} candidates")
```

**2. Integrate with Scanning Process**

```python
# In process_images method, add validation:
def process_images(self):
    # ... existing code ...

    # For each processed sheet:
    for result in results:
        roll_no = result.roll_number

        # Validate against database
        is_valid, error_msg = self.candidate_db.validate_roll_number(roll_no)

        if not is_valid:
            # Option 1: Reject sheet
            logger.warning(f"Invalid candidate: {roll_no}")
            # Add to rejected list

            # Option 2: Allow but warn
            result.warnings.append(error_msg)
        else:
            # Enrich result with candidate info
            candidate = self.candidate_db.get_candidate(roll_no)
            if candidate:
                result.candidate_name = candidate.name
                result.father_name = candidate.father_name
                result.group = candidate.group
                result.section = candidate.section
```

---

## VALIDATION INTEGRATION

### Connecting Phase 3 and Phase 4

**File:** `omr_processor.py` or `scanner_v2.py`

```python
from quality_validator import validate_candidate_in_database

def validate_sheet_with_database(roll_number: str, candidate_db: CandidateDatabase):
    """
    Validate roll number against candidate database

    Returns:
        QualityIssue if invalid, None if valid
    """
    candidate_list = [c.roll_no for c in candidate_db.get_all_candidates()]
    is_valid, issue = validate_candidate_in_database(roll_number, candidate_list)
    return issue if not is_valid else None
```

---

## IMPLEMENTATION STEPS

### Step-by-Step Implementation Plan

**Total Estimated Time:** 2-3 hours

#### **Step 1: Create candidate_database.py (45 minutes)**
- [ ] Create file with imports
- [ ] Implement `Candidate` dataclass (~50 lines)
- [ ] Implement `CandidateDatabase` class (~400 lines)
  - [ ] __init__, _load, _save
  - [ ] CRUD operations (add, update, delete, get)
  - [ ] Search and filter methods
  - [ ] Validation methods
  - [ ] Statistics methods
  - [ ] Bulk operations
  - [ ] Excel import/export
- [ ] Test module: compile, import, create instances

#### **Step 2: Create CandidateEditorDialog (30 minutes)**
- [ ] Add to `dialogs.py`
- [ ] Create dialog UI (~150 lines)
  - [ ] Form layout with all fields
  - [ ] Validation on save
  - [ ] get_candidate() method
- [ ] Test dialog: open, fill, save

#### **Step 3: Create ExcelImportWizard (60 minutes)**
- [ ] Add to `dialogs.py`
- [ ] Implement 4 wizard pages (~400 lines)
  - [ ] Page 1: File selection
  - [ ] Page 2: Field mapping with auto-detect
  - [ ] Page 3: Validation and preview
  - [ ] Page 4: Import progress and results
- [ ] Test wizard: full import flow

#### **Step 4: Integrate UI into Scanner (45 minutes)**
- [ ] Add candidate_db initialization to scanner
- [ ] Create candidate database tab (~200 lines)
  - [ ] Table with search and filters
  - [ ] Buttons (add, edit, delete, import, export, clear)
  - [ ] Statistics panel
- [ ] Implement all button handlers (~150 lines)
- [ ] Test UI: add, edit, delete, search, filter

#### **Step 5: Connect to Scanning Process (20 minutes)**
- [ ] Integrate validation in process_images
- [ ] Enrich results with candidate info
- [ ] Add warning/rejection for invalid candidates
- [ ] Update result exports to include candidate names

#### **Step 6: Testing (20 minutes)**
- [ ] Create test Excel file with 20 candidates
- [ ] Test import wizard (auto-detect, validation, import)
- [ ] Test search and filters
- [ ] Test scanning with database validation
- [ ] Test result exports

#### **Step 7: Documentation (20 minutes)**
- [ ] Create PHASE_4_IMPLEMENTATION_SUMMARY.md
- [ ] Update MASTER_PLAN status
- [ ] Add usage examples
- [ ] Document Excel format requirements

---

## TESTING STRATEGY

### Unit Tests

```python
# Test Candidate dataclass
def test_candidate_creation():
    c = Candidate(roll_no="12345", name="John Doe")
    assert c.roll_no == "12345"
    assert c.name == "John Doe"

def test_candidate_validation():
    with pytest.raises(ValueError):
        Candidate(roll_no="", name="John")  # Empty roll number

    with pytest.raises(ValueError):
        Candidate(roll_no="12345", name="")  # Empty name

def test_candidate_search():
    c = Candidate(roll_no="12345", name="John Doe", group="Science")
    assert c.matches_search("john")
    assert c.matches_search("science")
    assert not c.matches_search("commerce")

# Test CandidateDatabase
def test_database_add():
    db = CandidateDatabase(":memory:")
    c = Candidate(roll_no="12345", name="John Doe")
    assert db.add_candidate(c) == True
    assert db.add_candidate(c) == False  # Duplicate

def test_database_search():
    db = CandidateDatabase(":memory:")
    db.add_candidate(Candidate(roll_no="12345", name="John Doe", group="Science"))
    db.add_candidate(Candidate(roll_no="12346", name="Jane Smith", group="Commerce"))

    results = db.search_candidates("john")
    assert len(results) == 1
    assert results[0].roll_no == "12345"

def test_database_filter_by_group():
    db = CandidateDatabase(":memory:")
    db.add_candidate(Candidate(roll_no="12345", name="John Doe", group="Science"))
    db.add_candidate(Candidate(roll_no="12346", name="Jane Smith", group="Commerce"))

    results = db.filter_by_group("Science")
    assert len(results) == 1
    assert results[0].roll_no == "12345"
```

### Integration Tests

```python
# Test Excel import
def test_excel_import():
    db = CandidateDatabase(":memory:")

    # Create test Excel file
    # ... create test file ...

    field_mapping = {'A': 'roll_no', 'B': 'name', 'C': 'group'}
    result = db.import_from_excel("test.xlsx", field_mapping)

    assert result['added'] > 0
    assert result['errors'] == []

# Test scanning with database validation
def test_scanning_with_validation():
    db = CandidateDatabase(":memory:")
    db.add_candidate(Candidate(roll_no="12345", name="John Doe"))

    # Valid roll number
    is_valid, msg = db.validate_roll_number("12345")
    assert is_valid == True

    # Invalid roll number
    is_valid, msg = db.validate_roll_number("99999")
    assert is_valid == False
    assert "not found" in msg
```

### Manual Testing Checklist

- [ ] Create candidates manually (add dialog)
- [ ] Edit existing candidates
- [ ] Delete single candidate
- [ ] Delete multiple candidates
- [ ] Search by roll number
- [ ] Search by name (partial match)
- [ ] Filter by group
- [ ] Filter by section
- [ ] Combined filters (group + section)
- [ ] Import Excel with headers in row 1
- [ ] Import Excel with data starting row 2
- [ ] Auto-detect field mappings
- [ ] Handle duplicate roll numbers during import
- [ ] Handle missing required fields during import
- [ ] Export database to Excel
- [ ] Clear all candidates
- [ ] Scan sheet with valid roll number
- [ ] Scan sheet with invalid roll number
- [ ] Verify candidate name appears in results

---

## FILE CHANGES SUMMARY

### New Files

1. **candidate_database.py** (~550 lines)
   - Candidate dataclass
   - CandidateDatabase class
   - All CRUD and search operations

2. **PHASE_4_INDEPTH_PLAN.md** (this file, ~600 lines)
   - Complete implementation plan

3. **PHASE_4_IMPLEMENTATION_SUMMARY.md** (to be created, ~400 lines)
   - Post-implementation documentation

### Modified Files

1. **dialogs.py** (+~550 lines)
   - CandidateEditorDialog class (~150 lines)
   - ExcelImportWizard class (~400 lines)

2. **scanner_v2.py** (+~400 lines)
   - Candidate database tab creation (~200 lines)
   - All button handlers (~200 lines)
   - Integration with scanning process (~50 lines)

3. **models.py** (+~20 lines)
   - Add candidate info fields to StudentResult:
     ```python
     @dataclass
     class StudentResult:
         # ... existing fields ...
         candidate_name: str = ""
         father_name: str = ""
         group: str = ""
         section: str = ""
     ```

4. **MASTER_PLAN_ADDMEN_COMPETITOR.md** (update status)
   - Mark Phase 4 as complete
   - Update implementation priority

---

## SUCCESS METRICS

### Functionality Checklist

**Core Features:**
- [x] Candidate dataclass with all required fields
- [x] CandidateDatabase with JSON persistence
- [x] CRUD operations (add, update, delete, get)
- [x] Search functionality (multi-field)
- [x] Filter by group and section
- [x] Excel import wizard with field mapping
- [x] Excel export
- [x] Candidate editor dialog
- [x] Database management UI tab
- [x] Integration with scanning process
- [x] Result enrichment with candidate info

**Quality Metrics:**
- [ ] Successfully import 100+ candidates from Excel
- [ ] Search response time < 100ms for 1000 candidates
- [ ] Zero data loss (persistence works correctly)
- [ ] Validation catches all invalid roll numbers
- [ ] Auto-detect correctly maps 80%+ of standard Excel formats

**User Experience:**
- [ ] Intuitive Excel import wizard (4 clear steps)
- [ ] Clear error messages for validation failures
- [ ] Fast search and filter (instant results)
- [ ] Easy bulk operations (import, delete)
- [ ] Helpful statistics display

---

## COMPETITIVE ANALYSIS

### Addmen OMR Software Features

**Candidate Database:**
- ✅ Candidate records table
- ✅ Excel import
- ✅ ECAS online integration (optional for us)
- ✅ Validation during scanning
- ✅ Group/Section filtering

### Our Implementation

**Matches Addmen:**
- ✅ Full candidate records (roll no, name, father name, group, section, contact, email)
- ✅ Excel import with field mapping
- ✅ Validation against database
- ✅ Group/Section filtering
- ✅ Search functionality

**Exceeds Addmen:**
- ✅ More flexible search (multi-field, partial match)
- ✅ Modern wizard-based Excel import
- ✅ Auto-detect field mappings
- ✅ Real-time search and filter
- ✅ Statistics dashboard
- ✅ JSON persistence (easy backup/version control)
- ✅ Extensible other_fields for custom attributes

---

## FUTURE ENHANCEMENTS (Phase 4B - Optional)

1. **SQLite Backend**
   - Replace JSON with SQLite for better performance with 10,000+ candidates
   - Add indexing for faster searches
   - Transaction support

2. **Photo Management**
   - Upload candidate photos
   - Display in results and reports
   - Face recognition for validation

3. **Barcode Generation**
   - Generate unique barcodes for each candidate
   - Print barcode labels for sheets
   - Barcode scanning for faster identification

4. **ECAS Online Integration**
   - Fetch candidate data from online ECAS systems
   - Sync with institutional databases
   - Real-time updates

5. **Advanced Analytics**
   - Attendance tracking across multiple exams
   - Performance trends per candidate
   - Group/section comparisons

6. **Import from Other Sources**
   - CSV import
   - Google Sheets integration
   - Direct database connection (MySQL, PostgreSQL)

---

## CONCLUSION

Phase 4 will add industrial-grade candidate management to our OMR Scanner, matching Addmen's capabilities while offering superior user experience through:

- **Intuitive Excel import wizard** with auto-detection
- **Flexible search and filtering** for quick candidate lookup
- **Seamless integration** with quality validation (Phase 3)
- **Result enrichment** with candidate information
- **Modern UI** with real-time updates

**Implementation Approach:**
1. Bottom-up: Start with data structures (Candidate, CandidateDatabase)
2. Build dialogs: CandidateEditorDialog, ExcelImportWizard
3. Integrate UI: Add tab to scanner
4. Connect workflow: Validation and result enrichment
5. Test thoroughly: Unit tests, integration tests, manual testing

**Estimated Time:** 2-3 hours (matches MASTER_PLAN estimate)

**Deliverables:**
- `candidate_database.py` (~550 lines) ✓ Planned
- UI integration in `scanner_v2.py` (~400 lines) ✓ Planned
- Dialogs in `dialogs.py` (~550 lines) ✓ Planned
- Complete documentation ✓ Planned
- Testing coverage ✓ Planned

**Next Step:** Begin implementation with Step 1 (candidate_database.py)

---

*Phase 4 In-Depth Plan Complete - Ready for Implementation!*
