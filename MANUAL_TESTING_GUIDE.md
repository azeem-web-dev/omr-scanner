# 📝 Manual Testing Guide - Complete Workflow

## Overview

This guide walks you through manually testing the entire OMR template system from start to finish:
1. Design a custom template
2. Generate PDF sheets
3. Print and fill bubbles manually
4. Scan the filled sheets
5. View and verify results

**Estimated Time**: 20-30 minutes

---

## Prerequisites

✅ Application installed and working
✅ Printer available (or PDF viewer for digital filling)
✅ Scanner/Camera available (or use phone camera)
✅ Pen/Pencil for filling bubbles

---

## 🎯 Test Workflow 1: Using Pre-Built Template (Quick Test - 10 min)

### Step 1: Launch Application

```bash
cd "C:\Users\ridah\Downloads\rise poly-apptitude-scanner"
py scanner_v2.py
```

**Expected Result**: Application window opens with "Smart Scan OMR" title

---

### Step 2: Generate OMR Sheets

1. **Open Sheet Generator**
   - Click: `Menu Bar → Templates → Generate OMR Sheets`
   - Or press: `Ctrl+G`

2. **Select Template**
   - From dropdown, choose: **"Simple 50 Questions"**
   - This is a good starter template with 50 questions

3. **Configure Generation**
   - Number of sheets: `5`
   - Output file: Click "Browse" and save as `test_sheets.pdf` on Desktop

4. **Generate**
   - Click: `OK`
   - Wait for progress dialog

**Expected Result**:
- PDF file created on Desktop
- Success message appears
- File size: ~200-500 KB (for 5 sheets)

---

### Step 3: Print the Sheets

1. **Open PDF**
   - Navigate to Desktop
   - Open `test_sheets.pdf`

2. **Print Settings**
   - Print 2-3 sheets (to save paper)
   - Settings:
     - Paper: A4
     - Orientation: Portrait
     - Scale: 100% (DO NOT scale to fit)
     - Quality: Normal or High

3. **Print**
   - Click Print
   - Collect printed sheets

**Expected Result**:
- Clear, readable sheets
- Bubbles are circular and well-defined
- Text is crisp
- Sheet number visible in top-right (001, 002, 003)

---

### Step 4: Fill Bubbles Manually

For each sheet, fill some answers:

**Sheet 1** (Sample Answer Pattern):
```
Roll Number: 123456 (fill bubbles for each digit)
Name: Write "TEST STUDENT 1"

Answers (fill completely with pen/pencil):
Q1:  A    Q11: B    Q21: C    Q31: D    Q41: A
Q2:  B    Q12: C    Q22: D    Q32: A    Q42: B
Q3:  C    Q13: D    Q23: A    Q33: B    Q43: C
Q4:  D    Q14: A    Q24: B    Q34: C    Q44: D
Q5:  A    Q15: B    Q25: C    Q35: D    Q45: A
Q6:  B    Q16: C    Q26: D    Q36: A    Q46: B
Q7:  C    Q17: D    Q27: A    Q37: B    Q47: C
Q8:  D    Q18: A    Q28: B    Q38: C    Q48: D
Q9:  A    Q19: B    Q29: C    Q39: D    Q49: A
Q10: B    Q20: C    Q30: D    Q40: A    Q50: B
```

**Important Filling Tips**:
- ✅ Fill bubbles COMPLETELY with dark pen/pencil
- ✅ Stay within bubble boundaries
- ✅ Use black or dark blue ink
- ❌ Don't use light colors
- ❌ Don't make stray marks

**Expected Result**:
- Clearly filled bubbles
- No smudges or tears
- Sheet remains flat

---

### Step 5: Scan the Filled Sheets

**Option A: Using Scanner**
1. Place sheet on scanner glass
2. Scan settings:
   - Color: Grayscale or Color
   - Resolution: 200-300 DPI
   - Format: JPG or PNG
3. Save as: `sheet1.jpg`, `sheet2.jpg`, etc.

**Option B: Using Phone Camera**
1. Place sheet on flat surface
2. Good lighting (no shadows)
3. Camera directly above sheet (avoid angle)
4. Capture entire sheet including corners
5. Transfer images to computer

**Expected Result**:
- Clear, readable image
- All 4 corners visible
- No skew or distortion
- File size: 500 KB - 2 MB per sheet

---

### Step 6: Configure Exam in Application

1. **Open Configure Exam Dialog**
   - Click: `Configure Exam` button
   - Or press: `Ctrl+E`

2. **Enter Exam Details**
   - Exam Name: `Test Exam - 50 Questions`
   - Number of Questions: `50`
   - Number of Options: `4` (A, B, C, D)

