# 🎯 Visual OMR Configuration Guide

**Complete Guide to Customizing Your OMR Sheets with Visual Region Selection**

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Detailed Walkthrough](#detailed-walkthrough)
4. [Configuration Options](#configuration-options)
5. [Troubleshooting](#troubleshooting)
6. [Advanced Tips](#advanced-tips)

---

## Overview

The Visual OMR Configuration System allows you to create custom OMR sheets by simply **clicking and dragging** to mark regions on a sample sheet. No more manual coordinate entry!

### What You Can Configure:

1. **Roll Number Bubble Grid**
   - Position and size
   - Number of rows and columns
   - Bubble size and spacing
   - Auto-detected from your selection!

2. **Name OCR Box**
   - Handwritten name capture area
   - Position and dimensions

3. **Roll Number OCR Box**
   - Handwritten roll number capture area
   - Position and dimensions

4. **Answer Grid** (optional)
   - Answer bubbles region
   - Position and dimensions

---

## Quick Start

### Method 1: Using Ultra OMR Designer (Recommended)

1. **Open Ultra OMR Designer**
   ```
   Main Menu → Ultra OMR Designer
   ```

2. **Design Your Basic Layout**
   - Set header information
   - Configure question count
   - Adjust bubble settings

3. **Generate Preview PDF**
   - Click "Generate PDF" to see your design

4. **Launch Visual Region Selector**
   ```python
   # From Python (for integration)
   from region_selector import RegionSelectorDialog

   dialog = RegionSelectorDialog("path/to/generated_omr.pdf")
   if dialog.exec() == QDialog.DialogCode.Accepted:
       config = dialog.get_configuration()
       # Apply configuration...
   ```

5. **Mark Your Regions**
   - Click "Mark Roll Number Grid"
   - Click-drag over the roll number bubble area
   - System auto-detects rows, columns, bubble size!

   - Click "Mark Name Box"
   - Click-drag over the name writing line

   - Click "Mark Roll OCR Box"
   - Click-drag over roll number writing line

   - Click "Mark Answers Area" (optional)
   - Click-drag over answer bubbles region

6. **Apply Configuration**
   - Click "Apply Configuration"
   - All coordinates auto-populate!

7. **Save Template**
   ```
   File → Save Design As → my_custom_template.json
   ```

### Method 2: Standalone Region Selector

1. **Run the region selector directly**
   ```bash
   py region_selector.py
   ```

2. **Load your OMR image**
   - Click "Load OMR Image"
   - Select your PDF or image file

3. **Follow steps 5-7 from Method 1**

---

## Detailed Walkthrough

### Step 1: Prepare Your OMR Sheet Sample

**Option A: Generate from Designer**
- Design layout in Ultra OMR Designer
- Click "Generate PDF"
- Use generated PDF for configuration

**Option B: Use Existing Sheet**
- Scan a physical OMR sheet
- Or use an existing PDF/image template
- Ensure good quality (150+ DPI recommended)

### Step 2: Launch Visual Region Selector

The region selector window has three main areas:

```
┌─────────────────────────────────────────────────────────┐
│ [Load] [Zoom In] [Zoom Out] [Reset]                    │
├──────────────────────────┬──────────────────────────────┤
│                          │  SELECT REGION TYPE:         │
│                          │  [ Mark Roll Number Grid ]   │
│     OMR SHEET           │  [ Mark Name Box ]           │
│     IMAGE               │  [ Mark Roll OCR Box ]       │
│     (Click & Drag)      │  [ Mark Answers Area ]       │
│                          │                              │
│                          │  CURRENT SELECTION:          │
│                          │  [Info Display]              │
│                          │                              │
│                          │  [Clear] [Apply] [Cancel]    │
└──────────────────────────┴──────────────────────────────┘
```

### Step 3: Configure Roll Number Grid

**This is the most important region!**

1. Click **"Mark Roll Number Grid"** button (turns highlighted)

2. **Zoom in** to see roll number area clearly
   - Use "Zoom In" button or mouse wheel
   - Scroll to navigate

3. **Click and drag** to select the ENTIRE roll number grid area
   - Start from top-left corner of first bubble
   - Drag to bottom-right corner of last bubble
   - Include all rows and columns

4. **Release mouse** - System automatically:
   - Detects number of rows (e.g., 4 rows)
   - Detects number of columns (e.g., 10 columns)
   - Calculates average bubble size
   - Calculates horizontal spacing
   - Calculates vertical spacing

5. **Check the info panel** - Should show:
   ```
   Roll Number Grid:
     Position: (5.2, 25.4) mm
     Size: 48.3 × 28.7 mm
     Grid: 4 rows × 10 cols
     Bubble size: 2.5 mm
     Spacing H: 4.2 mm
     Spacing V: 5.1 mm
   ```

**Tips for Roll Grid:**
- Include ONLY the bubbles, not labels
- Make selection tight around actual bubbles
- If detection is wrong, clear and try again
- Zoom in for better precision

### Step 4: Configure Name OCR Box

1. Click **"Mark Name Box"** button

2. **Locate the name writing line** on your sheet

3. **Click and drag** over the entire name field
   - Include the full width for names
   - Include reasonable height (6-10mm typical)

4. **Info panel shows:**
   ```
   Name Box:
     Position: (70.5, 25.2) mm
     Size: 89.8 × 8.2 mm
   ```

### Step 5: Configure Roll Number OCR Box

1. Click **"Mark Roll OCR Box"** button

2. **Locate the roll number writing line**

3. **Click and drag** over the roll number field
   - Width should accommodate digits (30-50mm typical)
   - Height 6-10mm typical

4. **Info panel shows:**
   ```
   Roll OCR Box:
     Position: (70.5, 35.6) mm
     Size: 38.4 × 8.1 mm
   ```

### Step 6: Configure Answers Area (Optional)

1. Click **"Mark Answers Area"** button

2. **Click and drag** over the entire answer bubbles section
   - Include all columns
   - Include all question rows

3. **Info panel shows:**
   ```
   Answers Area:
     Position: (4.2, 55.8) mm
     Size: 198.6 × 230.4 mm
   ```

### Step 7: Apply and Save

1. **Review all configurations** in the info panel

2. Click **"Apply Configuration"**

3. **System returns configuration** to caller:
   ```json
   {
     "roll_grid": {
       "x": 5.2,
       "y": 25.4,
       "width": 48.3,
       "height": 28.7,
       "rows": 4,
       "cols": 10,
       "bubble_size_mm": 2.5,
       "spacing_h_mm": 4.2,
       "spacing_v_mm": 5.1
     },
     "name_ocr": {
       "x": 70.5,
       "y": 25.2,
       "width": 89.8,
       "height": 8.2
     },
     "roll_ocr": {
       "x": 70.5,
       "y": 35.6,
       "width": 38.4,
       "height": 8.1
     }
   }
   ```

4. **Save your template** with these coordinates

---

## Configuration Options

### Roll Number Grid Auto-Detection

The system uses **computer vision** to automatically detect:

#### Bubble Detection Algorithm:
```python
1. Convert selected region to grayscale
2. Apply Gaussian blur for noise reduction
3. Use Hough Circle Transform to detect bubbles
4. Cluster bubbles by Y position (rows)
5. Cluster bubbles by X position (columns)
6. Calculate average bubble diameter
7. Calculate average spacing (horizontal & vertical)
```

#### Parameters Detected:
- **Rows:** Number of distinct Y-clusters
- **Columns:** Number of distinct X-clusters
- **Bubble Size:** Average diameter of detected circles
- **H-Spacing:** Average X-distance between bubble centers
- **V-Spacing:** Average Y-distance between row centers

#### Fallback Behavior:
If auto-detection fails (< 10 bubbles detected):
- Rows: 4 (default)
- Columns: 10 (default)
- Bubble size: 2.5 mm
- H-spacing: 4.0 mm
- V-spacing: 5.0 mm

### Coordinate System

All coordinates use **millimeters** relative to **top-left corner** of A4 page:

```
A4 Paper: 210mm × 297mm

(0,0)────────────────X (210mm)
  │
  │  Your OMR Sheet
  │
  │
  Y
(297mm)
```

**Conversion Formula:**
```python
# Pixel to MM
mm_per_pixel = A4_WIDTH_MM / image_width_pixels
x_mm = pixel_x * mm_per_pixel
y_mm = pixel_y * mm_per_pixel

# For 150 DPI A4:
# Image size: ~1240 × 1754 pixels
# Scale: 0.169 mm/pixel
```

---

## Troubleshooting

### Issue: Grid auto-detection shows wrong row/column count

**Cause:** Bubbles not clearly detected

**Solutions:**
1. **Zoom in more** - Make bubbles clearly visible
2. **Tighter selection** - Select ONLY bubble area, not labels
3. **Better image quality** - Use higher DPI (200+ recommended)
4. **Manual override** - Edit rows/cols after detection

### Issue: Selection is too small/large

**Cause:** Incorrect drag motion

**Solutions:**
1. Click **"Clear Selection"**
2. **Zoom to appropriate level**
3. **Click at precise corner** of region
4. **Drag smoothly** to opposite corner
5. Release mouse

### Issue: Coordinates seem wrong

**Cause:** Image not in A4 dimensions

**Solutions:**
1. **Check source PDF** - Should be A4 (210×297mm)
2. **Regenerate with correct size** in designer
3. **Use letter size?** - Modify A4 constants in code

### Issue: Bubbles detected but wrong count

**Possible reasons:**
- Printed guides/lines mistaken as bubbles
- Bubble grid has missing/extra bubbles
- Selection includes non-bubble elements

**Solutions:**
- Select ONLY the actual bubble grid
- Exclude column/row labels
- Check for printing artifacts

---

## Advanced Tips

### Tip 1: Test Your Configuration

After applying configuration:
1. Save template
2. Generate a test PDF
3. Print and fill manually
4. Scan and process
5. Verify detection accuracy

### Tip 2: Template Reusability

Save configurations for different exam types:
```
exam_templates/
  ├── aptitude_4digit_roll.json    # 4-digit roll number
  ├── aptitude_6digit_roll.json    # 6-digit roll number
  ├── objective_100q.json          # 100 questions
  └── objective_160q.json          # 160 questions
```

### Tip 3: Bulk Configuration

For multiple similar templates:
1. Configure first template visually
2. Export configuration JSON
3. Modify JSON for variations
4. Import modified configs

### Tip 4: Coordinate Fine-Tuning

If auto-detection is close but not perfect:
1. Get initial coordinates visually
2. Note the pixel coordinates
3. Manually adjust in template JSON
4. Test and refine

### Tip 5: Different Paper Sizes

For non-A4 paper:
1. Modify constants in `region_selector.py`:
   ```python
   self.A4_WIDTH_MM = 215.9  # Letter width
   self.A4_HEIGHT_MM = 279.4  # Letter height
   ```
2. Or add paper size selection in UI

---

## Integration with Scanner

Once configured, your template contains all coordinates:

```json
{
  "name": "My Custom Exam",
  "total_questions": 120,
  "roll_grid_x": 5.2,
  "roll_grid_y": 25.4,
  "roll_grid_width": 48.3,
  "roll_grid_height": 28.7,
  "roll_grid_rows": 4,
  "roll_grid_cols": 10,
  "name_box_x": 70.5,
  "name_box_y": 25.2,
  "name_box_width": 89.8,
  "name_box_height": 8.2
  ...
}
```

**Scanner automatically:**
1. Loads template
2. Reads coordinates
3. Calculates pixel ROIs based on scan resolution
4. Applies to OMR detection
5. Processes with custom layout!

---

## Keyboard Shortcuts (Coming Soon)

- `Ctrl+O`: Load image
- `Ctrl++`: Zoom in
- `Ctrl+-`: Zoom out
- `Ctrl+0`: Reset zoom
- `1`: Select Roll Grid mode
- `2`: Select Name Box mode
- `3`: Select Roll OCR mode
- `4`: Select Answers mode
- `Esc`: Clear selection
- `Enter`: Apply configuration

---

## System Requirements

- **Python 3.8+**
- **PyQt6** - GUI framework
- **OpenCV** - Image processing
- **pdf2image** - PDF conversion
- **NumPy** - Numerical operations

**Installation:**
```bash
pip install PyQt6 opencv-python pdf2image numpy
```

---

## Support

For issues or questions:
1. Check troubleshooting section
2. Review configuration in template JSON
3. Test with sample sheets
4. Contact support with:
   - Template file
   - Sample OMR image
   - Error description

---

## Changelog

**Version 1.0.0** (2025-10-16)
- Initial release
- Visual region selection
- Auto-detection for roll grid
- Support for 4 region types
- A4 paper support
- PDF/image input

---

**Happy Configuring!** 🎉

Your OMR sheets are now fully customizable with zero manual coordinate entry!
