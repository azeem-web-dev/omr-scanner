# OCR ROLL NUMBER VALIDATION

**Date:** 2025-10-16
**Status:** ✅ IMPLEMENTED

---

## 📋 OVERVIEW

The system now extracts roll numbers from **TWO sources** and compares them for validation:

1. **Bubbled Roll Number** - Extracted from filled bubbles using KMeans clustering
2. **Handwritten Roll Number (OCR)** - Extracted using EasyOCR from handwriting box

If they don't match, the system displays a **YELLOW warning** to alert you.

---

## 🎨 COLOR CODING SYSTEM

| Color | Hex Code | Condition | Description |
|-------|----------|-----------|-------------|
| 🔴 **RED** | #DC3545 | `roll_number == "NOT_BUBBLED"` | Student didn't bubble their roll number |
| 🟡 **YELLOW** | #FFC107 | `bubbled ≠ OCR` | Bubbled and handwritten roll numbers don't match |
| ⚪ **NORMAL** | Default | `bubbled == OCR` or `no OCR` | Roll numbers match, or OCR not available |

---

## 🔍 HOW IT WORKS

### 1. OCR Extraction (omr_processor.py:150-153)

During OMR processing, the system extracts:
```python
# Extract roll number from handwriting
roll_ocr, roll_conf = ocr_engine.extract_roll_number(img, roll_ocr_box_coords)
result.ocr_roll_number = roll_ocr if roll_ocr else None
result.roll_ocr_confidence = roll_conf
```

**OCR Box Configuration** (exam_templates/aptitude.json):
```json
{
  "enable_ocr_boxes": true,
  "roll_ocr_box_x": 90.0,       // mm from left
  "roll_ocr_box_y": 30.0,       // mm from top
  "roll_ocr_box_width": 60.0,   // mm width
  "roll_ocr_box_height": 6.0    // mm height
}
```

### 2. Roll Number Normalization (scanner_v2.py:2412-2430)

Both roll numbers are normalized before comparison:
```python
def _normalize_roll_number(self, roll_no: str) -> str:
    """
    Normalize roll number for comparison
    - Removes spaces and special characters
    - Converts to uppercase
    - Keeps only alphanumeric characters
    """
    if not roll_no or roll_no == "NOT_BUBBLED":
        return ""
    return "".join(c for c in roll_no.upper() if c.isalnum())
```

**Examples:**
- `"ABC 123"` → `"ABC123"`
- `"abc123"` → `"ABC123"`
- `"12-345"` → `"12345"`

### 3. Comparison Logic (scanner_v2.py:2356-2378)

```python
if result.roll_number == "NOT_BUBBLED":
    # RED: Not bubbled
    roll_item.setForeground(QBrush(QColor("#DC3545")))
    roll_item.setToolTip("⚠️ Roll number was not properly bubbled")

elif result.ocr_roll_number:
    # Normalize both
    bubbled_normalized = self._normalize_roll_number(result.roll_number)
    ocr_normalized = self._normalize_roll_number(result.ocr_roll_number)

    if bubbled_normalized != ocr_normalized:
        # YELLOW: Mismatch
        roll_item.setForeground(QBrush(QColor("#FFC107")))
        roll_item.setToolTip(
            f"⚠️ MISMATCH DETECTED\n\n"
            f"Bubbled Roll No: {result.roll_number}\n"
            f"Handwritten Roll No (OCR): {result.ocr_roll_number}\n"
            f"OCR Confidence: {result.roll_ocr_confidence:.1f}%\n\n"
            f"Please verify the correct roll number."
        )
```

---

## 📊 EXAMPLE SCENARIOS

### Scenario 1: Perfect Match ✅
```
Bubbled:  12345
OCR:      12345
→ Display: 12345 (normal color)
```

### Scenario 2: Digit Transposition ⚠️
```
Bubbled:  12345
OCR:      12354 (last 2 digits swapped)
→ Display: 12345 (YELLOW)
→ Tooltip: "Bubbled: 12345, OCR: 12354"
```

### Scenario 3: OCR Misread ⚠️
```
Bubbled:  67890
OCR:      67809 (9 misread as 0)
→ Display: 67890 (YELLOW)
→ Tooltip: "Bubbled: 67890, OCR: 67809, Confidence: 85.3%"
```

### Scenario 4: Not Bubbled 🚫
```
Bubbled:  NOT_BUBBLED
OCR:      12345
→ Display: NOT_BUBBLED (RED)
→ Tooltip: "Roll number was not properly bubbled"
```