3. **Upload Answer Key**
   - Click: `Upload Answer Key` button
   - Create a text file `answer_key.txt` with:
   ```
   1,A
   2,B
   3,C
   4,D
   5,A
   6,B
   7,C
   8,D
   9,A
   10,B
   11,B
   12,C
   13,D
   14,A
   15,B
   16,C
   17,D
   18,A
   19,B
   20,C
   21,C
   22,D
   23,A
   24,B
   25,C
   26,D
   27,A
   28,B
   29,C
   30,D
   31,D
   32,A
   33,B
   34,C
   35,D
   36,A
   37,B
   38,C
   39,D
   40,A
   41,A
   42,B
   43,C
   44,D
   45,A
   46,B
   47,C
   48,D
   49,A
   50,B
   ```
   - Select this file

4. **Save Configuration**
   - Click: `Save Configuration`

**Expected Result**:
- "Configuration saved successfully" message
- Answer key loaded

---

### Step 7: Upload and Scan Sheets

1. **Upload Sheets**
   - Click: `Upload Sheets` button
   - Select all scanned images (`sheet1.jpg`, `sheet2.jpg`, etc.)
   - Click: Open

2. **View Uploaded Sheets**
   - Sheets appear in the list
   - Status shows "Pending"

3. **Start Processing**
   - Click: `Process Sheets` button
   - Watch progress bar

4. **Wait for Processing**
   - Processing time: 5-10 seconds per sheet
   - Status changes to "Processed"

**Expected Result**:
- All sheets processed successfully
- No errors in status
- Green checkmarks appear

---

### Step 8: View Results

1. **Open Results Tab**
   - Click: `Results` tab

2. **Check Individual Results**
   For each student:
   - Roll Number: Should match filled bubbles
   - Name: Should show entered name
   - Score: Based on answer key comparison
   - Correct answers highlighted in green
   - Wrong answers highlighted in red

3. **Verify Accuracy**
   - Compare detected answers with your filled bubbles
   - Check score calculation

**Expected Result**:
- Roll numbers detected correctly (123456)
- Answers match filled bubbles
- Scores calculated correctly (in this test: 50/50 if you matched answer key)

---

### Step 9: Export Results

1. **Export to Excel**
   - Click: `Export Results` button
   - Choose format: Excel (.xlsx)
   - Save as: `test_results.xlsx`

2. **Open Excel File**
   - Verify all data exported:
     - Roll Number
     - Name
     - Score
     - Individual answers
     - Timestamp

**Expected Result**:
- Excel file opens successfully
- All student data present
- Formatted properly

---

## 🎨 Test Workflow 2: Custom Template Design (Full Test - 30 min)

### Step 1: Open Template Designer

```
Menu Bar → Templates → Template Designer (Ctrl+T)
```

**Expected Result**: Template Designer window opens with 5 tabs

---

### Step 2: Configure Basic Info

**Tab: Basic Info**

1. **Template Details**
   - Template Name: `My Test Template`
   - Author: Your Name
   - Description: `Custom template for manual testing`
   - Category: `custom`

2. **Paper Settings**
   - Paper Size: `A4`
   - Orientation: `Portrait`
   - DPI: `300`

3. **Processing Options**
   - ✅ Enable skew correction
   - ✅ Enable perspective correction
   - Threshold value: `127`

**Expected Result**:
- All fields accept input
- Dropdowns work

---

### Step 3: Configure Header

**Tab: Header**

1. **Institution Info**
   - Institution Name: `Your School/College Name`
   - Exam Title: `Manual Test Examination`
   - Exam Date: Today's date

2. **Instructions**
   ```
   Instructions:
   1. Fill bubbles completely with dark pen
   2. Do not make stray marks
   3. Erase cleanly if you make a mistake
   ```

3. **Options**
   - ✅ Show instructions
   - ✅ Show sheet number
   - ✅ Show template ID

**Expected Result**:
- Text fields accept multi-line input
- Checkboxes toggle

---

### Step 4: Configure Student Info

**Tab: Student Info**

1. **Roll Number**
   - Format: `Bubble Grid`
   - Number of digits: `6`
   - Style: `Circle`

2. **Name Field**
   - ✅ Include name field
   - Field width: `150` mm

**Expected Result**:
- Digit spinner works (1-10 range)
- Style dropdown functional

---

### Step 5: Configure Answer Sections

**Tab: Answer Sections**

1. **Click: "Add Section"**

2. **Section 1 Configuration**
   - Section Name: `Part A`
   - Start Question: `1`
   - End Question: `25`
   - Number of Options: `4` (A, B, C, D)
   - Columns: `2`
   - Color: Choose a color (e.g., light blue)

3. **Click: "Add Section"** again

4. **Section 2 Configuration**
   - Section Name: `Part B`
   - Start Question: `26`
   - End Question: `50`
   - Number of Options: `4`
   - Columns: `2`
   - Color: Choose different color (e.g., light green)

