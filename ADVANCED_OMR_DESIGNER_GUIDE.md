# 🎨 Advanced Professional OMR Designer - Complete Guide

## Overview

The **Advanced OMR Designer** is a professional-grade visual tool for creating high-quality OMR sheets that match Addmen standards. This designer was built after analyzing professional 160-question OMR layouts and provides complete control over every aspect of your OMR sheets.

---

## 🌟 Key Features

### ✅ Professional Quality
- **Circled Bubbles**: Just like Addmen OMR sheets (ⓐ ⓑ ⓒ ⓓ)
- **Roll Number Grid**: Configurable bubble grid with circled numbers (0-9)
- **Clean Layout**: Professional borders and spacing
- **High-Resolution**: Print-ready PDF generation

### ✅ Complete Customization
- **Page Setup**: Margins, orientation, paper size
- **Header**: Institution name, fields (Name, Section, Date, Roll No, Invigilator)
- **Roll Grid**: Rows, columns, bubble size, spacing
- **Questions**: Total questions, columns, options per question
- **Style**: Bubble sizes, spacing, border widths, fonts

### ✅ Visual Designer
- **Live Preview**: See changes in real-time
- **Tabbed Interface**: Organized controls for easy access
- **Save/Load Designs**: Reuse your configurations
- **Batch Generation**: Create multiple sheets at once

---

## 🚀 Quick Start

### Option 1: Standalone Designer

```bash
# Launch the advanced designer
py advanced_omr_designer.py
```

### Option 2: From Main Application

```bash
# Launch main scanner app
py scanner_v2.py

# Then: Templates → Advanced OMR Designer
# Or press: Ctrl+Shift+D
```

---

## 📋 Designer Interface

### Left Panel - Controls

The controls are organized into **5 tabs**:

#### **Tab 1: Page Setup**
Configure basic page properties:

| Setting | Default | Range | Description |
|---------|---------|-------|-------------|
| **Orientation** | Portrait | Portrait/Landscape | Page orientation |
| **Left Margin** | 5 mm | 0-50 mm | Space from left edge |
| **Right Margin** | 3 mm | 0-50 mm | Space from right edge |
| **Top Margin** | 25 mm | 0-50 mm | Space from top edge |
| **Bottom Margin** | 8 mm | 0-50 mm | Space from bottom edge |

**Tip**: Keep tight margins (5mm left, 3mm right) for maximum questions per page.

---

#### **Tab 2: Header**
Customize the header section:

| Setting | Default | Description |
|---------|---------|-------------|
| **Institution Name** | "ENTER YOUR INSTITUTE NAME" | Displayed prominently at top |
| **Show Name Field** | ✓ | Include name field |
| **Show Section Field** | ✓ | Include section field |
| **Show Date Field** | ✓ | Include date field |
| **Show Roll Number Field** | ✓ | Include roll number text field |
| **Show Invigilator Signature** | ✓ | Include signature field |

**Example**:
```
Institution: Rise Krishna Sai Polytechnic
Name: _________________ Section: ____ Date: __/__/____
Roll No: ____________ Invigilator Signature: ___________
```

---

#### **Tab 3: Roll Number**
Configure the roll number bubble grid:

| Setting | Default | Range | Description |
|---------|---------|-------|-------------|
| **Grid Rows** | 6 | 1-10 | Number of digit positions |
| **Grid Columns** | 10 | 1-20 | Numbers per digit (0-9) |
| **Bubble Size** | 2.5 mm | 1-10 mm | Radius of each bubble |
| **Bubble Spacing** | 4 mm | 2-20 mm | Space between bubbles |

**Standard Layout** (6 digits):
```
⓪①②③④⑤⑥⑦⑧⑨
⓪①②③④⑤⑥⑦⑧⑨
⓪①②③④⑤⑥⑦⑧⑨
⓪①②③④⑤⑥⑦⑧⑨
⓪①②③④⑤⑥⑦⑧⑨
⓪①②③④⑤⑥⑦⑧⑨
```

---

#### **Tab 4: Questions**
Configure the questions layout:

| Setting | Default | Range | Description |
|---------|---------|-------|-------------|
| **Total Questions** | 160 | 1-300 | Number of questions |
| **Number of Columns** | 4 | 1-6 | Question columns |
| **Options per Question** | 4 | 2-6 | Options (A, B, C, D, E, F) |

