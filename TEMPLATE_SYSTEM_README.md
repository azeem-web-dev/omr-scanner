# OMR Template System - Complete Guide

## Overview
The OMR Template System transforms your scanner into a professional examination management solution with custom template design, PDF generation, and template-based scanning capabilities.

## Features

### 1. Visual Template Designer
- **Drag-and-drop interface** for designing OMR sheets
- **Real-time preview** of templates
- **Customizable components**:
  - Header with institution name, exam title, instructions
  - Student information section (roll number, name)
  - Multiple answer sections with flexible layouts
  - Anchor marks for alignment

### 2. OMR Sheet Generator
- Generate **print-ready PDF** files from templates
- Batch generation with student pre-fill data
- High-resolution output (300 DPI default)
- Multiple paper sizes (A4, Letter, Legal, A3)
- Portrait and landscape orientations

### 3. Template-Based Scanner
- Automatic template detection
- Perspective correction using anchor marks
- Skew correction
- Template-specific ROI detection
- Enhanced accuracy with template definitions

### 4. Template Management
- SQLite database for template storage
- Categories and tags for organization
- Search and filter functionality
- Import/export templates
- Template versioning
- Backup and restore

## Installation

### Required Dependencies
```bash
pip install pillow reportlab PyQt6 opencv-python numpy scikit-learn pandas
```

### Optional Dependencies (for enhanced features)
```bash
pip install pytesseract  # For OCR-based template ID detection
```

## Quick Start

### 1. Create a Template

```python
from template_designer import TemplateDesignerDialog
from PyQt6.QtWidgets import QApplication
import sys

app = QApplication(sys.argv)

# Open template designer
designer = TemplateDesignerDialog()
if designer.exec() == QDialog.DialogCode.Accepted:
    template = designer.get_template()
    print(f"Created template: {template.template_name}")
```

### 2. Generate OMR Sheets

```python
from omr_sheet_generator import OMRSheetGenerator
from template_manager import TemplateManager

# Load template
manager = TemplateManager()
template = manager.load_template("template_id_here")

# Generate PDF
generator = OMRSheetGenerator(template)

# Generate 50 blank sheets
generator.generate_pdf("exam_sheets.pdf", num_sheets=50)

# Generate with pre-filled student data
students = [
    ("John Doe", "123456"),
    ("Jane Smith", "123457"),
    # ... more students
]
generator.generate_pdf("exam_sheets_prefilled.pdf", student_list=students)
```

### 3. Scan OMR Sheets

```python
from template_scanner import TemplateScanner
import cv2

# Load template
template = manager.load_template("template_id_here")

# Create scanner
scanner = TemplateScanner(template)

# Load scanned image
image = cv2.imread("scanned_sheet.jpg")

# Preprocess and align
preprocessed = scanner.preprocess_image(image)

# Detect roll number
roll_number = scanner.detect_roll_number(preprocessed)

# Detect answers
answers = scanner.detect_answers(preprocessed)

print(f"Roll Number: {roll_number}")
print(f"Answers: {answers}")
```

### 4. Manage Templates

```python
from template_manager import TemplateManager

manager = TemplateManager()

# List all templates
templates = manager.list_templates()
for t in templates:
    print(f"{t['template_name']} - {t['total_questions']} questions")

# Search templates
results = manager.list_templates(search_query="midterm")

# Filter by category
poly_templates = manager.list_templates(category="polytechnic")

# Export template
manager.export_template("template_id", "exported_template.json")

# Import template
new_id = manager.import_template("imported_template.json", category="imported")

# Create backup
manager.create_backup(Path("backups/2025-01-15"))

# Restore backup
manager.restore_backup(Path("backups/2025-01-15"))
```

## Template Structure

### Complete Template Example

```json
{
  "template_id": "unique-uuid-here",
  "template_name": "Polytechnic Entrance Exam",
  "version": "1.0",
  "author": "Rise Krishna Sai Polytechnic",
  "paper_size": [210, 297],
  "orientation": "portrait",
  "margins": {"top": 10, "bottom": 10, "left": 10, "right": 10},
  "header": {
    "position": {"x": 10, "y": 10, "width": 190, "height": 35},
    "institution_name": "Rise Krishna Sai Polytechnic",
    "exam_title": "Polytechnic Entrance Examination",
    "exam_date": "",
    "instructions": "Fill bubbles completely with dark pencil",
    "show_template_id": true
  },
  "student_info": {
    "position": {"x": 10, "y": 50, "width": 190, "height": 28},
    "roll_number_digits": 6,
    "roll_number_style": "bubble_grid",
    "name_field": true,
    "name_field_type": "text_box"
  },
  "answer_sections": [
    {
      "section_id": "physics",
      "section_name": "Physics (1-40)",
      "start_question": 1,
      "end_question": 40,
      "position": {"x": 10, "y": 83, "width": 45, "height": 200},
      "columns": 1,
      "bubble_config": {
        "style": "circle",
        "diameter": 4.0,
        "spacing_horizontal": 8.0,
        "spacing_vertical": 8.0,
        "fill_threshold": 0.3,
        "options": ["A", "B", "C", "D"]
      }
    }
  ],
  "anchor_marks": [
    {"position": {"x": 5, "y": 5}, "size": 5, "style": "square"},
    {"position": {"x": 205, "y": 5}, "size": 5, "style": "square"},
    {"position": {"x": 5, "y": 292}, "size": 5, "style": "square"},
    {"position": {"x": 205, "y": 292}, "size": 5, "style": "square"}
  ],
  "processing_config": {
    "dpi": 300,
    "threshold_method": "otsu",
    "denoise": true,
    "deskew": true
  },
  "marking_scheme": {
    "correct": 1.0,
    "incorrect": 0.0,
    "unanswered": 0.0
  }
}
```