**Expected Result**:
- Sections appear in list
- Can edit/delete sections
- Question ranges don't overlap

---

### Step 6: Configure Advanced Options

**Tab: Advanced**

1. **Bubble Style**
   - Bubble shape: `Circle`
   - Bubble size: `4` mm
   - Spacing: `2` mm

2. **Anchor Marks**
   - ✅ Add anchor marks
   - Position: `Corners`
   - Size: `8` mm

3. **Layout Options**
   - Left margin: `15` mm
   - Right margin: `15` mm
   - Top margin: `20` mm
   - Bottom margin: `20` mm

**Expected Result**:
- All numeric spinners work
- Settings saved

---

### Step 7: Preview Template

1. **Click: "Refresh Preview" button**

2. **Examine Preview**
   - Check header layout
   - Check roll number grid
   - Check answer sections (Part A, Part B)
   - Check anchor marks in corners
   - Check overall appearance

3. **Zoom Controls**
   - Try zoom in/out buttons
   - Try fit to window

**Expected Result**:
- Preview renders correctly
- All elements visible
- Layout looks professional
- Zoom works smoothly

---

### Step 8: Save Template

1. **Click: "Save" button**

2. **Confirm Save**
   - ✅ Add to library
   - Tags: `custom, test, 50q`

3. **Click: OK**

**Expected Result**:
- "Template saved successfully" message
- Template appears in library

---

### Step 9: Generate Sheets from Custom Template

1. **Close Template Designer**

2. **Open Sheet Generator**
   - Menu → Templates → Generate OMR Sheets (Ctrl+G)

3. **Select Your Template**
   - Dropdown: `My Test Template`

4. **Generate**
   - Number of sheets: `3`
   - Output: `custom_test_sheets.pdf`

5. **Click: OK**

**Expected Result**:
- PDF generated successfully
- Custom header visible
- Your institution name appears
- Part A and Part B sections visible

---

### Step 10: Complete Full Cycle

Now follow **Steps 3-9 from Workflow 1** using your custom template:
- Print sheets
- Fill bubbles
- Scan sheets
- Configure exam (50 questions)
- Upload sheets
- Process
- View results
- Export

---

## 🎯 Test Workflow 3: Template Management

### Step 1: Open Template Manager

```
Menu Bar → Templates → Manage Templates
```

**Expected Result**: Template Manager window opens showing all templates

---

### Step 2: Browse Templates

1. **View Template List**
   - Should see 4 templates:
     - Standard 100 Questions (pre-built)
     - Simple 50 Questions (pre-built)
     - Polytechnic 160 Questions (pre-built)
     - My Test Template (your custom one)

2. **Check Details**
   - Click on each template
   - View details panel:
     - Template name
     - Total questions
     - Category
     - Tags
     - Use count
     - Created date

**Expected Result**:
- All templates listed
- Details show correctly
- Use count tracks usage

---

### Step 3: Search Templates

1. **Search by Name**
   - Enter in search box: `Simple`
   - Press Enter

**Expected Result**:
- Only "Simple 50 Questions" appears
- Other templates filtered out

2. **Clear Search**
   - Clear search box
   - All templates reappear

---

### Step 4: Filter by Category

1. **Filter Dropdown**
   - Select: `standard`

**Expected Result**:
- Shows: Standard 100, Simple 50
- Hides: Polytechnic 160, My Test Template

2. **Filter by Custom**
   - Select: `custom`

**Expected Result**:
- Shows only: My Test Template

---

### Step 5: Export Template

1. **Select Template**
   - Click on "My Test Template"

2. **Click: "Export" button**

3. **Save Template**
   - Save as: `my_template_backup.json`
   - Location: Desktop

**Expected Result**:
- JSON file created
- File size: 5-20 KB
- Contains template data

---

### Step 6: Import Template

1. **Click: "Import" button**

2. **Select JSON File**
   - Choose the exported file: `my_template_backup.json`

3. **Import Options**
   - New name: `My Test Template (Imported)`
   - Click: Import

**Expected Result**:
- Template imported successfully
- Appears in list with new name
- 5 templates now in library

---

### Step 7: Delete Template

1. **Select Imported Template**
   - Click: "My Test Template (Imported)"

2. **Click: "Delete" button**

3. **Confirm Deletion**
   - Click: Yes

**Expected Result**:
- Template removed from list
- 4 templates remain
- No errors

---

## 📊 What to Verify During Testing

### ✅ Template Designer Checks

- [ ] All tabs accessible
- [ ] All input fields accept data
- [ ] Preview updates correctly
- [ ] Zoom controls work
- [ ] Save succeeds
- [ ] Template appears in library

### ✅ PDF Generation Checks