**Auto-Calculated**: Questions per column = Total Questions ÷ Number of Columns

**Examples**:
- **160 questions, 4 columns** → 40 questions per column
- **100 questions, 4 columns** → 25 questions per column
- **50 questions, 2 columns** → 25 questions per column

---

#### **Tab 5: Style & Spacing**
Fine-tune the visual appearance:

| Setting | Default | Range | Description |
|---------|---------|-------|-------------|
| **Answer Bubble Radius** | 2.5 mm | 1-10 mm | Size of answer bubbles |
| **Horizontal Spacing** | 6 mm | 2-20 mm | Space between options |
| **Vertical Spacing** | 5.5 mm | 2-20 mm | Space between questions |
| **Border Width** | 2 pt | 0.5-5 pt | Thickness of main border |

**Spacing Example**:
```
1. ⓐ ⓑ ⓒ ⓓ   ← Horizontal: 6mm between bubbles
   ↕ 5.5mm    ← Vertical spacing
2. ⓐ ⓑ ⓒ ⓓ
```

---

### Right Panel - Live Preview

- **Preview Area**: Shows how your OMR sheet will look
- **Scrollable**: Can zoom and scroll to see details
- **Real-time**: Updates when you click "Refresh Preview"

---

## 🎯 Common Use Cases

### Use Case 1: Standard 160-Question Polytechnic Exam

**Settings**:
```
Institution: Your Polytechnic Name
Total Questions: 160
Columns: 4
Options: 4 (A, B, C, D)
Roll Grid: 6 rows × 10 cols
```

**Result**: Professional 160-question sheet with Physics, Chemistry, Maths sections

---

### Use Case 2: Quick 50-Question Quiz

**Settings**:
```
Institution: Your School Name
Total Questions: 50
Columns: 2
Options: 4
Roll Grid: 4 rows × 10 cols
```

**Result**: Compact 2-column quiz sheet

---

### Use Case 3: Entrance Exam with 200 Questions

**Settings**:
```
Institution: Entrance Exam Board
Total Questions: 200
Columns: 4
Options: 4
Roll Grid: 8 rows × 10 cols
```

**Result**: Large exam sheet with 50 questions per column

---

### Use Case 4: 6-Option Medical Exam

**Settings**:
```
Institution: Medical College
Total Questions: 120
Columns: 3
Options: 6 (A, B, C, D, E, F)
```

**Result**: Medical exam format with 6 options per question

---

## 🔧 Step-by-Step Workflow

### **Step 1: Launch Designer**

```bash
py advanced_omr_designer.py
```

**Expected**: Designer window opens with default 160-question layout

---

### **Step 2: Customize Page Setup**

1. Go to **"Page Setup"** tab
2. Adjust margins if needed:
   - **Tight margins** (5mm, 3mm): Maximum questions
   - **Wide margins** (15mm, 15mm): More white space

3. Set orientation:
   - **Portrait**: Standard exams
   - **Landscape**: Wide formats

---

### **Step 3: Configure Header**

1. Go to **"Header"** tab
2. Enter your **Institution Name**
3. Check/uncheck fields as needed:
   - ✓ Name Field (for students to write name)
   - ✓ Section Field (class/section)
   - ✓ Date Field (exam date)
   - ✓ Roll Number Field (text field for manual entry)
   - ✓ Invigilator Signature

---

### **Step 4: Setup Roll Number Grid**

1. Go to **"Roll Number"** tab
2. Set **Grid Rows** (number of digits):
   - **4 rows**: 4-digit roll numbers (0001-9999)
   - **6 rows**: 6-digit roll numbers (000001-999999)
   - **8 rows**: 8-digit roll numbers

3. Keep **Grid Columns** at **10** (digits 0-9)
4. Adjust **Bubble Size** (2.5mm recommended)
5. Set **Spacing** (4mm recommended)

---

### **Step 5: Configure Questions**

1. Go to **"Questions"** tab
2. Set **Total Questions**:
   - **50**: Short quiz
   - **100**: Standard exam
   - **160**: Polytechnic format
   - **200+**: Entrance exams

3. Choose **Number of Columns**:
   - **2 columns**: 50-75 questions
   - **4 columns**: 100-200 questions

