
# User Guide: Phase 2 & 3 Features
## Advanced Question Types & Quality Validation

**Version:** 1.0
**Date:** October 17, 2025
**For:** OMR Scanner Application Users

---

## Table of Contents

1. [Introduction](#introduction)
2. [Phase 2: Advanced Question Types](#phase-2-advanced-question-types)
   - [Overview](#overview-of-question-types)
   - [Step-by-Step Usage](#using-advanced-question-types)
   - [Creating Different Question Types](#creating-different-question-types)
   - [Examples](#examples)
3. [Phase 3: Quality Validation](#phase-3-quality-validation)
   - [Overview](#overview-of-quality-validation)
   - [Using Quality Validation](#using-quality-validation)
   - [Understanding Error Messages](#understanding-error-messages)
4. [Troubleshooting](#troubleshooting)
5. [FAQ](#frequently-asked-questions)

---

## Introduction

This guide explains how to use the new **Advanced Question Types** (Phase 2) and **Quality Validation** (Phase 3) features in your OMR Scanner application. These features transform the scanner into an industrial-grade system capable of handling complex exam formats and ensuring high-quality results.

### What's New?

**Phase 2 Features:**
- Support for 5 different question types beyond standard MCQ
- Matrix matching questions (A→P, B→Q style)
- True/False statement grids
- Numerical answer grids (multi-digit numbers)
- Alphanumeric grids (mixed letters and numbers)

**Phase 3 Features:**
- Pre-scan quality validation
- 11 types of error detection
- Image quality checks (tilt, brightness, contrast, resolution)
- Detailed quality reports
- Index point validation

---

## Phase 2: Advanced Question Types

### Overview of Question Types

The scanner now supports **5 question block types**:

#### 1. **GENERAL (Standard MCQ)**
Traditional multiple-choice questions with options A, B, C, D.

**Example:**
```
1. What is 2+2?
   ⃝ A  ⃝ B  ⃝ C  ⃝ D
```

**Use Case:** Standard objective tests, entrance exams

---

#### 2. **NUMERICAL (Number Grid)**
Multi-digit numerical answers where students fill bubbles for each digit.

**Example:**
```
Answer: [0-9] [0-9] [0-9] [0-9]
Student bubbles: 1234
```

**Use Case:** Physics/Chemistry calculations, mathematics problems

**Configuration Options:**
- Number of digits (1-10)
- Allow decimal point (Yes/No)
- Tolerance (±0, ±1, ±2, etc.)

---

#### 3. **ALPHANUMERIC (Mixed Grid)**
Combination of letters and numbers, useful for codes or short answers.

**Example:**
```
Code: [A-Z,0-9] [A-Z,0-9] [A-Z,0-9] [A-Z,0-9]
Student bubbles: A1B2
```

**Use Case:** Student IDs, course codes, laboratory results

**Configuration Options:**
- Number of positions (1-10)
- Custom character set (default: A-Z, 0-9)

---

#### 4. **Y-MATRIX (True/False Grid)**
Multiple statements with True/False choice for each.

**Example:**
```
Statement 1: Water boils at 100°C    ⃝ True  ⃝ False
Statement 2: Earth is flat           ⃝ True  ⃝ False
Statement 3: 2+2=4                   ⃝ True  ⃝ False
Statement 4: Sun rises in west       ⃝ True  ⃝ False
```

**Use Case:** Science assertions, fact checking, comprehension tests

**Configuration Options:**
- Number of statements (1-20)
- Custom labels (default: True, False; can be Yes/No, Correct/Incorrect, etc.)

---

#### 5. **X-MATRIX (Matching Grid)**
Match items from Column A with items from Column B.

**Example:**
```
Match the scientists with their discoveries:
A. Newton     →  ⃝ P. Gravity  ⃝ Q. Evolution  ⃝ R. Relativity  ⃝ S. DNA
B. Darwin     →  ⃝ P           ⃝ Q            ⃝ R             ⃝ S
C. Einstein   →  ⃝ P           ⃝ Q            ⃝ R             ⃝ S
D. Watson     →  ⃝ P           ⃝ Q            ⃝ R             ⃝ S
```

**Use Case:** Matching exercises, comprehension tests, vocabulary

**Configuration Options:**
- Number of rows (1-10)
- Number of options per row (1-10)
- Scoring mode:
  - **"all"**: All matches must be correct (all-or-nothing)
  - **"each"**: Partial credit for individual correct matches

---

### Using Advanced Question Types

#### Step 1: Enable Advanced Question Blocks

1. **Open the OMR Designer**
   ```
   Run: enhanced_omr_designer.py
   OR: From scanner → Tools → OMR Designer
   ```

2. **Navigate to Question Blocks Tab**
   - Look for the "Question Blocks" tab (between "Sections" and "Bubbles")
   - Click on it

3. **Enable Advanced Blocks**
   - Check the box: ☑ "Enable Advanced Question Blocks"
   - Read the warning: "When enabled, legacy question detection is disabled"

   **⚠️ Important:** Once enabled, you MUST define question blocks covering ALL questions. The old detection system will be bypassed.

---

#### Step 2: Create Your First Question Block

**Method 1: Auto-Create Default Block (Recommended for Beginners)**

1. Click the **"Auto-Create Default Block"** button
2. Confirm the dialog: "Create a default GENERAL (MCQ) block..."
3. A block will be created covering questions 1-160 (or your total)

**Method 2: Manual Creation (For Custom Layouts)**

1. Click the **"Add Block"** button
2. The **Question Block Editor** dialog opens

---

#### Step 3: Configure Your Question Block

The Question Block Editor has 4 sections:

##### **Section 1: Block Type**
Select the type of questions in this block:
- GENERAL (A/B/C/D)
- NUMERICAL (0-9 grids)
- ALPHANUMERIC (A-Z, 0-9 grids)
- Y-MATRIX (True/False)
- X-MATRIX (Matching)

##### **Section 2: Question Range**
Define which questions this block covers:
- **Start Question:** First question number (e.g., 1)
- **End Question:** Last question number (e.g., 40)
- **Count:** Auto-calculated (e.g., "40 questions")

**Example:**
```
Start Question: 1
End Question: 40
Count: 40 questions
```

##### **Section 3: Position on Sheet**
Define where this block appears on the OMR sheet (in millimeters):
- **X (from left):** Horizontal position (e.g., 10.0 mm)
- **Y (from top):** Vertical position (e.g., 60.0 mm)
- **Width:** Block width (e.g., 190.0 mm)
- **Height:** Block height (e.g., 230.0 mm)

**💡 Tip:** Use A4 sheet dimensions as reference:
- Paper width: 210 mm
- Paper height: 297 mm

##### **Section 4: Configuration**
This panel changes based on the selected block type.

---

### Creating Different Question Types

#### Example 1: Standard MCQ Block (GENERAL)

**Scenario:** Questions 1-40 are standard multiple choice.

**Steps:**
1. Click "Add Block"
2. **Block Type:** Select "GENERAL"
3. **Question Range:**
   - Start: 1
   - End: 40
4. **Position:**
   - X: 10 mm
   - Y: 60 mm
   - Width: 90 mm
   - Height: 230 mm
5. **Configuration:**
   - Options per Question: 4 (A, B, C, D)
6. Click "Save"

**Result:** Questions 1-40 will be detected as standard MCQ.

---

#### Example 2: Physics Numerical Questions (NUMERICAL)

**Scenario:** Questions 41-50 require 4-digit numerical answers with ±1 tolerance.

**Steps:**
1. Click "Add Block"
2. **Block Type:** Select "NUMERICAL"
3. **Question Range:**
   - Start: 41
   - End: 50
4. **Position:**
   - X: 110 mm
   - Y: 60 mm
   - Width: 90 mm
   - Height: 100 mm
5. **Configuration:**
   - Number of Digits: 4
   - ☑ Allow Decimal: Checked (if needed)
   - Tolerance: 1 (accepts answer ±1)
6. Click "Save"

**Example Answer:**
```
Correct Answer: 1234
Accepted: 1233, 1234, 1235 (with tolerance ±1)
Rejected: 1236, 1232 (outside tolerance)
```

---

#### Example 3: Chemistry Lab Codes (ALPHANUMERIC)

**Scenario:** Questions 51-55 require 4-character alphanumeric codes (e.g., A1B2).

**Steps:**
1. Click "Add Block"
2. **Block Type:** Select "ALPHANUMERIC"
3. **Question Range:**
   - Start: 51
   - End: 55
4. **Position:**
   - X: 10 mm
   - Y: 200 mm
   - Width: 80 mm
   - Height: 50 mm
5. **Configuration:**
   - Number of Positions: 4
   - Character Set: `ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789`
6. Click "Save"

**💡 Tip:** Customize character set for specific needs:
- Only letters: `ABCDEFGHIJKLMNOPQRSTUVWXYZ`
- Only numbers: `0123456789`
- Specific codes: `ABCD1234`

---

#### Example 4: Biology True/False Statements (Y-MATRIX)

**Scenario:** Question 56 has 5 True/False statements.

**Steps:**
1. Click "Add Block"
2. **Block Type:** Select "Y-MATRIX"
3. **Question Range:**
   - Start: 56
   - End: 56 (single question with multiple statements)
4. **Position:**
   - X: 110 mm
   - Y: 200 mm
   - Width: 90 mm
   - Height: 50 mm
5. **Configuration:**
   - Number of Statements: 5
   - Labels: `True,False`
6. Click "Save"

**Alternative Labels:**
- Yes/No: `Yes,No`
- Correct/Incorrect: `Correct,Incorrect`
- Agree/Disagree: `Agree,Disagree`

**Answer Format:** Student answer recorded as: `T,F,T,T,F`

---

#### Example 5: English Vocabulary Matching (X-MATRIX)

**Scenario:** Question 57 matches 4 words with 4 definitions.

**Steps:**
1. Click "Add Block"
2. **Block Type:** Select "X-MATRIX"
3. **Question Range:**
   - Start: 57
   - End: 57
4. **Position:**
   - X: 10 mm
   - Y: 260 mm
   - Width: 190 mm
   - Height: 30 mm
5. **Configuration:**
   - Number of Rows: 4 (A, B, C, D)
   - Number of Options: 4 (P, Q, R, S)
   - Scoring Mode: `all` (all matches must be correct)
6. Click "Save"

**Scoring Modes Explained:**
- **"all"**: Student must match all correctly to get marks (strict)
  - Correct: A→P, B→Q, C→R, D→S ✓ Full marks
  - Incorrect: A→P, B→R, C→Q, D→S ✗ Zero marks

- **"each"**: Partial credit for each correct match (lenient)
  - A→P ✓, B→R ✗, C→Q ✗, D→S ✓ → 2/4 marks

**Answer Format:** Student answer recorded as: `A:P,B:Q,C:R,D:S`

---

### Step 4: Validate Your Blocks

After creating all blocks, validate them:

1. Click **"Validate Blocks"** button
2. The system checks for:
   - **Overlaps:** Same question in multiple blocks
   - **Gaps:** Missing questions not covered by any block
   - **Invalid Ranges:** Start > End

**Example Validation Results:**

**✓ Success:**
```
All 160 questions are covered with no overlaps!
```

**✗ Overlap Error:**
```
Overlaps Found:
Block 2 overlaps with previous blocks at questions: [38, 39, 40]
```

**✗ Gap Error:**
```
Missing Questions: [41, 42, 43, 44, 45]
```

**How to Fix:**
- Edit blocks to remove overlaps
- Add new blocks to cover gaps
- Adjust question ranges

---

### Step 5: Generate PDF and Test

1. **Generate PDF:**
   - Go to "Page" tab
   - Click "Generate PDF"
   - Save the template

2. **Print and Test:**
   - Print the generated OMR sheet
   - Fill it manually or with sample data
   - Scan the sheet

3. **Process in Scanner:**
   - Load the scanned image in scanner
   - The system will automatically use advanced detection
   - Results will show question type in output

---

### Complete Example: Mixed Question Types

**Scenario:** JEE-style exam with 90 questions

**Block Configuration:**

| Block | Type         | Questions | Description                  |
|-------|--------------|-----------|------------------------------|
| 1     | GENERAL      | 1-30      | Physics MCQ (A/B/C/D)        |
| 2     | NUMERICAL    | 31-40     | Physics Calculations (4 digits) |
| 3     | GENERAL      | 41-70     | Chemistry MCQ (A/B/C/D)      |
| 4     | NUMERICAL    | 71-80     | Chemistry Calculations       |
| 5     | GENERAL      | 81-85     | Mathematics MCQ              |
| 6     | ALPHANUMERIC | 86-90     | Student Response Codes       |

**Steps:**
1. Enable Advanced Blocks
2. Create 6 blocks as per table above
3. Adjust positions to fit A4 sheet
4. Validate (should show "All 90 questions covered!")
5. Generate PDF
6. Use for exam

---

## Phase 3: Quality Validation

### Overview of Quality Validation

Quality validation ensures that scanned OMR sheets meet minimum quality standards before processing. This prevents errors and improves accuracy.

### Validation Checks Performed

The system performs **7 comprehensive checks**:

1. **Index Point Detection**
   - Checks for 4 corner alignment marks
   - Ensures proper sheet orientation

2. **Image Tilt**
   - Measures rotation angle
   - Warns if tilt > 5 degrees

3. **Brightness**
   - Checks if image is too dark or too bright
   - Optimal range: 50-220 (on 0-255 scale)

4. **Contrast**
   - Measures contrast quality
   - Minimum: 30 (standard deviation)

5. **Resolution**
   - Estimates scan DPI
   - Minimum: 200 DPI

6. **Dirt/Stray Marks**
   - Detects excessive marks (dirt, smudges)
   - Threshold: Max 5% of sheet

7. **Overall Quality Score**
   - Combines all checks
   - Score: 0.0 (worst) to 1.0 (perfect)

---

### Using Quality Validation

#### Method 1: Programmatic Usage (For Developers)

```python
from quality_validator import QualityValidator
import cv2

# Load OMR sheet image
image = cv2.imread("scanned_sheet.jpg")

# Create validator
validator = QualityValidator()

# Validate
report = validator.validate_sheet(image, check_index_points=True)

# Check results
if report.is_valid:
    print(f"✓ Sheet is valid (Score: {report.overall_score:.2f})")
    # Proceed with OMR processing
    process_omr_sheet(image)
else:
    print(f"✗ Sheet has {len(report.get_critical_issues())} critical issues:")
    for issue in report.get_critical_issues():
        print(f"  - {issue.message}")
    # Reject or re-scan
```

---

#### Method 2: Batch Validation (For Multiple Sheets)

```python
from quality_validator import QualityValidator
import cv2
from pathlib import Path

# Load all images
image_folder = Path("scanned_sheets/")
images = [cv2.imread(str(img)) for img in image_folder.glob("*.jpg")]

# Create validator
validator = QualityValidator()

# Validate all
valid_sheets = []
invalid_sheets = []

for i, image in enumerate(images):
    report = validator.validate_sheet(image)

    if report.is_valid:
        valid_sheets.append((i, image, report))
    else:
        invalid_sheets.append((i, image, report))

# Process only valid sheets
print(f"Valid: {len(valid_sheets)}, Invalid: {len(invalid_sheets)}")

for i, image, report in valid_sheets:
    process_omr_sheet(image)

# Generate error report for invalid sheets
generate_error_report(invalid_sheets)
```

---

#### Method 3: Custom Thresholds (For Specific Scanners)

```python
from quality_validator import QualityValidator

# Custom configuration for high-quality scanner
config = {
    'min_index_points': 4,      # Require all 4 corners (strict)
    'max_tilt_degrees': 3.0,    # Stricter tilt threshold
    'min_brightness': 60,       # Higher brightness minimum
    'max_brightness': 210,
    'min_contrast': 40,         # Higher contrast requirement
    'min_resolution_dpi': 300,  # High-quality scans only
    'max_dirt_ratio': 0.03      # Less tolerance for dirt (3%)
}

validator = QualityValidator(config)
report = validator.validate_sheet(image)
```

---

### Understanding Error Messages

#### Error Type 1: Unreadable Sheet

**Message:** `"Unreadable Sheet! Index points missing"`

**Severity:** 🔴 Critical

**Meaning:** The 4 corner alignment marks (index points) are not visible.

**Causes:**
- Sheet not properly scanned
- Corners cut off
- Index marks not printed clearly
- Wrong paper size

**Solution:**
1. Re-scan the sheet ensuring all corners are visible
2. Check sheet was printed correctly
3. Use proper paper size (A4)
4. Ensure scanner captures entire sheet

---

#### Error Type 2: Invalid Index

**Message:** `"Invalid Index! Improper scanning"`

**Severity:** 🔴 Critical

**Meaning:** Index points detected but not in correct positions.

**Causes:**
- Sheet placed at wrong angle
- Sheet folded or crumpled
- Multiple sheets scanned together

**Solution:**
1. Place sheet flat on scanner
2. Align with scanner edges
3. Scan one sheet at a time

---

#### Error Type 3: Blank Roll Number

**Message:** `"Blank or Zero Candidates ID!"`

**Severity:** 🔴 Critical

**Meaning:** Student did not fill roll number grid.

**Causes:**
- Student forgot to bubble roll number
- Roll number grid not detected (poor scan quality)

**Solution:**
1. Manually enter roll number
2. Request student to re-fill sheet
3. Check roll number grid area is clear and visible

---

#### Error Type 4: Invalid Test ID

**Message:** `"Invalid Test ID! Test ID mismatch"`

**Severity:** 🔴 Critical

**Meaning:** Test ID on sheet doesn't match expected test.

**Causes:**
- Wrong sheet for this test
- Student filled wrong test ID
- Test ID detection error

**Solution:**
1. Verify this is correct test sheet
2. Check test ID field on sheet
3. Re-scan if detection error suspected

---

#### Error Type 5: Skewed Image

**Message:** `"Image tilted by 7.5° (max: 5.0°)"`

**Severity:** ⚠️ Warning

**Meaning:** Sheet was scanned at an angle.

**Causes:**
- Sheet not aligned properly in scanner
- Automatic sheet feeder misalignment

**Solution:**
1. Re-scan with proper alignment
2. Or: Process anyway (warning only, may still work)

---

#### Error Type 6: Low Quality

**Message:** `"Image too dark (brightness: 35.2, min: 50)"`

**Severity:** ⚠️ Warning

**Meaning:** Scan is too dark/bright.

**Causes:**
- Scanner brightness settings incorrect
- Poor paper quality
- Dark photocopy

**Solution:**
1. Adjust scanner brightness settings
2. Use original sheet if possible
3. Improve lighting conditions

---

#### Error Type 7: Low Contrast

**Message:** `"Low contrast image (contrast: 22.1, min: 30)"`

**Severity:** ⚠️ Warning

**Meaning:** Bubbles may not be distinguishable from background.

**Causes:**
- Faded print
- Light photocopy
- Poor toner quality

**Solution:**
1. Use original printouts
2. Increase printer toner/ink
3. Adjust scanner contrast

---

#### Error Type 8: Low Resolution

**Message:** `"Low resolution (estimated: 150 DPI, min: 200 DPI)"`

**Severity:** ⚠️ Warning

**Meaning:** Scan resolution too low for accurate detection.

**Causes:**
- Scanner resolution set too low
- Image compressed/resized

**Solution:**
1. Set scanner to 200 DPI or higher
2. Don't resize images after scanning
3. Use "High Quality" scan mode

---

#### Error Type 9: Dirt Detected

**Message:** `"Possible dirt detected (7.2% marked pixels)"`

**Severity:** ℹ️ Info

**Meaning:** Excessive stray marks detected on sheet.

**Causes:**
- Dirty sheet
- Smudges or fingerprints
- Erasure marks
- Stray pen marks

**Solution:**
1. Clean sheet if possible
2. Use fresh copy
3. Instruct students to avoid stray marks
4. Process anyway if other checks pass

---

### Quality Report Format

**Example: Valid Sheet**
```
✓ Sheet valid (Score: 0.95, 1 warnings)

Details:
- Index Points: ✓ 4 corners visible
- Image Tilt: ✓ 1.2° (excellent)
- Brightness: ✓ 145 (good)
- Contrast: ⚠️ 28 (slightly low)
- Resolution: ✓ 300 DPI (excellent)
- Dirt: ✓ 1.2% (clean)

Overall Score: 0.95/1.00
Status: VALID - Proceed with processing
```

**Example: Invalid Sheet**
```
✗ Sheet invalid (2 critical issues, 3 warnings)

Critical Issues:
🔴 Unreadable Sheet! Only 2 index points found (need 3)
🔴 Blank or Zero Candidates ID!

Warnings:
⚠️ Image tilted by 6.5° (max: 5.0°)
⚠️ Low contrast image (contrast: 25.3, min: 30)
⚠️ Possible dirt detected (6.2% marked pixels)

Overall Score: 0.30/1.00
Status: INVALID - Cannot process
Action Required: Re-scan sheet properly
```

---

### Integration with Scanner Application

**Current Status:** Quality validation module is implemented but not yet integrated into the main scanner UI.

**Planned Integration:**

**Step 1: Pre-Scan Validation**
```
Load Images → Quality Check → Show Report → Process Valid Sheets
                    ↓
                Reject Invalid
```

**Step 2: Quality Report Dialog**
```
┌─────────────────────────────────────┐
│  Quality Validation Report          │
├─────────────────────────────────────┤
│  Scanned: 100 sheets                │
│  Valid: 95 sheets                   │
│  Invalid: 5 sheets                  │
│                                     │
│  Invalid Sheets:                    │
│  ☐ Sheet 003: Index points missing │
│  ☐ Sheet 017: Blank roll number    │
│  ☐ Sheet 045: Too dark              │
│  ☐ Sheet 078: Skewed image          │
│  ☐ Sheet 092: Test ID mismatch      │
│                                     │
│  [View Details] [Re-scan] [Continue]│
└─────────────────────────────────────┘
```

**Step 3: Manual Override**
Users can choose to:
- Re-scan invalid sheets
- Process anyway (with warning)
- Skip invalid sheets
- Export error report

---

## Troubleshooting

### Problem 1: "Question Blocks tab not visible"

**Solution:**
- Ensure you're using the latest version of enhanced_omr_designer.py
- Restart the application
- Check if Phase 2 is properly installed

---

### Problem 2: "Validation shows gaps/overlaps but I covered all questions"

**Solution:**
- Click on each block to verify question ranges
- Check for typos (e.g., 1-40 instead of 1-39)
- Ensure no block has Start > End
- Use "Auto-Create Default Block" to start fresh

---

### Problem 3: "NUMERICAL/ALPHANUMERIC detection not working"

**Solution:**
- Verify block positions match actual sheet layout
- Check image quality (minimum 200 DPI)
- Ensure bubbles are clearly filled
- Test with sample sheet first

---

### Problem 4: "Quality validation always fails"

**Solution:**
- Check scanner settings (200+ DPI, good contrast)
- Ensure sheet corners are visible
- Try with different threshold settings
- Validate with a known-good sheet first

---

### Problem 5: "Index points not detected"

**Solution:**
- Print index marks as solid black circles (10-50mm diameter)
- Place in sheet corners (margins: 10-20mm)
- Ensure marks are not cut off
- Use high-contrast printing

---

## Frequently Asked Questions

### Q1: Can I mix different question types in one exam?

**A:** Yes! That's the main advantage of Phase 2. You can create multiple blocks with different types. Example:
- Block 1: Questions 1-50 (GENERAL)
- Block 2: Questions 51-60 (NUMERICAL)
- Block 3: Questions 61-70 (Y-MATRIX)

---

### Q2: How do I set the answer key for NUMERICAL questions?

**A:** Enter the numerical answer as a string in the answer key:
```
Answer Key:
Question 51: "1234"
Question 52: "5678"
Question 53: "0042"  (leading zeros preserved)
```

---

### Q3: Can I have decimal numbers in NUMERICAL blocks?

**A:** Yes, if you enable "Allow Decimal" in the block configuration. The sheet must have a decimal point bubble position.

---

### Q4: How do I grade Y-MATRIX questions?

**A:** Y-MATRIX questions are graded as a single unit. If the answer key is "T,F,T,F" and student bubbles "T,F,T,F", it's correct. Any mismatch results in wrong answer (unless using proportional marking).

---

### Q5: What's the difference between X-MATRIX scoring modes?

**A:**
- **"all"**: Student must match ALL items correctly → Full marks or zero
- **"each"**: Each correct match gets partial credit → Proportional marking

Example:
```
Correct: A→P, B→Q, C→R, D→S

Student Answer: A→P, B→R, C→Q, D→S

Scoring Mode "all": 0/4 (all or nothing)
Scoring Mode "each": 2/4 (A and D correct)
```

---

### Q6: Can I use custom labels for Y-MATRIX?

**A:** Yes! Change the labels field:
- True/False → `True,False`
- Yes/No → `Yes,No`
- Agree/Disagree → `Agree,Disagree`
- Correct/Incorrect → `Correct,Incorrect`

---

### Q7: How do I disable quality validation?

**A:** Pass `check_index_points=False` when calling `validate_sheet()`:
```python
report = validator.validate_sheet(image, check_index_points=False)
```

Or set custom thresholds to be more lenient.

---

### Q8: Can quality validation auto-correct issues?

**A:** Not yet. Phase 3 only detects and reports issues. Future enhancements may include:
- Auto-deskewing (rotation correction)
- Brightness/contrast adjustment
- Noise removal

---

### Q9: What happens to old OMR sheets?

**A:** Old sheets work perfectly! If you don't enable "Advanced Question Blocks", the system uses legacy detection (standard MCQ only). Backward compatibility is maintained.

---

### Q10: How do I create templates with advanced question types?

**A:**
1. Open OMR Designer
2. Go to "Question Blocks" tab
3. Enable advanced blocks
4. Create blocks for each question type
5. Set positions on sheet
6. Generate PDF
7. The PDF will render the appropriate bubble grids for each type

---

## Best Practices

### For Question Block Design:

✅ **DO:**
- Validate blocks before generating PDF
- Test with sample sheet before printing 1000 copies
- Keep block positions with margins (10mm minimum)
- Group similar question types together
- Use clear visual separation between blocks

❌ **DON'T:**
- Create overlapping blocks
- Leave question gaps
- Place blocks too close to sheet edges
- Mix too many types in small space
- Skip validation step

---

### For Quality Validation:

✅ **DO:**
- Set scanner to 200+ DPI
- Ensure good lighting
- Use fresh toner/ink
- Print index marks clearly
- Validate sample before batch scanning

❌ **DON'T:**
- Use low-quality photocopies
- Scan multiple sheets at once
- Ignore warning messages
- Process sheets with critical errors
- Skip quality checks for large batches

---

## Summary

### Phase 2 Key Points:
- ✅ 5 question types supported
- ✅ Flexible block configuration
- ✅ Mix different types in one exam
- ✅ Backward compatible with old sheets
- ✅ Powerful validation system

### Phase 3 Key Points:
- ✅ ISO-grade quality validation
- ✅ 11 error types detected
- ✅ 7 comprehensive checks
- ✅ Configurable thresholds
- ✅ Detailed quality reports

---

## Getting Help

**Documentation:**
- Phase 2 In-Depth Plan: `PHASE_2_INDEPTH_PLAN.md`
- Phase 2 Progress: `PHASE_2_PROGRESS_SUMMARY.md`
- Phase 3 Summary: `PHASE_3_IMPLEMENTATION_SUMMARY.md`

**Technical Support:**
- Check system logs: `logs/omr_processing.log`
- Enable debug mode for detailed output
- Test with sample sheets first

**Community:**
- Report issues on GitHub
- Share templates and best practices
- Contribute improvements

---

**End of User Guide**

*Last Updated: October 17, 2025*
*Version: 1.0*
*Compatible with: OMR Scanner v2.0+*
