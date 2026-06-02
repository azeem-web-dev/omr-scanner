# Template System Integration Guide

## Overview

The advanced OMR template system has been successfully integrated into the main Smart Scan OMR application (scanner_v2.py). This guide explains how to use the new template features.

## New Features Added

### 1. Templates Menu
A new "Templates" menu has been added to the menu bar with the following options:

- **Template Designer (Ctrl+T)**: Open the visual template designer to create custom OMR templates
- **Generate OMR Sheets (Ctrl+G)**: Generate printable PDF OMR sheets from templates
- **Manage Templates**: Browse, search, export, and delete saved templates

### 2. Integration Points

#### Main Application Changes:
- Added template system imports with fallback if modules are unavailable
- Initialized TemplateManager on app startup
- Added `current_template` state variable to track active template
- Implemented three new menu handlers:
  - `_open_template_designer()`: Opens template designer dialog
  - `_generate_omr_sheets()`: Generates PDF sheets from templates
  - `_manage_templates()`: Template management interface

## Quick Start Guide

### Step 1: Create Sample Templates
On first use, when you try to generate sheets, the system will ask if you want to create sample templates. Click "Yes" to create 3 ready-to-use templates:

1. **Standard 100 Questions** (4-column layout)
2. **Simple 50 Questions** (2-column layout)
3. **Polytechnic 160 Questions PCM** (Physics/Chemistry/Math sections)

### Step 2: Design a Custom Template
1. Go to **Templates → Template Designer** (or press Ctrl+T)
2. Use the visual designer to:
   - Set basic info (template name, paper size, orientation)
   - Configure header (institution name, exam title, instructions)
   - Set student info section (roll number format, name field)
   - Add answer sections with custom layouts
   - Configure settings (DPI, processing options)
3. Preview your template in real-time
4. Click "Save" and choose whether to save to library

### Step 3: Generate OMR Sheets
1. Go to **Templates → Generate OMR Sheets** (or press Ctrl+G)
2. Select a template from the list
3. Enter number of sheets to generate (default: 50)
4. Choose output PDF filename
5. Click OK to generate

The system will create a print-ready PDF with:
- Institution name and exam title in header
- Student information section with roll number grid
- Answer bubbles organized by sections
- Anchor marks in corners for automatic alignment
- Sheet numbers and template IDs for tracking

### Step 4: Manage Templates
1. Go to **Templates → Manage Templates**
2. Use the search bar to find templates by name
3. Filter by category (standard, polytechnic, custom, etc.)
4. Select a template to:
   - **Use Selected**: Load template for current session
   - **Export**: Save template to external JSON file
   - **Delete**: Remove template from library

## Template Database

Templates are stored in:
- **Database**: `templates/templates.db` (SQLite)
- **Files**: `templates/templates_files/*.json`

This allows for:
- Fast searching and filtering
- Template categorization and tagging
- Usage tracking
- Favorites system
- Backup and restore capabilities

## Advanced Features

### Template Designer Features:
- **Real-time preview**: See your template as you design it
- **Flexible layouts**: 1-6 columns per section
- **Custom sections**: Physics, Chemistry, Math, or any custom subject
- **Bubble styles**: Circle, square, oval, rectangle
- **Variable options**: 3-6 options per question (A-F)
- **Anchor marks**: Automatic alignment using corner marks
- **Multiple paper sizes**: A4, Letter, Legal, A3
- **Portrait/Landscape**: Full orientation support

### PDF Generation Features:
- **High resolution**: 300 DPI default for crisp printing
- **Batch generation**: Generate 1-1000+ sheets at once
- **Student pre-fill**: Option to pre-fill student names and roll numbers
- **Professional output**: Print-ready PDF with proper margins
- **Unique sheet numbers**: Each sheet has a unique identifier
- **Template ID**: Embedded template ID for auto-detection

### Template Management Features:
- **Search**: Find templates by name or description
- **Categories**: Organize templates (standard, polytechnic, custom, imported)
- **Tags**: Tag templates for easy filtering
- **Usage tracking**: See which templates are used most
- **Import/Export**: Share templates between installations
- **Backup/Restore**: Protect your template library

## Integration with Existing Workflow

The template system is designed to complement the existing OMR scanning workflow:

### Current Workflow (Unchanged):
1. Configure Exam → Set questions, sections, marking scheme
2. Upload Answer Key → Scan answer key OMR
3. Upload Sheets → Load student OMR sheets
4. Scan All → Process and evaluate
5. Export Results → Save as CSV/JSON

### Enhanced Workflow (With Templates):
1. **Design Template** → Create custom OMR layout with Template Designer
2. **Generate Sheets** → Create printable PDFs with institution branding
3. **Print & Distribute** → Print generated PDFs for exam
4. **Collect Sheets** → Students fill OMR sheets
5. **Configure Exam** → Set marking scheme (same as before)
6. **Upload Answer Key** → Scan answer key OMR (same as before)
7. **Upload Sheets** → Load filled student OMRs (same as before)
8. **Scan All** → Process with improved accuracy using template definitions
9. **Export Results** → Save results (same as before)

## Benefits of Using Templates

1. **Professional Appearance**: Custom branding with institution name and logo
2. **Better Accuracy**: Template-based scanning uses anchor marks for alignment
3. **Flexibility**: Design templates for any exam format
4. **Reusability**: Save and reuse templates for recurring exams
5. **Consistency**: Ensure all OMR sheets follow the same format
6. **Time Saving**: Generate hundreds of sheets in seconds
7. **Error Reduction**: Automatic alignment and skew correction

## Technical Details

### Files Added:
- `template_schema.py`: Data structures for templates
- `omr_sheet_generator.py`: PDF generation engine
- `template_designer.py`: Visual designer UI
- `template_manager.py`: Database and storage management
- `template_scanner.py`: Template-based scanning engine
- `TEMPLATE_SYSTEM_README.md`: Comprehensive documentation

### Files Modified:
- `scanner_v2.py`: Added Templates menu and integration code

### Dependencies Added:
- `pillow`: Image generation (usually already installed)
- `reportlab`: PDF generation

Install missing dependencies with:
```bash
pip install pillow reportlab
```

## Troubleshooting

### "Template system not available"
- Ensure all template modules are in the same directory as scanner_v2.py
- Check that pillow and reportlab are installed
- Verify no import errors in template modules

### PDF generation fails
- Install reportlab: `pip install reportlab`
- Check write permissions for output directory
- Ensure enough disk space for PDF files

### Preview not showing in designer
- Click "Refresh Preview" button
- Ensure all required template fields are filled
- Check for error messages in status bar

### Template database errors
- Check `templates/` directory exists and is writable
- Delete `templates/templates.db` to reset database
- Re-create sample templates if needed

## Next Steps

1. **Create your first template**: Try the Template Designer with your institution details
2. **Generate test sheets**: Create a small batch (5-10 sheets) for testing
3. **Test scan accuracy**: Print, fill, scan, and verify results
4. **Build template library**: Create templates for all your exam types
5. **Share templates**: Export and share templates with colleagues

## Support

For detailed API reference and advanced usage, see:
- `TEMPLATE_SYSTEM_README.md`: Complete template system documentation
- `template_schema.py`: Template data structure examples
- Each module's `__main__` section: Working code examples

---

**Version**: 1.0
**Last Updated**: January 2025
**Integration Status**: ✅ Complete