4. Set **Options per Question**:
   - **4**: Standard (A, B, C, D)
   - **5**: With 'E' option
   - **6**: Medical/Advanced (A-F)

---

### **Step 6: Adjust Style**

1. Go to **"Style & Spacing"** tab
2. Fine-tune bubble sizes:
   - **2.5mm**: Standard, clear scanning
   - **3.0mm**: Larger, easier to fill
   - **2.0mm**: Compact, more questions

3. Adjust spacing:
   - **Horizontal**: 6mm recommended
   - **Vertical**: 5.5mm recommended

4. Set **Border Width**: 2pt for professional look

---

### **Step 7: Preview Your Design**

1. Click **"Refresh Preview"** button
2. Wait 2-3 seconds
3. Review the preview:
   - ✓ Check bubble sizes
   - ✓ Verify spacing
   - ✓ Confirm layout
   - ✓ Review header

4. Make adjustments if needed
5. Click **"Refresh Preview"** again

---

### **Step 8: Generate PDF**

1. Click **"Generate PDF"** button
2. Choose save location:
   ```
   Example: C:\Users\YourName\Desktop\omr_sheets.pdf
   ```

3. Enter **Number of Sheets**:
   ```
   Example: 50 sheets for 50 students
   ```

4. Click **OK**
5. Wait for generation (5-10 seconds)
6. Success message appears!

---

### **Step 9: Print Sheets**

1. Open the generated PDF
2. **Print Settings**:
   - **Scale**: 100% (DO NOT scale to fit)
   - **Quality**: High or Best
   - **Paper**: A4
   - **Orientation**: Portrait

3. Print test sheet first
4. Verify:
   - Bubbles are clear
   - Text is readable
   - No distortion
   - Proper alignment

5. Print remaining sheets

---

### **Step 10: Save Your Design** (Optional)

1. Click **"Save Design"** button
2. Save as: `my_160q_design.json`
3. Reuse later with **"Load Design"**

---

## 💾 Saving and Loading Designs

### Save Design

**When to Save**:
- After perfecting your layout
- Before generating sheets
- To reuse for future exams

