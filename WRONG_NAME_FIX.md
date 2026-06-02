# ⚡ QUICK FIX: OCR Extracting Wrong Names

**Problem:** OCR is working but extracting the WRONG text
**Cause:** OCR boxes are pointing to the WRONG LOCATION on your OMR sheet
**Solution:** Adjust OCR box coordinates to point to the correct location

---

## 🚀 QUICK FIX (2 Minutes)

### Step 1: Find a scanned OMR sheet
Save one of your scanned sheets as `test_sheet.jpg`

### Step 2: Run the position fixer
```bash
py fix_ocr_position.py test_sheet.jpg
```

**This will:**
- Show you what OCR is extracting
- Create `OCR_DEBUG.jpg` showing WHERE OCR is reading from
- Save `OCR_DEBUG_NAME_ROI.jpg` (what OCR sees for name)
- Save `OCR_DEBUG_ROLL_ROI.jpg` (what OCR sees for roll)

### Step 3: Open OCR_DEBUG.jpg

You'll see:
- **GREEN BOX** = Where OCR reads NAME from
- **BLUE BOX** = Where OCR reads ROLL NUMBER from

### Step 4: Check if boxes are in the RIGHT place

**Is the GREEN box over the handwritten name?**
- ✅ YES → OCR should work correctly
- ❌ NO → Continue to Step 5

### Step 5: Adjust the box positions

**Option A: Visual Tool (EASY)**
```bash
py enhanced_omr_designer.py
```
1. Load your template (`exam_templates/aptitude.json`)
2. Click "OCR Boxes" tab
3. Adjust coordinates:
   - **Box too far RIGHT** → Decrease X value
   - **Box too far LEFT** → Increase X value
   - **Box too far DOWN** → Decrease Y value
   - **Box too far UP** → Increase Y value
4. Save template
5. Re-run: `py fix_ocr_position.py test_sheet.jpg`
6. Check if boxes are now correct

**Option B: Manual Edit (FAST)**

Edit `exam_templates/aptitude.json`:

```json
{
  "name_box_x": 70.0,     ← Move left/right (millimeters from left edge)
  "name_box_y": 25.0,     ← Move up/down (millimeters from top)
  "name_box_width": 90.0, ← Box width
  "name_box_height": 8.0  ← Box height
}
```

**Typical OMR sheet layout (A4):**
```
┌─────────────────────────────────────────────────────────┐
│  Left margin: ~10mm                                     │ Top: 0mm
│                                                          │
│  [Institution Name]                          Date: ___  │ ~15mm
│  [Exam Title]                                           │ ~20mm
│                                                          │
│  Name: [___John Smith___________________]  ← X=70, Y=25 │ ~25mm
│                                             ↑            │
│  Roll No: [_1234_]  ← X=70, Y=35          Name Box    │ ~35mm
│                      ↑                                   │
│                   Roll Box                               │
│                                                          │
│  [Answer bubbles start here]                            │ ~45mm+
│                                                          │
└─────────────────────────────────────────────────────────┘
  0mm                                                   210mm
```

**Common Adjustments:**

| Problem | Fix |
|---------|-----|
| Box reads header text instead of name | Increase `name_box_y` (move down) |
| Box reads answer bubbles | Decrease `name_box_y` (move up) |
| Box reads left margin/labels | Increase `name_box_x` (move right) |
| Box too narrow, cuts off name | Increase `name_box_width` |
| Box too short, doesn't capture full text | Increase `name_box_height` |

---

## 🎯 Example Scenarios

### Scenario 1: Box is reading exam title instead of name

**Debug image shows:** GREEN box is too high up, covering exam title

**Fix:**
```json
"name_box_y": 25.0  → Change to 30.0 (move down 5mm)
```

### Scenario 2: Box is reading "Name:" label instead of actual name

**Debug image shows:** GREEN box is too far left, covering the label

**Fix:**
```json
"name_box_x": 70.0  → Change to 85.0 (move right 15mm)
```

### Scenario 3: Box cuts off long names

**Debug image shows:** GREEN box is too narrow

**Fix:**
```json
"name_box_width": 90.0  → Change to 110.0 (make wider)
```

### Scenario 4: Box reads multiple lines (name + roll number)

**Debug image shows:** GREEN box is too tall, covering both name and roll

**Fix:**
```json
"name_box_height": 8.0  → Change to 6.0 (make shorter)
```

---

## 📊 Coordinate System Reference

**A4 Paper:** 210mm wide × 297mm tall

**Coordinate Origin:** Top-left corner (0, 0)

