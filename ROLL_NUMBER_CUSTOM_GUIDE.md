# 📋 CUSTOM ROLL NUMBER GRID - COMPLETE GUIDE

## 🎯 Overview

The Custom Roll Number Grid Builder allows you to create **flexible, per-row customizable** roll number grids with different character sets for each row. This is more powerful than standard OMR systems!

---

## 🚀 QUICK START GUIDE

### **Step 1: Open Ultra OMR Designer**

```bash
py enhanced_omr_designer.py
```

Or run from your scanner:
- Open Scanner
- Click **"Ultra OMR Designer"** button

---

### **Step 2: Navigate to Roll Number Grid Tab**

1. In Ultra OMR Designer window
2. Click **"Roll No Grid"** tab (top)
3. You'll see the Roll Number Grid Builder interface

---

### **Step 3: Configure Grid Basics**

#### **A. Set Number of Rows**

In the **"Grid Configuration"** section:
- **Number of Rows:** Enter how many digits your roll number has
  - Example: For roll number "12345" → Enter **5**
  - Example: For roll number "A1B2C3" → Enter **6**

Click **"Update Grid"** button

#### **B. Set Bubble Size & Spacing**

- **Bubble Radius:** Size of each bubble (default: 8 pixels)
- **Row Spacing:** Vertical gap between rows (default: 15 pixels)
- **Column Spacing:** Horizontal gap between bubbles (default: 12 pixels)

---

### **Step 4: Configure Character Sets for Each Row**

This is where the POWER comes in! Each row can have its own character set.

#### **Method 1: Quick Presets (Easy)**

1. **Select a row** in the table (click on Row 0, Row 1, etc.)
2. Click **"Quick Set"** button
3. Choose from presets:
   - **Digits (0-9)** - For numeric rows
   - **Uppercase (A-Z)** - For letter rows
   - **Lowercase (a-z)** - For lowercase letters
   - **Alphanumeric** - Mix of letters and numbers
   - **Hex (0-9, A-F)** - Hexadecimal
   - **Binary (0-1)** - Only 0 and 1

**Example:**
- Row 0: Select "Uppercase (A-Z)" → First character can be A-Z
- Row 1-5: Select "Digits (0-9)" → Remaining are numbers

---

#### **Method 2: Custom Character Set Builder (Advanced)**

1. **Select a row** in the table
2. Click **"Build Charset"** button
3. Character Set Builder opens:

**Option A: Use Quick Presets**
- Click any preset button (Digits, Uppercase, etc.)
- Characters appear in the editor

**Option B: Type Custom Characters**
- Type exactly the characters you want
- Example: `ABCDEF123` means only these 9 characters allowed
- Example: `02468` means only even digits

4. Click **OK**
5. The row updates with your character set

---

#### **Method 3: Manual Entry in Table**

You can directly type in the **"Character Set"** column:
- Click the cell under "Character Set" for any row
- Type your characters directly
- Example: `0123456789` for digits
- Example: `ABCDEFGHIJKLMNOPQRSTUVWXYZ` for uppercase

The "Count" column updates automatically.

---

## 📊 COMMON ROLL NUMBER PATTERNS

### **Pattern 1: All Numeric (e.g., 123456)**

| Row | Character Set | Count | Description |
|-----|---------------|-------|-------------|
| 0   | 0123456789   | 10    | First digit |
| 1   | 0123456789   | 10    | Second digit |
| 2   | 0123456789   | 10    | Third digit |
| 3   | 0123456789   | 10    | Fourth digit |
| 4   | 0123456789   | 10    | Fifth digit |
| 5   | 0123456789   | 10    | Sixth digit |

**Setup:**
1. Number of Rows: **6**
2. Select **all rows** (Shift+Click)
3. Click **"Quick Set"** → **"Digits (0-9)"**

---

### **Pattern 2: Mixed Alphanumeric (e.g., A12345)**

| Row | Character Set | Count | Description |
|-----|---------------|-------|-------------|
| 0   | ABCDEFGHIJKLMNOPQRSTUVWXYZ | 26 | Letter prefix |
| 1   | 0123456789   | 10    | First digit |
| 2   | 0123456789   | 10    | Second digit |
| 3   | 0123456789   | 10    | Third digit |
| 4   | 0123456789   | 10    | Fourth digit |
| 5   | 0123456789   | 10    | Fifth digit |

**Setup:**
1. Number of Rows: **6**
2. Row 0: Click **"Quick Set"** → **"Uppercase (A-Z)"**
3. Rows 1-5: Select all → **"Quick Set"** → **"Digits (0-9)"**

---

### **Pattern 3: Department Code + Number (e.g., CS2024001)**

| Row | Character Set | Count | Description |
|-----|---------------|-------|-------------|
| 0   | CMEIB        | 5     | Department (CSE, MEC, EEE, IT, BIO) |
| 1   | CMEIB        | 5     | Department letter 2 |
| 2   | 234          | 3     | Year (2024, 2023, 2022) |
| 3   | 0            | 1     | Always 0 |
| 4   | 0123456789   | 10    | Sequence digit 1 |
| 5   | 0123456789   | 10    | Sequence digit 2 |
| 6   | 0123456789   | 10    | Sequence digit 3 |

