# Quick Start Guide - Visual OMR Configuration

## 🚀 5-Minute Setup

### Step 1: Open Ultra OMR Designer (30 seconds)
```
Launch application → Click "Ultra OMR Designer" button
```

### Step 2: Design Basic Layout (2 minutes)
1. Set exam name: "My Custom Exam"
2. Set question count: e.g., 120
3. Configure sections if needed
4. Click "Generate PDF" to preview

### Step 3: Launch Visual Configurator (10 seconds)
```
Click the "🎯 Visual Region Configurator" button
```

### Step 4: Mark Roll Number Grid (1 minute)
1. **Click** "Mark Roll Number Grid" button
2. **Zoom in** to roll number area (use Zoom In button or mouse wheel)
3. **Click-drag** from top-left corner to bottom-right corner of bubble grid
4. **Release** - System auto-detects:
   - Number of rows (e.g., 4)
   - Number of columns (e.g., 10)
   - Bubble size (e.g., 2.5mm)
   - Spacing (horizontal and vertical)
5. **Check** the info panel to verify detected parameters

### Step 5: Mark Name & Roll OCR Boxes (1 minute)
1. Click "Mark Name Box"
2. Click-drag over the name writing line
3. Click "Mark Roll OCR Box"
4. Click-drag over roll number writing line

### Step 6: Apply & Save (30 seconds)
1. Click "Apply Configuration"
2. All coordinates auto-populate in designer
3. Save: `File → Save Design As → my_template.json`

### Step 7: Use in Scanner (Instant!)
```
Main Scanner → Load Template → Select "my_template.json"
```

**Done!** Your scanner will now use the custom coordinates automatically!

---

## 📋 What Gets Auto-Detected

When you mark the roll number grid, the system automatically calculates:

✅ **Number of rows** (e.g., 4 for 4-digit roll numbers)
✅ **Number of columns** (e.g., 10 for digits 0-9)
✅ **Bubble diameter** (in millimeters)
✅ **Horizontal spacing** (between bubble centers)
✅ **Vertical spacing** (between rows)
✅ **Grid position** (X, Y coordinates in mm)
✅ **Grid size** (width and height in mm)

All measurements are stored in millimeters for portability across different DPI settings.

---

## 🎯 Tips for Best Results

### For Accurate Detection:
1. **Zoom in closely** - Make bubbles clearly visible (at least 20-30 pixels diameter)
2. **Select tightly** - Include ONLY the actual bubble area, not labels or text
3. **Select completely** - Make sure all rows and columns are included
4. **Check info panel** - Verify row/col count matches your sheet
5. **Good quality PDF** - Use 150+ DPI for best results

### If Detection Fails:
- **Try again** - Click "Clear Selection" and mark more precisely
- **Zoom more** - Get closer to the bubbles
- **Check PDF quality** - Ensure bubbles are clearly visible
- **Manual override** - Edit row/col values after detection if needed

---

## 🔍 Troubleshooting

### Problem: Wrong number of rows/columns detected
**Solution:**
1. Clear selection
2. Zoom in more
3. Select ONLY the bubble grid (exclude labels)
4. Make sure selection includes all bubbles

### Problem: Selection too small/large
**Solution:**
1. Click "Clear Selection"
2. Click at the precise corner of the first bubble
3. Drag smoothly to the opposite corner
4. Release mouse

### Problem: Coordinates seem incorrect
**Solution:**
1. Verify PDF is A4 size (210×297mm)
2. Regenerate PDF if needed
3. Check that bubbles are circular and clear

---

## 📁 File Locations

**Templates:** `exam_templates/my_template.json`
**User Guide:** `VISUAL_CONFIGURATION_GUIDE.md`
**Technical Docs:** `VISUAL_CONFIGURATOR_IMPLEMENTATION.md`
**Complete Summary:** `IMPLEMENTATION_COMPLETE.md`
**Integration Tests:** `test_dynamic_coordinates.py`

---

## 🧪 Test Your Configuration

After saving your template, you can test it:

```bash
# Run integration tests
py test_dynamic_coordinates.py

# Expected output:
# ALL TESTS PASSED!
# - ROI calculation ✓
# - Serialization ✓
# - Dynamic detection ✓
# - End-to-end workflow ✓
```

---

## 💡 Example Configurations

### Standard 4-Digit Roll Number (4 rows × 10 columns)
```
Position: (5mm, 25mm)
Size: 50mm × 30mm
Grid: 4 rows × 10 columns
Bubble size: 2.5mm
```

### 6-Digit Roll Number (6 rows × 10 columns)
```
Position: (5mm, 20mm)
Size: 50mm × 45mm
Grid: 6 rows × 10 columns
Bubble size: 2.5mm
```

### 12-Column Grid (for 0-11 range)
```
Position: (5mm, 25mm)
Size: 60mm × 30mm
Grid: 4 rows × 12 columns
Bubble size: 2.3mm
```

---

## 🎓 How It Works (Simple Explanation)

1. **You mark the area** - Click and drag to select the roll number grid
2. **Computer vision detects bubbles** - Uses Hough Circle Transform
3. **Calculates parameters** - Counts rows/columns, measures size/spacing
4. **Stores in template** - Saves all coordinates in millimeters
5. **Scanner uses coordinates** - Automatically applies to all scanned sheets

**No manual coordinate entry needed!** Just point and click!

---

## ✅ Verification Checklist

Before using your template in production:

- [ ] Roll number grid marked correctly
- [ ] Row/column count matches your sheet (check info panel)
- [ ] Name box marked (if using OCR)
- [ ] Roll OCR box marked (if using OCR)
- [ ] Configuration applied to designer
- [ ] Template saved successfully
- [ ] Template loads in scanner without errors
- [ ] Test with a few sample sheets first

---

## 🚨 Important Notes

⚠️ **Paper Size:** Currently optimized for A4 (210×297mm)
⚠️ **Bubble Shape:** Works best with circular bubbles
⚠️ **Print Quality:** Requires clear, high-contrast printing
⚠️ **Alignment:** Sheet should be relatively straight (minor skew OK)

---

## 📞 Need Help?

1. **Check:** `VISUAL_CONFIGURATION_GUIDE.md` - Detailed walkthrough
2. **Check:** `VISUAL_CONFIGURATOR_IMPLEMENTATION.md` - Technical details
3. **Check:** Troubleshooting section in user guide
4. **Test:** Run `py test_dynamic_coordinates.py` to verify system

---

## 🎉 You're Ready!

That's it! You can now create custom OMR sheet layouts visually without any manual coordinate calculations.

**Happy Scanning!** 📄✅