**How to Save**:
1. Click **"Save Design"**
2. Enter filename: `entrance_exam_design.json`
3. Location: `C:\OMR_Designs\`

**What's Saved**:
- All settings from all tabs
- Institution name
- Question configuration
- Spacing values
- Everything!

---

### Load Design

**When to Load**:
- Starting a new exam with same format
- Switching between exam types
- Collaborating with colleagues

**How to Load**:
1. Click **"Load Design"**
2. Select: `entrance_exam_design.json`
3. All settings restored automatically
4. Click **"Refresh Preview"** to see

---

## 📐 Design Tips & Best Practices

### ✅ For Scanning Accuracy

1. **Bubble Size**: Keep at 2.5-3.0mm
   - Too small: Hard to scan
   - Too large: Takes more space

2. **Spacing**: Maintain consistent spacing
   - Horizontal: 6mm minimum
   - Vertical: 5.5mm minimum

3. **Borders**: Use 2pt borders
   - Clear boundaries
   - Professional appearance

4. **Roll Grid**: Always use bubble grid
   - More accurate than text fields
   - Automatic detection

---

### ✅ For Print Quality

1. **Margins**: Keep reasonable margins
   - Left/Right: 5mm minimum
   - Top/Bottom: 8mm minimum

2. **Resolution**: Always use 300 DPI
   - Built-in to generator
   - Print-ready quality

3. **Paper**: Use good quality paper
   - 80 GSM minimum
   - White/cream color
   - Smooth surface

---

### ✅ For Student Experience

1. **Clear Instructions**: Always include
2. **Adequate Space**: Don't overcrowd
3. **Readable Fonts**: Default sizes work well
4. **Section Labels**: Use if multiple sections

---

## 🎓 Example Configurations

### Configuration 1: Rise Polytechnic Standard

```json
{
  "institution_name": "Rise Krishna Sai Polytechnic",
  "total_questions": 160,
  "num_columns": 4,
  "questions_per_column": 40,
  "options_per_question": 4,
  "roll_grid_rows": 6,
  "roll_grid_cols": 10,
  "answer_bubble_radius": 2.5,
  "bubble_spacing_h": 6.0,
  "bubble_spacing_v": 5.5
}
```

**Use For**: Polytechnic entrance exams, PCM sections

---

### Configuration 2: School Quiz

```json
{
  "institution_name": "ABC High School",
  "total_questions": 50,
  "num_columns": 2,
  "questions_per_column": 25,
  "options_per_question": 4,
  "roll_grid_rows": 4,
  "roll_grid_cols": 10,
  "answer_bubble_radius": 3.0,
  "bubble_spacing_h": 7.0,
  "bubble_spacing_v": 6.0
}
```

**Use For**: Weekly quizzes, short tests

---

### Configuration 3: Medical Entrance

```json
{
  "institution_name": "Medical Entrance Board",
  "total_questions": 180,
  "num_columns": 4,
  "questions_per_column": 45,
  "options_per_question": 4,
  "roll_grid_rows": 8,
  "roll_grid_cols": 10,
  "answer_bubble_radius": 2.5,
  "bubble_spacing_h": 6.0,
  "bubble_spacing_v": 5.5
}
```

**Use For**: NEET, other medical exams

---

## 🐛 Troubleshooting

### Issue: Preview doesn't update

**Solutions**:
1. Click **"Refresh Preview"** button explicitly
2. Wait 2-3 seconds
3. Check for error messages
4. Try reducing number of questions

---

### Issue: PDF generation fails

**Solutions**:
1. Check ReportLab installed: `py -m pip install reportlab`
2. Verify save location is writable
3. Close PDF if already open
4. Try different filename

---

### Issue: Bubbles too small/large

**Solutions**:
1. Go to **"Style & Spacing"** tab
2. Adjust **Answer Bubble Radius**:
   - Increase to 3.0mm for larger
   - Decrease to 2.0mm for smaller
3. Click **"Refresh Preview"**

---

### Issue: Questions don't fit

**Solutions**:
1. Reduce **Vertical Spacing** (5.0mm)
2. Reduce **Top/Bottom Margins** (20mm top, 5mm bottom)
3. Increase **Number of Columns**
4. Reduce bubble sizes slightly

---

### Issue: Roll number grid unclear

**Solutions**:
1. Increase **Roll Bubble Size** (3.0mm)
2. Increase **Bubble Spacing** (5.0mm)
3. Reduce number of rows if needed
4. Test print and verify

---

## 📞 Getting Help

### Quick Reference
- **Keyboard Shortcuts**: None yet (coming soon)
- **Default File Location**: Current directory
- **Temp Files**: `temp_preview.pdf` (auto-deleted)

### Documentation
- This guide: `ADVANCED_OMR_DESIGNER_GUIDE.md`
- Integration: `TEMPLATE_INTEGRATION_GUIDE.md`
- Main README: `TEMPLATE_SYSTEM_README.md`

---

## 🎉 Success Checklist

Before using your OMR sheets, verify:

- [ ] Preview looks professional
- [ ] Institution name is correct
- [ ] Roll number grid is clear
- [ ] Questions are numbered correctly
- [ ] Bubbles are properly sized
- [ ] Spacing is adequate
- [ ] All header fields present
- [ ] PDF generated successfully
- [ ] Test print looks good
- [ ] Sample scan works correctly

---

## 📊 Comparison with Reference

### Reference (160 BITS OMR):
✓ Circled bubbles (ⓐ ⓑ ⓒ ⓓ)
✓ Roll number bubble grid
✓ 160 questions in 4 columns
✓ Professional header
✓ Tight margins
✓ Clean borders

### Our Designer:
✓ **Matches all reference features**
✓ **Plus**: Full customization
✓ **Plus**: Save/load designs
✓ **Plus**: Live preview
✓ **Plus**: Batch generation
✓ **Plus**: Visual interface

---

## 🚀 Next Steps

1. **Try the Designer**:
   ```bash
   py advanced_omr_designer.py
   ```

2. **Generate Test Sheets**:
   - Create 5 test sheets
   - Print one
   - Fill manually
   - Scan and verify

3. **Create Your Templates**:
   - Design for each exam type
   - Save configurations
   - Share with colleagues

4. **Integrate with Scanner**:
   - Use with main app
   - Process filled sheets
   - Export results

---

**Ready to create professional OMR sheets!** 🎨📄

**Version**: 1.0
**Date**: October 2025
**Status**: Production Ready ✅
