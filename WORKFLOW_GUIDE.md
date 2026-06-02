# Complete Workflow Guide - Designer to Scanner

## 🔴 CRITICAL FIX - The Problem You Encountered

**Issue:** You designed a 6-digit roll number OMR, but scanner only detected 4 digits.

**Root Cause:** Designer and Scanner use **different configuration files**:
- Designer saves: `design.json` (EnhancedOMRConfig - for PDF generation)
- Scanner loads: `template.json` (ExamSettings - for detection)

**Solution:** Designer now **automatically creates BOTH files** when you save!

---

## ✅ Correct Workflow (Step by Step)

### Step 1: Design Your OMR Sheet

1. **Open Ultra OMR Designer**
2. **Configure your layout:**
   - Roll Number: Set rows/columns (e.g., 6 rows × 10 columns for 6-digit)
   - Questions: Set total question count
   - Sections, colors, fonts, etc.

3. **Generate Preview** to see your design

4. **(OPTIONAL) Use Visual Region Configurator:**
   - Click "🎯 Visual Region Configurator"
   - Mark roll number grid on the preview
   - Mark name box, roll OCR box if needed
   - Apply configuration
   - **This step captures exact coordinates for detection**

5. **Save Your Design:**
   ```
   Click "💾 Save Design"
   Save as: my_exam_design.json
   ```

   **IMPORTANT:** This now creates **TWO files:**
   - `my_exam_design.json` - Designer config (for re-editing)
   - `my_exam_design_scanner.json` - Scanner template (for scanning)

### Step 2: Generate PDF Sheets

1. Still in Designer, click **"📄 Generate PDF"**
2. Choose number of sheets
3. Save the PDF
4. **Print the PDF sheets** for your exam

### Step 3: Scan Sheets in Scanner

1. **Open Smart Scan OMR Scanner**

2. **Load the SCANNER template** (NOT the design file):
   ```
   Click "📂 Load Template"
   Select: my_exam_design_scanner.json  (with _scanner suffix)
   ```

3. **Verify Configuration:**
   - Check that total questions matches
   - Check that roll number digits matches (e.g., 6 digits)
   - The scanner will now use the correct grid configuration!

4. **Load Images** and scan

5. **Results will be correct!**

---

## 📊 File Types Explained

### Designer Files (`_design.json`)
**Contains:**
- PDF layout settings
- Fonts, colors, margins
- Bubble positions for DRAWING
- Roll grid settings for DRAWING
- Visual appearance

**Used by:**
- Ultra OMR Designer (for editing and PDF generation)

**Format:**
```json
{
  "institution_name": "My School",
  "exam_title": "Final Exam",
  "roll_grid_rows": 6,
  "roll_grid_cols": 10,
  "total_questions": 180,
  "bubble_style": "circled",
  ...
  "detection_coordinates": {
    "roll_grid": {
      "x": 5.2,
      "y": 25.4,
      "rows": 6,
      "cols": 10,
      ...
    }
  }
}
```

### Scanner Templates (`_scanner.json`)
**Contains:**
- Detection coordinates
- Roll number grid configuration (rows, cols)
- Total questions
- Marking scheme
- Answer key

**Used by:**
- Smart Scan OMR Scanner (for detection)

**Format:**
```json
{
  "name": "Final Exam",
  "total_questions": 180,
  "roll_grid_rows": 6,
  "roll_grid_cols": 10,
  "roll_grid_x": 5.2,
  "roll_grid_y": 25.4,
  "roll_grid_width": 48.3,
  "roll_grid_height": 42.5,
  "answer_key": [],
  ...
}
```

---

## 🎯 Visual Region Configurator Workflow

### When to Use:
✅ **Use Visual Configurator if:**
- You have a custom OMR layout
- You want precise detection coordinates
- Roll number grid is in a non-standard position
- You used the designer to create the sheet

❌ **Don't use it if:**
- You're using a standard pre-made template
- Your layout matches defaults

### How to Use:

1. **Design your OMR in Designer first**

2. **Generate Preview** (click "Instant Preview")

3. **Click "🎯 Visual Region Configurator"**

4. **Mark Roll Number Grid:**
   - Click "🔢 Mark Roll Number Grid"
   - Click and drag from top-left to bottom-right of the bubble grid
   - System auto-detects: rows, columns, bubble size, spacing
   - Verify in info panel (should show "6 rows × 10 cols" for 6-digit)

5. **Mark Name Box (optional):**
   - Click "📝 Mark Name Box"
   - Click and drag over the name writing line

6. **Mark Roll OCR Box (optional):**
   - Click "🔖 Mark Roll OCR Box"
   - Click and drag over roll number writing line

7. **Apply Configuration**
   - Detection coordinates are saved to designer config

8. **Save Design**
   - Scanner template (`_scanner.json`) will include these coordinates

---

## 🔧 Troubleshooting

### Problem: Scanner detects wrong number of digits

**Cause:** Scanner template has wrong `roll_grid_rows` or `roll_grid_cols`

**Solution:**
1. Open Designer
2. Load your design file (`_design.json`)
3. Check Roll Number section: verify rows × columns
4. Use Visual Configurator to mark correct area
5. Save Design (creates new `_scanner.json`)
6. In Scanner: Load the NEW `_scanner.json` template

### Problem: "NOT_BUBBLED" even though bubbles are filled

**Cause:** Detection coordinates don't match actual bubble positions

**Solution:**
1. Use Visual Region Configurator
2. Mark the EXACT area where bubbles are printed
3. Save and reload scanner template

### Problem: Wrong coordinates detected

**Cause:** Visual configurator detected wrong grid parameters

**Solution:**
1. Zoom in more in visual configurator
2. Select ONLY the bubble grid (exclude labels)
3. Make sure selection includes ALL rows and columns
4. Try again with tighter selection

---

## 📝 Quick Reference

### Designer Saves:
- `design.json` - Designer config
- `design_scanner.json` - Scanner template ✅ **Load this in scanner!**

### Scanner Loads:
- `design_scanner.json` - Template with detection coordinates

### Visual Configurator:
- Captures coordinates from PDF preview
- Auto-detects grid parameters
- Stores in `detection_coordinates` section
- Exported to scanner template automatically

---

## ✅ Your Specific Case - 6 Digit Roll Number

**What you need to do:**

1. **In Designer:**
   ```
   Roll Number section:
   - Rows: 6
   - Columns: 10
   ```

2. **Save Design:**
   ```
   Saves to: gayatri_neet_scanner.json
   ```

3. **In Scanner:**
   ```
   Load Template: gayatri_neet_scanner.json (with _scanner suffix)
   ```

4. **Verify:**
   - Check template shows "6 rows × 10 columns"
   - Scan a test sheet
   - Should detect all 6 digits now!

---

## 🎓 Advanced: Manual Template Creation

If you have an existing PDF that wasn't created by the designer:

1. Open Designer
2. Set question count to match your PDF
3. Click "Instant Preview" to generate any preview
4. Click "🎯 Visual Region Configurator"
5. Load your existing PDF (click "📂 Load OMR Image")
6. Mark all regions visually
7. Apply and Save
8. Use the `_scanner.json` template in scanner

---

## Summary

**Key Points:**
- ✅ Designer creates **2 files** when you save
- ✅ Always load `_scanner.json` in the scanner
- ✅ Visual Configurator captures detection coordinates
- ✅ Roll grid rows/cols must match your design
- ✅ Scanner template is auto-generated from designer

**For your 6-digit roll number:**
- Designer: Set roll_grid_rows = 6
- Save design
- Scanner: Load `_scanner.json` template
- Should now detect all 6 digits correctly!
