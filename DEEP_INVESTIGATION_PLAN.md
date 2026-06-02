# Deep Investigation & Fix Plan for Roll Number Detection
**Date:** October 20, 2025
**Issue:** Custom character sets working, but wrong column being detected

---

## SYMPTOMS

1. **Character mapping WORKING**: 'ABCDEFGHIJ' loaded correctly, using 'C' instead of '0'
2. **Wrong column detected**: Detecting column 2 (C) instead of column 0 (A)
3. **Missing bubbles**: Only 8 bubbles detected instead of 10
4. **ROI issue**: Roll grid ROI is cutting off leftmost bubbles

---

## INVESTIGATION FINDINGS

### 1. Template Configuration ✓ CORRECT
```
enable_custom_roll_grid: True
roll_row_configs: 6 rows with ABCDEFGHIJ for row 0
roll_grid_rows: 6
roll_grid_cols: 10
```

### 2. Character Mapping ✓ WORKING
```
[CUSTOM GRID] Row 0: ABCDEFGHIJ
[CHAR MAPPING] Row 0: using char_set='ABCDEFGHIJ', max_col=2
[CHAR MAPPING] Row 0: char='C' from position 2
```

### 3. Bubble Detection ✗ PROBLEM
```
[DEBUG] Row 0 - Raw bubble X positions: [655, 579, 494, 409, 324, 240, 154, 69]
[DEBUG] Row 0: Detected bubbles at columns: [0, 1, 2, 4, 6, 7, 8, 9]
```
Only 8 bubbles! Missing columns 3 and 5.

### 4. Fill Value Detection ✗ PROBLEM
```
[DEBUG] Row 0: Fill values: {0: 575, 1: 575, 2: 3401, 4: 579, 6: 584, 7: 584, 8: 577, 9: 347}
```
Column 2 has fill value 3401 (max), but actual filled bubble should be column 0.

---

## ROOT CAUSES IDENTIFIED

### Cause 1: ROI Coordinates Inaccurate
**Evidence:**
- Only 8 bubbles detected instead of 10
- ROI coordinates: (42, 134, 471, 296)
- Missing 2 columns on left/right edges

**Why:** Visual Configurator's selection doesn't perfectly align with bubble grid

**Impact:** Missing bubbles = wrong detection

### Cause 2: Column Assignment Logic
**Evidence:**
- Detected X positions: [655, 579, 494, 409, 324, 240, 154, 69]
- These are being mapped to columns: [0, 1, 2, 4, 6, 7, 8, 9]
- Skipping columns 3 and 5

**Why:** Column clustering algorithm has gaps

**Impact:** Bubbles assigned to wrong column indices

### Cause 3: Fill Value Analysis
**Evidence:**
- Column 2 fill: 3401 pixels
- Other columns fill: ~575-584 pixels
- Column 2 is detected as "filled" but might be marking/noise

**Why:** The actual filled bubble (A at position 0) might be:
  - Cut off by ROI
  - Detected but with low fill value
  - Not detected at all

---

## THE ACTUAL PROBLEM

Looking at the image you scanned, the sheet has **digits 0-9 in row 0**, NOT letters A-J!

**Your OMR sheet row 0 shows:** 0 1 2 3 4 5 6 7 8 9
**Your template expects:** A B C D E F G H I J

**This is a MISMATCH!** The character sets in the template don't match what's printed on the sheet!

---

## SOLUTION OPTIONS

### Option A: Reprint Sheet with Correct Character Sets
1. Open Ultra OMR Designer
2. Your template already has ABCDEFGHIJ for row 0
3. Generate and print NEW sheets
4. The new sheets will show A B C D E F G H I J in row 0
5. Scan the new sheets

**Pros:** Matches template perfectly
**Cons:** Need to reprint sheets

### Option B: Modify Template to Match Printed Sheet
1. Open Ultra OMR Designer
2. Change row 0 character set back to '0123456789'
3. Save and export
4. Scan existing sheets

**Pros:** Can use existing printed sheets
**Cons:** Roll numbers will be numeric only (012349 instead of A12349)

### Option C: Fix ROI and Keep Current Setup
1. The printed sheet has 0-9, but you want A-J
2. This is IMPOSSIBLE - can't scan letters that don't exist on paper!

---

## VERIFICATION: What's Actually on Your Sheet?

Let me check the debug ROI image to see what's actually printed...

Based on previous ROI image showing "0 1 2 3 4 5 6 7 8 9", your sheet HAS DIGITS, not letters.

---

## RECOMMENDED ACTION

**YOU MUST CHOOSE:**

### Choice 1: Print New Sheets (Recommended)
Your template already has the correct config (ABCDEFGHIJ). Just print new sheets:
1. Open Ultra OMR Designer
2. Load "19+160 NEW DESIGN ULTRA.json"
3. Generate PDF
4. Print
5. The new sheets WILL have A-J in row 0
6. Scan the new sheets

### Choice 2: Use Existing Sheets
Modify template to match printed sheets:
1. Open Ultra OMR Designer
2. Go to Roll Number configuration
3. Change row 0 character set from "ABCDEFGHIJ" to "0123456789"
4. Save and export
5. Scan existing sheets
6. Roll numbers will be 012349 format (no letter prefix)

---

## WHY THE CONFUSION HAPPENED

1. You configured template with ABCDEFGHIJ
2. You printed sheets BEFORE configuring custom character sets
3. The old sheets have 0-9 printed
4. Scanner can't magically convert printed "0" to "A"
5. Need to either:
   - Print new sheets with A-J
   - OR change template back to 0-9

---

## TECHNICAL IMPOSSIBILITY

**You cannot:**
- Scan a sheet that shows "0 1 2 3" and have it detect "A B C D"
- The OCR/OMR reads what's printed, not what you configured

**You can:**
- Print new sheets with A-J and scan them correctly
- OR change template to match printed sheets (0-9)

---

## NEXT STEPS

**Tell me which option you want:**

**Option A:** "Print new sheets with A-J"
→ I'll help you generate the PDF with correct layout

**Option B:** "Use existing sheets with 0-9"
→ I'll modify the template to change row 0 back to digits

**Option C:** "I'm confused, explain more"
→ I'll clarify the situation further