- [ ] PDF file created
- [ ] File size reasonable (100-200 KB per sheet)
- [ ] Opens in PDF viewer
- [ ] Print quality good
- [ ] All elements visible:
  - [ ] Header with institution name
  - [ ] Roll number grid
  - [ ] Answer sections
  - [ ] Anchor marks in corners
  - [ ] Sheet number

### ✅ Manual Filling Checks

- [ ] Bubbles easy to fill
- [ ] Adequate size (4-5mm diameter)
- [ ] Good spacing between bubbles
- [ ] Roll number grid clear
- [ ] Instructions readable

### ✅ Scanning Checks

- [ ] Scanned image clear
- [ ] All corners visible
- [ ] File size manageable (< 2 MB)
- [ ] No major skew (< 10 degrees)
- [ ] Good contrast

### ✅ Processing Checks

- [ ] Upload succeeds
- [ ] Processing completes without errors
- [ ] Progress bar updates
- [ ] No crashes
- [ ] Processing time reasonable (< 10 sec per sheet)

### ✅ Results Checks

- [ ] Roll numbers detected correctly
- [ ] Names captured (if filled)
- [ ] Answers match filled bubbles
- [ ] Score calculated correctly
- [ ] Results display clearly
- [ ] Color coding works (green/red)

### ✅ Export Checks

- [ ] Excel file created
- [ ] All data exported
- [ ] Columns formatted properly
- [ ] Can open in Excel/LibreOffice
- [ ] Data integrity maintained

### ✅ Template Management Checks

- [ ] All templates listed
- [ ] Search works
- [ ] Filter works
- [ ] Export creates JSON
- [ ] Import loads JSON
- [ ] Delete removes template
- [ ] Use count increments

---

## 🐛 Common Issues & Solutions

### Issue: PDF doesn't print correctly

**Solution**:
- Check print settings: Scale = 100%
- Try "Actual Size" instead of "Fit to Page"
- Use high-quality print mode

### Issue: Bubbles not detected during scan

**Solution**:
- Fill bubbles more completely
- Use darker pen/pencil
- Ensure good lighting when scanning
- Check image quality (should be sharp)

### Issue: Roll number not detected

**Solution**:
- Fill ALL digits of roll number
- Fill one bubble per digit column
- Ensure bubbles completely filled
- Check for stray marks

### Issue: Skewed scan results in errors

**Solution**:
- Place sheet flat when scanning
- Ensure all 4 corners visible
- Use "skew correction" option in settings
- Re-scan with better alignment

### Issue: Template preview doesn't update

**Solution**:
- Click "Refresh Preview" button explicitly
- Check if all required fields filled
- Close and reopen designer

### Issue: Processing fails or crashes

**Solution**:
- Check image file format (use JPG or PNG)
- Check image size (should be < 5 MB)
- Ensure answer key uploaded
- Check exam configuration matches template

---

## 📸 Screenshots to Take (Optional)

While testing, you may want to capture:

1. Template Designer window (all 5 tabs)
2. Generated PDF (first page)
3. Printed sheet with filled bubbles
4. Scanned image
5. Processing screen
6. Results display
7. Exported Excel file
8. Template Manager window

---

## ✅ Test Completion Checklist

### Workflow 1: Pre-Built Template (Quick)
- [ ] Generated PDF from "Simple 50 Questions"
- [ ] Printed and filled 2-3 sheets
- [ ] Scanned filled sheets
- [ ] Configured exam with answer key
- [ ] Processed sheets successfully
- [ ] Viewed results
- [ ] Exported to Excel
- [ ] Verified data accuracy

### Workflow 2: Custom Template (Full)
- [ ] Designed custom template with 2 sections
- [ ] Previewed template design
- [ ] Saved template to library
- [ ] Generated PDF from custom template
- [ ] Printed and filled sheets
- [ ] Scanned and processed
- [ ] Results accurate

### Workflow 3: Template Management
- [ ] Browsed all templates
- [ ] Searched templates
- [ ] Filtered by category
- [ ] Exported template to JSON
- [ ] Imported template from JSON
- [ ] Deleted imported template

### Overall System
- [ ] No crashes or errors
- [ ] All features functional
- [ ] Performance acceptable
- [ ] Results accurate
- [ ] User interface responsive

---

## 🎉 Testing Complete!

If all checklists pass, the template system is working correctly!

**Expected Total Time**:
- Quick Test (Workflow 1): 10-15 minutes
- Full Test (All Workflows): 30-45 minutes

**Questions?** Refer to:
- `TEMPLATE_SYSTEM_README.md` - Complete API reference
- `TEMPLATE_INTEGRATION_GUIDE.md` - Usage guide
- `WHATS_NEW_TEMPLATES.md` - Feature overview

---

**Good luck with your testing!** 🚀