## Pre-Built Templates

The system includes 3 ready-to-use templates:

1. **Standard 100 Questions**
   - 4 columns of 25 questions each
   - A, B, C, D options
   - Suitable for general MCQ exams

2. **Simple 50 Questions**
   - 2 columns of 25 questions each
   - Ideal for quizzes and short tests

3. **Polytechnic 160 Questions (PCM)**
   - Physics: Questions 1-40
   - Chemistry: Questions 41-80
   - Mathematics: Questions 81-160
   - Designed for entrance examinations

## Advanced Features

### 1. Custom Bubble Styles
- Circle (default)
- Square
- Oval
- Rectangle

### 2. Multi-Column Layouts
- 1-6 columns per section
- Automatic spacing calculation

### 3. Variable Options
- 3-6 options per question (A-F)
- Custom option labels

### 4. Anchor Mark Styles
- Square (default)
- Circle
- Cross

### 5. Scan Quality Validation
```python
scanner = TemplateScanner(template)
is_valid, issues = scanner.validate_scan_quality(image)

if not is_valid:
    print("Scan quality issues:")
    for issue in issues:
        print(f"  - {issue}")
```

### 6. Template Auto-Detection
```python
from template_scanner import auto_detect_template

# Automatically detect which template was used
template = auto_detect_template(scanned_image, manager)
if template:
    print(f"Detected template: {template.template_name}")
```

## Best Practices

### Template Design
1. **Leave adequate margins** (minimum 10mm)
2. **Use anchor marks** in all 4 corners
3. **Maintain consistent spacing** between bubbles
4. **Test print and scan** before mass production
5. **Include clear instructions** for students
6. **Use template ID** for automatic detection

### Scanning
1. **Use flatbed scanner** for best quality
2. **Scan at 300 DPI** or higher
3. **Ensure good lighting** (no shadows)
4. **Align sheets properly** on scanner bed
5. **Clean scanner glass** regularly
6. **Use grayscale mode** for faster processing

### Sheet Generation
1. **Test with sample sheets** first
2. **Verify print quality** at 300 DPI
3. **Use quality paper** (70-80 GSM)
4. **Print alignment marks** for accuracy
5. **Keep backup** of blank templates

## Troubleshooting

### Common Issues

**Issue: Preview not showing**
- Solution: Click "Refresh Preview" button
- Check if all required fields are filled

**Issue: PDF generation fails**
- Solution: Install reportlab: `pip install reportlab`
- Check file permissions for output directory

**Issue: Scan accuracy low**
- Solution: Increase scan DPI to 400-600
- Clean scanner glass
- Ensure sheets are flat (no folds)
- Check bubble fill threshold in template

**Issue: Anchor marks not detected**
- Solution: Increase anchor mark size (8-10mm)
- Use higher contrast (black markers)
- Verify anchor positions in template

**Issue: Roll number detection fails**
- Solution: Use bubble grid instead of text box
- Increase bubble size
- Ensure proper filling of bubbles

## Integration with Main Application

To integrate with the existing scanner application (scanner_v2.py):

1. Add template designer menu option
2. Add template selection dropdown
3. Use TemplateScanner instead of OMRProcessor
4. Store template ID with exam settings
5. Generate sheets from templates

Example integration:
```python
# In scanner_v2.py
from template_designer import TemplateDesignerDialog
from template_manager import TemplateManager
from template_scanner import TemplateScanner

# Add menu action
action_template_designer = QAction("📐 Template Designer", self)
action_template_designer.triggered.connect(self._open_template_designer)

def _open_template_designer(self):
    dialog = TemplateDesignerDialog()
    if dialog.exec() == QDialog.DialogCode.Accepted:
        template = dialog.get_template()
        # Save template and use for scanning
        manager = TemplateManager()
        template_id = manager.save_template(template)
```

## API Reference

### OMRTemplate
Main template class containing all configuration.

**Methods:**
- `to_json()` - Export to JSON string
- `from_json(json_str)` - Import from JSON
- `to_dict()` - Convert to dictionary
- `from_dict(data)` - Create from dictionary

### OMRSheetGenerator
Generates printable OMR sheets.

**Methods:**
- `generate_sheet(sheet_number, student_name, roll_number)` - Generate single sheet
- `generate_pdf(output_path, num_sheets, student_list)` - Generate PDF
- `generate_sample_filled(answers)` - Generate filled sample for testing

### TemplateScanner
Scans OMR sheets using template definitions.

**Methods:**
- `preprocess_image(image)` - Preprocess and align
- `detect_roll_number(image)` - Extract roll number
- `detect_answers(image)` - Extract all answers
- `validate_scan_quality(image)` - Check scan quality
- `detect_template_id(image)` - Identify template

### TemplateManager
Manages template storage and organization.

**Methods:**
- `save_template(template, category, tags, description)` - Save template
- `load_template(template_id)` - Load template
- `delete_template(template_id)` - Delete template
- `list_templates(category, search_query, favorites_only)` - List templates
- `export_template(template_id, export_path)` - Export template
- `import_template(import_path, category)` - Import template
- `create_backup(backup_path)` - Create backup
- `restore_backup(backup_path)` - Restore from backup

## Support

For issues, questions, or contributions:
- Check the troubleshooting section
- Review example code in each module's `__main__` section
- Test with provided sample templates
- Verify all dependencies are installed

## License

This OMR Template System is part of the Smart Scan OMR application developed for Rise Krishna Sai Polytechnic.

---

**Version:** 1.0
**Last Updated:** January 2025
**Author:** High-Flyer Solutions