**Measurements:**
- X: Distance from LEFT edge (0-210mm)
- Y: Distance from TOP edge (0-297mm)
- Width: Horizontal size of box
- Height: Vertical size of box

**Typical Name Box Location:**
- X: 60-80mm (after "Name:" label)
- Y: 20-30mm (below header, above bubbles)
- Width: 80-120mm (wide enough for full names)
- Height: 6-10mm (one line of text)

---

## 🔧 Advanced: Precise Measurement

If you need EXACT coordinates:

1. **Open your OMR sheet PDF in design software** (Illustrator, Inkscape, etc.)
2. **Measure distances** from top-left corner to name box
3. **Convert to millimeters** if in different units
4. **Enter values** in template JSON

**OR**

1. **Print OMR sheet**
2. **Use a ruler** to measure from top-left corner
3. **Enter millimeter values** in template

---

## ✅ Verification Steps

After adjusting coordinates:

1. **Test with fix tool:**
```bash
py fix_ocr_position.py test_sheet.jpg
```

2. **Check debug image:**
- GREEN box should perfectly cover handwritten name
- BLUE box should perfectly cover handwritten roll number

3. **Check extracted text:**
- Should show correct name
- Should show correct roll number

4. **Scan all sheets:**
```bash
py scanner_v2.py
```
- Load template
- Load answer key
- Scan sheets
- Names should appear correctly!

---

## 🐛 Still Wrong?

### Issue: OCR reads correct area but wrong text

**Possible causes:**
1. **Handwriting too messy** → Ask students to write clearer
2. **Ink too light** → Use darker ink (black/blue)
3. **Image quality too low** → Scan at higher DPI (200-300)
4. **Cursive handwriting** → Ask for BLOCK LETTERS

**Test:**
```bash
py ocr_diagnostic_tool.py
# Enter path to scanned sheet
# Check confidence scores
# Review saved ROI images
```

### Issue: OCR doesn't extract anything

**Possible causes:**
1. **Box is empty** → Student didn't write name
2. **Box is outside image bounds** → Coordinates too large
3. **Image is corrupt** → Re-scan the sheet

---

## 📝 Common Template Values

### For standard A4 OMR sheets:

**Layout 1: Name above roll number**
```json
{
  "enable_ocr_boxes": true,
  "name_box_x": 70.0,
  "name_box_y": 25.0,
  "name_box_width": 90.0,
  "name_box_height": 8.0,
  "roll_ocr_box_x": 70.0,
  "roll_ocr_box_y": 35.0,
  "roll_ocr_box_width": 40.0,
  "roll_ocr_box_height": 8.0
}
```

**Layout 2: Name and roll on same line**
```json
{
  "enable_ocr_boxes": true,
  "name_box_x": 60.0,
  "name_box_y": 25.0,
  "name_box_width": 100.0,
  "name_box_height": 8.0,
  "roll_ocr_box_x": 165.0,
  "roll_ocr_box_y": 25.0,
  "roll_ocr_box_width": 35.0,
  "roll_ocr_box_height": 8.0
}
```

**Layout 3: Header with more spacing**
```json
{
  "enable_ocr_boxes": true,
  "name_box_x": 75.0,
  "name_box_y": 30.0,
  "name_box_width": 95.0,
  "name_box_height": 10.0,
  "roll_ocr_box_x": 75.0,
  "roll_ocr_box_y": 42.0,
  "roll_ocr_box_width": 45.0,
  "roll_ocr_box_height": 10.0
}
```

---

## 🎯 Quick Decision Tree

```
Is OCR extracting wrong text?
│
├─ YES → Are boxes in wrong location?
│        │
│        ├─ YES → Adjust coordinates (this guide)
│        │
│        └─ NO → Is handwriting clear?
│                │
│                ├─ YES → Increase DPI, check image quality
│                │
│                └─ NO → Ask for clearer handwriting
│
└─ NO → OCR is working correctly! ✅
```

---

## ⚡ FASTEST FIX

**If you just want to get scanning NOW:**

1. Run: `py fix_ocr_position.py your_sheet.jpg`
2. Open `OCR_DEBUG.jpg`
3. See where boxes are
4. Run: `py enhanced_omr_designer.py`
5. Go to "OCR Boxes" tab
6. Drag sliders until boxes match your sheet
7. Save
8. Start scanning!

**Total time: 2-3 minutes**

---

**Status:** Ready to fix wrong names!
**Tools:** `fix_ocr_position.py` + `enhanced_omr_designer.py`
**Result:** Accurate name extraction ✅