### Scenario 5: Formatting Differences (Normalized Match) ✅
```
Bubbled:  ABC123
OCR:      abc 123
→ Normalized: ABC123 == ABC123
→ Display: ABC123 (normal color)
```

### Scenario 6: OCR Not Available
```
Bubbled:  12345
OCR:      None
→ Display: 12345 (normal color)
→ No comparison made
```

---

## 🖥️ UI DISPLAY

### Results Table

| # | Roll No | Name | Score | ... |
|---|---------|------|-------|-----|
| 1 | 12345 | John | 85.00 | ... |
| 2 | **NOT_BUBBLED** 🔴 | Sarah | 90.00 | ... |
| 3 | **67890** 🟡 | Mike | 78.00 | ... |

**Row 2 (Red):** Hover shows "⚠️ Roll number was not properly bubbled"
**Row 3 (Yellow):** Hover shows "⚠️ MISMATCH: Bubbled=67890, OCR=67809"

### Console Output

When a mismatch is detected:
```
[ROLL MISMATCH] Sheet #3: Bubbled='67890' vs OCR='67809' (confidence: 85.3%)
```

---

## 🔧 CONFIGURATION

### Enable/Disable OCR

In your exam template (e.g., `exam_templates/aptitude.json`):
```json
{
  "enable_ocr_boxes": true  // Set to false to disable OCR
}
```

### Adjust OCR Box Position

Use the **Ultra OMR Designer** to visually position the OCR box:
1. Open Scanner → Settings → Ultra OMR Designer
2. Click "OCR Boxes" tab
3. Enable "Roll Number (OCR)"
4. Drag/resize the box to match your OMR sheet
5. Save the design

---

## 🎯 BENEFITS

✅ **Automatic Validation** - Detects bubbling errors automatically
✅ **Visual Warnings** - Color-coded alerts (yellow = attention needed)
✅ **Detailed Tooltips** - Shows both values for easy comparison
✅ **Editable Fields** - You can manually correct mismatches
✅ **Prevents Errors** - Catches transcription mistakes before results are finalized
✅ **Confidence Scores** - OCR confidence helps you decide which value is correct

---

## 🐛 TROUBLESHOOTING

### OCR Not Extracting Roll Numbers

1. **Check template settings:**
   ```json
   "enable_ocr_boxes": true  // Must be true
   ```

2. **Verify OCR box position:**
   - Open a scanned sheet
   - Check if the OCR box covers the handwritten roll number
   - Adjust coordinates in Ultra OMR Designer if needed

3. **Check OCR availability:**
   - Console should show: `OCR extracted - Roll: '12345' (conf: 85.3%)`
   - If not, verify EasyOCR is installed: `pip install easyocr`

### Too Many Yellow Warnings

If you're getting too many false mismatches:

1. **Check OCR box position** - May be reading wrong area
2. **Check handwriting quality** - Poor handwriting = low OCR accuracy
3. **Adjust confidence threshold** - Can filter low-confidence OCR results

### Yellow vs Red - Which to Trust?

- **RED (NOT_BUBBLED):** Bubbles are empty, trust the OCR value
- **YELLOW (MISMATCH):** Check OCR confidence:
  - **High confidence (>80%):** OCR might be correct
  - **Low confidence (<50%):** Trust bubbled value
  - **Medium (50-80%):** Manually verify from scanned image

---

## 📝 FILES MODIFIED

1. **scanner_v2.py** (lines 2329-2430)
   - Updated `_add_result_to_table()` with OCR comparison logic
   - Added `_normalize_roll_number()` helper method
   - Added console logging for mismatches

2. **exam_templates/aptitude.json**
   - OCR box coordinates already configured
   - `enable_ocr_boxes: true`

3. **omr_processor.py** (lines 150-153)
   - OCR extraction already implemented
   - Extracts both bubbled and handwritten roll numbers

---

## ✅ READY TO USE

**Next time you scan OMR sheets:**

1. Sheets with matching roll numbers → **Normal display**
2. Sheets with unbubbled roll numbers → **Red color** 🔴
3. Sheets with mismatched roll numbers → **Yellow color** 🟡

**Hover over yellow entries to see both values and OCR confidence!**

---

## 🧪 TEST RESULTS

All test cases passed:
- ✅ Perfect match detection
- ✅ Digit transposition detection
- ✅ OCR misread detection
- ✅ NOT_BUBBLED handling
- ✅ Formatting normalization
- ✅ OCR unavailable handling
- ✅ Alphanumeric roll numbers

**The system is fully operational and ready for production use!**
