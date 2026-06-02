# 🚀 ROLL NUMBER GRID - QUICK START

## ⚡ 3-MINUTE SETUP GUIDE

---

## STEP 1: OPEN DESIGNER (30 seconds)

```bash
py enhanced_omr_designer.py
```

Click **"Roll No Grid"** tab at top

---

## STEP 2: SET NUMBER OF ROWS (30 seconds)

**Question:** How many digits in your roll number?

- Roll number `12345` → **5 rows**
- Roll number `A12345` → **6 rows**
- Roll number `2024CS001` → **9 rows**

Enter number → Click **"Update Grid"**

---

## STEP 3: SET CHARACTER SETS (1-2 minutes)

### FOR ALL NUMBERS (like 123456):

1. Click **first row** in table
2. Hold **Shift** + Click **last row** (selects all)
3. Click **"Quick Set"** button
4. Choose **"Digits (0-9)"**
5. ✅ Done!

---

### FOR MIXED (like A12345):

**Row 0 (Letter):**
1. Click **Row 0**
2. Click **"Quick Set"**
3. Choose **"Uppercase (A-Z)"**

**Rows 1-5 (Numbers):**
1. Click **Row 1**
2. Hold **Shift** + Click **Row 5**
3. Click **"Quick Set"**
4. Choose **"Digits (0-9)"**
5. ✅ Done!

---

### FOR CUSTOM (like CS2024):

1. Click **Row 0**
2. Click **"Build Charset"** button
3. Type: `CMEIB` (your department codes)
4. Click **OK**

Repeat for each row with custom characters.

---

## STEP 4: VERIFY (30 seconds)

Check the **"Grid Visualization"** panel on right:

```
Row 0: [A] [B] [C] ... [Z]
Row 1: [0] [1] [2] ... [9]
Row 2: [0] [1] [2] ... [9]
...
```

Does it look right? ✅ Great!

---

## STEP 5: SAVE TEMPLATE (30 seconds)

1. Click **"Export Template"**
2. Name it: `my_roll_grid.json`
3. Click **Save**

Now you can reuse this anytime!

---

## STEP 6: GENERATE SHEET (30 seconds)

1. Go to **"Sheet Layout"** tab
2. Click **"Generate Preview PDF"**
3. Check the PDF: `temp_ultra_preview.pdf`
4. ✅ Print and use!

---

## 🎯 COMMON PATTERNS - COPY & USE

### Pattern 1: All Numbers (123456)
- **Rows:** 6
- **All rows:** Quick Set → Digits (0-9)

### Pattern 2: Letter + Numbers (A12345)
- **Rows:** 6
- **Row 0:** Quick Set → Uppercase (A-Z)
- **Rows 1-5:** Quick Set → Digits (0-9)

### Pattern 3: Department Code (CSE001)
- **Rows:** 6
- **Row 0:** Build Charset → `CMEIB`
- **Row 1:** Build Charset → `SEEC`
- **Row 2:** Build Charset → `EEEI`
- **Rows 3-5:** Quick Set → Digits (0-9)

### Pattern 4: Year + Number (24001)
- **Rows:** 5
- **Row 0:** Build Charset → `234` (years: 2024, 2023, 2022)
- **Row 1:** Build Charset → `0123456789`
- **Rows 2-4:** Quick Set → Digits (0-9)

---

## ❌ ERROR FIXED: "NoneType object has no attribute 'setText'"

### Before:
- Clicking "Build Charset" without selecting row → CRASH ❌

### After (NOW):
- Shows warning: "Please select a row first" → User-friendly ✅
- Automatically creates table items if missing ✅

---

## 💡 PRO TIPS

1. **Always select row first** before "Build Charset"
2. **Test with sample data** before printing 100 sheets
3. **Save templates** for reuse
4. **Print one test sheet** first
5. **Check PDF preview** before printing

---

## 🆘 QUICK TROUBLESHOOTING

| Problem | Solution |
|---------|----------|
| "No row selected" error | Click a row in table first |
| Bubbles too small | Increase "Bubble Radius" to 8-10 |
| Can't see all characters | Reduce bubble size or spacing |
| Characters wrong | Check character set in table |
| PDF looks wrong | Regenerate PDF after changes |

---

## ✅ YOU'RE DONE!

**Total Time:** ~3 minutes

Your custom roll number grid is ready!

---

**Read full guide:** `ROLL_NUMBER_CUSTOM_GUIDE.md` for advanced features

**Happy Scanning! 📋**