**Setup:**
1. Number of Rows: **7**
2. Row 0: **Build Charset** → Type `CMEIB`
3. Row 1: **Build Charset** → Type `CMEIB`
4. Row 2: **Build Charset** → Type `234`
5. Row 3: **Build Charset** → Type `0`
6. Rows 4-6: **"Quick Set"** → **"Digits (0-9)"**

---

### **Pattern 4: Year + Section + Roll (e.g., 24A012)**

| Row | Character Set | Count | Description |
|-----|---------------|-------|-------------|
| 0   | 234          | 3     | Year prefix (2024→24, 2023→23) |
| 1   | 0123456789   | 10    | Year digit 2 |
| 2   | ABCDEFGH     | 8     | Section (A-H) |
| 3   | 0123456789   | 10    | Roll digit 1 |
| 4   | 0123456789   | 10    | Roll digit 2 |
| 5   | 0123456789   | 10    | Roll digit 3 |

---

## 🎨 VISUALIZATION & PREVIEW

### **Grid Visualization Panel**

On the right side of the Roll No Grid tab:

**Shows:**
- Visual preview of your grid
- Each row with its bubbles
- Character labels under each bubble
- Total possibilities count

**Example Display:**
```
Row 0: [A] [B] [C] [D] [E] ... [Z]  (26 bubbles)
Row 1: [0] [1] [2] [3] ... [9]      (10 bubbles)
Row 2: [0] [1] [2] [3] ... [9]      (10 bubbles)
...

Total Possibilities: 26,000
```

---

### **Statistics Panel**

Shows important metrics:
- **Total Rows:** How many digit positions
- **Total Characters:** Sum of all character sets
- **Max Row Width:** Widest row (most bubbles)
- **Total Possibilities:** How many unique roll numbers possible
  - Example: A-Z (26) × 0-9 (10) × 0-9 (10) × 0-9 (10) × 0-9 (10) = 2,600,000

---

## 💾 SAVE & EXPORT TEMPLATES

### **Save Your Configuration**

After building your perfect grid:

1. Click **"Export Template"** button
2. Choose location and filename
   - Example: `roll_grid_2024_CSE.json`
3. Click **Save**

**This saves:**
- Number of rows
- Character sets for each row
- Bubble sizes and spacing
- All settings

---

### **Load Saved Template**

To reuse a saved configuration:

1. Click **"Import Template"** button
2. Select your `.json` template file
3. Click **Open**
4. Grid automatically configures!

**Use Cases:**
- Reuse same format next year
- Share templates with colleagues
- Create templates for different departments

---

## 🔄 APPLY TO YOUR OMR SHEET

### **Step 5: Apply Grid to Sheet**

Once your grid is configured:

1. Go to **"Sheet Layout"** tab
2. Your custom roll number grid is **automatically available**
3. The grid uses your custom character sets when scanning

---

### **Step 6: Generate Preview PDF**

1. In Sheet Layout tab, click **"Generate Preview PDF"**
2. PDF shows your custom roll number grid
3. Check that character sets look correct
4. File saved as: `temp_ultra_preview.pdf`

---

## 🖨️ PRINTING TIPS

### **For Best Results:**

1. **Print at actual size** (100% scale, no "Fit to page")
2. **Use high-quality printer** (600 DPI minimum)
3. **Use white paper** (80-100 GSM)
4. **Black ink only** (for best scanning)

### **Test Print:**

1. Print one sheet
2. Fill sample roll number
3. Scan with scanner to verify detection
4. Adjust bubble size if needed

---

## 🐛 TROUBLESHOOTING

### **Error: "NoneType object has no attribute 'setText'"**

**FIXED!** This error occurred when clicking "Build Charset" without selecting a row.

**Solution:**
- Now shows friendly warning: "Please select a row first"
- Code checks for None items before updating

---

### **Bubbles Too Small/Large**

**Adjust:**
- Increase/decrease **Bubble Radius** in Grid Configuration
- Recommended: 6-10 pixels
- Test print and scan

---

### **Characters Not Detected**

**Causes:**
1. Bubbles not filled completely
2. Bubbles too small
3. Print quality poor
4. Character set doesn't match what was scanned

**Solutions:**
1. Increase bubble size
2. Print at higher resolution
3. Verify character set in grid builder
4. Check PDF preview matches expectations

---

### **Too Many Bubbles Per Row**

If you have 26+ characters (like full A-Z), bubbles might not fit:

**Solution 1:** Reduce character set
- Instead of A-Z (26 chars), use A-J (10 chars)

**Solution 2:** Reduce bubble size
- Use smaller radius (6-7 pixels instead of 8)

**Solution 3:** Reduce spacing
- Decrease column spacing to 8-10 pixels

---

## 📖 ADVANCED FEATURES

### **Multiple Selection**

