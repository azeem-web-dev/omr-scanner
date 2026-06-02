# 🎯 TRY THESE COORDINATES (Multiple Options)

Based on your OMR sheet, the name "AZEEM" could be in different positions. Try these coordinate sets:

---

## OPTION 1: Name in Header Section (After Roll Bubbles)

```json
{
  "name_box_x": 55.0,
  "name_box_y": 57.0,
  "name_box_width": 85.0,
  "name_box_height": 9.0
}
```
**Use if:** Name field is BELOW the 4 rows of roll number bubbles

---

## OPTION 2: Name Field Higher Up

```json
{
  "name_box_x": 100.0,
  "name_box_y": 48.0,
  "name_box_width": 100.0,
  "name_box_height": 10.0
}
```
**Use if:** Name field is to the RIGHT of roll bubbles

---

## OPTION 3: Name After "Name:" Label (Far Right)

```json
{
  "name_box_x": 110.0,
  "name_box_y": 57.0,
  "name_box_width": 80.0,
  "name_box_height": 8.0
}
```
**Use if:** "Name:" label is on the left, actual name written on the right side

---

## OPTION 4: Name in Top Right Corner

```json
{
  "name_box_x": 130.0,
  "name_box_y": 50.0,
  "name_box_width": 70.0,
  "name_box_height": 10.0
}
```
**Use if:** Name field is in the upper right area

---

## OPTION 5: Manual Measurement

Looking at your sheet where it says:
```
Name: AZEEM ________________
```

Measure from the TOP-LEFT corner of the A4 sheet:

**To the START of "AZEEM" text:**
- Horizontal distance (left to right): ____ mm → This is name_box_x
- Vertical distance (top to bottom): ____ mm → This is name_box_y

**Width of the name field:**
- How wide is the area where name is written: ____ mm → This is name_box_width

**Height:**
- Usually 8-10mm is enough for one line

---

## HOW TO TEST EACH OPTION:

### Quick Test Method:

Edit `exam_templates/aptitude.json` with one option at a time:

```bash
# 1. Edit the JSON file with OPTION 1 coordinates
# 2. Save the file
# 3. Run test:
py test_with_your_sheet.py

# 4. Check the debug images:
#    - NAME_ROI_DEBUG.jpg (should show "AZEEM")
#    - OCR_LOCATION_DEBUG.jpg (green box should cover "AZEEM")

# 5. If wrong, try next option
```

---

## VISUAL GUIDE TO FIND COORDINATES:

Your sheet layout (estimated):

```
0mm    50mm   100mm  150mm  200mm
│      │      │      │      │
┌──────┴──────┴──────┴──────┴──────┐  ← 0mm (top)
│  Code: 8A                        │
│  RISE KRISHNA SAI...             │  ← ~10mm
├──────────────────────────────────┤
│  ⓪①②③④⑤⑥⑦⑧⑨                  │  ← 15-20mm
│  ⓪①②③④⑤⑥⑦⑧⑨                  │  ← 25-30mm
│  ⓪①②③④⑤⑥⑦⑧⑨                  │  ← 35-40mm
│  ⓪①②③④⑤⑥⑦⑧⑨                  │  ← 45-50mm
├──────────────────────────────────┤
│  Name: AZEEM_________ Section:__ │  ← 55-60mm ← NAME HERE?
│  Roll No:_______ Date:__/__/___  │  ← 65-70mm
├──────────────────────────────────┤
│  [Answer Bubbles]                │  ← 90mm+
└──────────────────────────────────┘

Estimate where "AZEEM" starts:
- X (left to right): Measure with ruler
- Y (top to bottom): Measure with ruler
```

---

## FASTEST WAY TO FIX:

**Method 1: Visual Designer**
```bash
py enhanced_omr_designer.py
```
1. Load template
2. Go to "OCR Boxes" tab
3. Move sliders while watching preview
4. When box covers "AZEEM", save!

**Method 2: Trial and Error**
1. Try OPTION 1
2. If wrong, try OPTION 2
3. Keep trying until NAME_ROI_DEBUG.jpg shows "AZEEM"

---

## TELL ME:

After running `py test_with_your_sheet.py`:

1. **What does NAME_ROI_DEBUG.jpg show?**
   - Does it show "AZEEM"?
   - Or something else?

2. **Where is the green box in OCR_LOCATION_DEBUG.jpg?**
   - Is it too high? Too low?
   - Too far left? Too far right?

3. **What did OCR extract?**
   - What text did it read?

With this info, I can calculate the EXACT coordinates needed!

---

## Current Template Coordinates:

```json
{
  "name_box_x": 55.0,
  "name_box_y": 57.0,
  "name_box_width": 85.0,
  "name_box_height": 9.0
}
```

If this is wrong, we need to adjust based on where the box actually appears in your debug image.

---

**IMPORTANT:** Save your OMR sheet image and run the test so we can see EXACTLY where the box is pointing!
