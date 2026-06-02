# FIX: 6-Digit Roll Number Showing as 4 Digits

## THE PROBLEM

You're seeing 4 digits instead of 6 because **the scanner is loading the WRONG template**.

- Scanner is auto-loading: `exam_templates\aptitude.json`
- That template is MISSING the `roll_grid_rows` field
- Scanner defaults to 4 digits when `roll_grid_rows` is missing

## THE SOLUTION (2 Minutes!)

### Option 1: Load Existing NEET Template (FASTEST!)

You already have 6-digit templates! Just load them in the scanner:

1. **Open Smart Scan OMR Scanner**
2. **Click "Load Template" button** (or File > Load Template)
3. **Navigate to the main folder** (go up one level from exam_templates/)
4. **Select one of these files:**
   - `NEET DESIGN OMR.json` (has roll_grid_rows: 6)
   - `NEET REG CONF.json` (has roll_grid_rows: 6)
5. **Load it!**
6. **Scan your test sheet** - Should now detect all 6 digits!

### Option 2: Copy NEET Template to exam_templates Folder

If you want the template to appear in the default folder:

1. **Copy** `NEET DESIGN OMR.json` or `NEET REG CONF.json`
2. **Paste** into `exam_templates\` folder
3. **Optionally rename** to something like `neet_6digit.json`
4. **Load it in scanner** as described above

### Option 3: Create New Scanner Template from Designer

If you want to create a brand new template:

1. **Open Ultra OMR Designer**
2. **Load your 6-digit design** (e.g., NEET DESIGN OMR.json)
3. **Verify** Roll Number section shows: Rows = 6, Columns = 10
4. **Click "Save Design"** button
5. This creates TWO files:
   - `your_design.json` (designer file)
   - `your_design_scanner.json` (scanner template)
6. **Open Scanner**
7. **Load** the `your_design_scanner.json` file
8. **Scan** - Should detect all 6 digits!

## VERIFICATION

After loading the template, check the scanner's status bar. It should show:

```
Template loaded: [Template Name]
Total Questions: 180 (or your question count)
Roll Number Grid: 6 rows × 10 columns
```

If you see "4 rows" instead of "6 rows", you loaded the wrong template.

## WHY THIS HAPPENED

The scanner has an "auto-load last template" feature. It was loading `aptitude.json` which:
- Was created before we added roll grid configuration
- Doesn't have `roll_grid_rows` field
- Causes scanner to default to 4 digits

Once you load a NEET template, the scanner will remember it and auto-load it next time!

## FILES YOU HAVE

### 6-Digit Templates (USE THESE!)
- `NEET DESIGN OMR.json` - 6 rows × 10 cols, 180 questions
- `NEET REG CONF.json` - 6 rows × 10 cols, 180 questions

### 4-Digit Templates (DON'T USE FOR 6-DIGIT!)
- `exam_templates\aptitude.json` - Missing roll_grid_rows (defaults to 4)
- `SUPER.json` - Has roll_grid_rows: 4

## QUICK TEST

To verify your scanner is working correctly with 6 digits:

```bash
py -c "import json; f=open('NEET DESIGN OMR.json'); d=json.load(f); print(f'This template has {d[\"roll_grid_rows\"]} rows - will detect {d[\"roll_grid_rows\"]} digits')"
```

Expected output:
```
This template has 6 rows - will detect 6 digits
```

## STILL HAVING ISSUES?

If you're still seeing 4 digits after loading the NEET template:

1. **Check the console output** when scanning
2. Look for: `[EXPORT] Roll grid config from designer: X rows × Y cols`
3. If you see "4 rows", the template wasn't loaded correctly
4. **Close and reopen the scanner** to ensure fresh start
5. **Load the NEET template again**
6. **Verify in UI** that the template name matches what you loaded

## BOTTOM LINE

**Just load `NEET DESIGN OMR.json` or `NEET REG CONF.json` in the scanner!**

These files already have `roll_grid_rows: 6` configured. The scanner will then detect all 6 digits correctly.