Select multiple rows at once:
- **Shift+Click:** Select range of rows
- **Ctrl+Click:** Select multiple individual rows
- Then apply "Quick Set" to all selected rows

---

### **Copy Character Set Between Rows**

1. Click a row with the character set you want to copy
2. Note the character set in the "Character Set" column
3. Click another row
4. Type or paste the same character set

---

### **Variable Length Roll Numbers**

You can have roll numbers of different lengths by:
1. Making some characters **optional**
2. Using a special "NULL" or "BLANK" option
3. Training students to leave certain rows blank if not applicable

---

### **Non-Standard Characters**

You can use:
- Special symbols: `@#$%&*`
- Lowercase: `abcdefghijklmnopqrstuvwxyz`
- Mixed case: `AaBbCc`
- Custom: Any UTF-8 character

**Example:**
```
Row 0: @#$  (Department symbols)
Row 1-5: 0123456789  (Numbers)
```

---

## 🎓 REAL-WORLD EXAMPLES

### **Example 1: University Roll Number**

**Format:** `2024CS001` (Year + Department + Number)

**Configuration:**
```
Rows: 9

Row 0: 2           (Always 2 for 2024)
Row 1: 0           (Always 0)
Row 2: 234         (Year: 2024, 2023, 2022)
Row 3: 0123456789  (Year last digit)
Row 4: CMEIB       (Department: CSE, MEC, EEE, IT, BIO)
Row 5: SEEC        (Department letter 2)
Row 6: 0123456789  (Roll digit 1)
Row 7: 0123456789  (Roll digit 2)
Row 8: 0123456789  (Roll digit 3)
```

---

### **Example 2: School System**

**Format:** `10A045` (Class + Section + Roll)

**Configuration:**
```
Rows: 6

Row 0: 01          (Class: 10th or 11th)
Row 1: 01          (Class digit 2)
Row 2: ABCDEFGH    (Section A-H)
Row 3: 0123456789  (Roll digit 1)
Row 4: 0123456789  (Roll digit 2)
Row 5: 0123456789  (Roll digit 3)
```

---

### **Example 3: Competition/Exam Code**

**Format:** `JEE24AB1234` (Exam + Year + Center + Number)

**Configuration:**
```
Rows: 11

Row 0: JN          (JEE or NEET)
Row 1: EE          (Exam code letter 2)
Row 2: ET          (Exam code letter 3)
Row 3: 234         (Year)
Row 4: 0123456789  (Year digit 2)
Row 5: ABCDEFGHIJ  (Center code A-J)
Row 6: ABCDEFGHIJ  (Center code letter 2)
Row 7: 0123456789  (Roll digit 1)
Row 8: 0123456789  (Roll digit 2)
Row 9: 0123456789  (Roll digit 3)
Row 10: 0123456789 (Roll digit 4)
```

---

## ✅ BEST PRACTICES

### **1. Plan Before Building**

- Write down your roll number format
- Identify fixed vs variable positions
- List all possible characters per position

### **2. Test with Samples**

- Create 5-10 sample sheets
- Fill with different roll numbers
- Scan and verify detection accuracy

### **3. Keep Templates Organized**

Save templates with descriptive names:
- `roll_grid_2024_engineering.json`
- `roll_grid_medical_entrance.json`
- `roll_grid_school_10th_grade.json`

### **4. Document Your Format**

Create a reference document showing:
- Roll number format
- Character set for each position
- Example roll numbers
- Share with students/staff

### **5. Validate Character Sets**

Before finalizing:
- Check no typos in character sets
- Ensure all needed characters included
- Test edge cases (first/last characters)

---

## 🚀 QUICK REFERENCE CARD

### **Common Actions**

| Action | Steps |
|--------|-------|
| Set number of rows | Enter in "Number of Rows" → Click "Update Grid" |
| Quick set digits | Select row → "Quick Set" → "Digits (0-9)" |
| Quick set letters | Select row → "Quick Set" → "Uppercase (A-Z)" |
| Custom characters | Select row → "Build Charset" → Type chars → OK |
| Save template | Click "Export Template" → Choose location → Save |
| Load template | Click "Import Template" → Select file → Open |
| Preview grid | Check "Grid Visualization" panel on right |
| Generate PDF | Go to Sheet Layout tab → "Generate Preview PDF" |

---

## 📞 SUPPORT

### **If You Need Help:**

1. **Check this guide first** - Most questions answered here
2. **Check PDF preview** - Visual verification of your grid
3. **Test with sample data** - Print and scan a test sheet
4. **Review error messages** - They now provide helpful guidance

---

## 🎉 YOU'RE READY!

You now have a complete understanding of the Custom Roll Number Grid Builder!

**Next Steps:**
1. Open Ultra OMR Designer
2. Go to Roll No Grid tab
3. Build your first custom grid
4. Export template
5. Generate preview PDF
6. Print and test!

---

**Happy OMR Designing! 📋✨**

---

*Document Version: 1.0*
*Last Updated: October 18, 2025*
*For: HMGenX OMR Scanner - Ultra OMR Designer*
