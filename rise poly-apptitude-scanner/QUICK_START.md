# 🚀 Quick Start Guide - Smart Scan OMR V2.0

## ✅ System Tested and Ready!

**Python Version**: 3.11.5 ✅
**All Tests**: 12/12 PASSED ✅
**Dependencies**: Installed ✅

---

## 🎯 Run the Application NOW

### Step 1: Open Terminal/Command Prompt
Navigate to the project folder:
```bash
cd "C:\Users\ridah\Downloads\rise poly-apptitude-scanner"
```

### Step 2: Launch the Application
```bash
py scanner_v2.py
```

### Step 3: Enter Demo License
When prompted, use this demo key:
```
DEMO-2025-TEST-0001
```

Other demo keys that work:
- `RISE-POLY-2025-MAIN`
- `TEST-TEST-TEST-TEST`

---

## 📋 First Time Setup (5 Minutes)

### 1️⃣ Configure Your Exam

Click **"⚙ Configure Exam"** button

**Basic Settings:**
- Exam Name: e.g., "Mid-Term 2025"
- Total Questions: e.g., 160

**Marking Scheme:**
- Marks for Correct: 1.0
- Marks for Wrong: 0.0 (or -0.25 for negative marking)
- Marks for Skipped: 0.0

**Sections (Auto-create PCM):**
Click **"Auto: PCM Sections"** for automatic setup:
- Physics: Q1-Q40
- Chemistry: Q41-Q80
- Maths: Q81-Q160

OR create custom sections manually!

### 2️⃣ Save as Template
Click **"Save as Template"** to reuse this configuration later

### 3️⃣ Upload Answer Key
- Click **"🔑 Upload Key"**
- Select your answer key OMR image/PDF
- System auto-detects answers

### 4️⃣ Upload Student Sheets
- Click **"📄 Upload Sheets"**
- Select one or more OMR images
- Supports PNG, JPG, PDF

### 5️⃣ Scan!
- Click **"▶ Scan All"**
- Watch real-time progress
- Cancel anytime if needed

### 6️⃣ Export Results
- Click **"💾 Export"** or press Ctrl+E
- Choose CSV (simple) or JSON (detailed)

---

## 🎨 Key Features to Try

### Custom Question Count
Not limited to 80/160!
- Set any number from 1 to 500
- Perfect for quizzes, tests, or full exams

### Negative Marking Support
Configure marking schemes like:
- **JEE Pattern**: +4, -1, 0
- **Simple**: +1, 0, 0
- **Your Choice**: Any values!

### Flexible Sections
Not just Physics, Chemistry, Maths!
- Create unlimited sections
- Custom ranges (e.g., Grammar: Q1-Q30)
- Color-coded for easy identification

### View Detailed Answers
- Select any student row
- Click **"👁 View Answers"**
- See question-by-question breakdown

### Template Management
- Save exam configurations
- Load with one click
- Perfect for recurring exams

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Ctrl+N | New Exam |
| Ctrl+O | Open Template |
| Ctrl+S | Save Template |
| Ctrl+K | Upload Answer Key |
| Ctrl+E | Export CSV |
| Ctrl+Shift+C | Configure Exam |
| F5 | Recalculate Scores |
| Ctrl+Q | Exit |

---

## 🔧 Troubleshooting

### Issue: License verification fails
**Solution**: Use demo key `DEMO-2025-TEST-0001`

### Issue: Roll numbers not detected
**Solution**:
1. Go to Tools → Debug ROI (Toggle)
2. Check if region is correct
3. Adjust coordinates in config.py if needed

### Issue: Wrong scores
**Solution**: Verify marking scheme in Configure Exam

### Issue: Application won't start
**Solution**: Check logs/omr_processing.log

---

## 📖 Full Documentation

For detailed information, see:
- **README_V2.md** - Complete user manual
- **MIGRATION_GUIDE.md** - V1 to V2 migration
- **TEST_REPORT.md** - Test results
- **REFACTORING_SUMMARY.md** - What's new

---

## 🎯 Example: Standard 160-Question PCM Exam

```
1. Run: py scanner_v2.py
2. License: DEMO-2025-TEST-0001
3. Configure Exam:
   - Name: "Semester Final 2025"
   - Questions: 160
   - Marks: +1, 0, 0
   - Click "Auto: PCM Sections"
4. Save Template: "PCM_Standard_160.json"
5. Upload answer key
6. Upload student sheets
7. Scan All
8. Export CSV
```

---

## 🎯 Example: Custom Language Test (100 Questions)

```
1. Run: py scanner_v2.py
2. License: DEMO-2025-TEST-0001
3. Configure Exam:
   - Name: "English Proficiency Test"
   - Questions: 100
   - Marks: +1, 0, 0
   - Add Section: Grammar (Q1-Q30)
   - Add Section: Vocabulary (Q31-Q60)
   - Add Section: Comprehension (Q61-Q100)
4. Save Template: "English_Test_100.json"
5. Continue as above...
```

---

## 🎯 Example: JEE Pattern with Negative Marking

```
1. Run: py scanner_v2.py
2. License: DEMO-2025-TEST-0001
3. Configure Exam:
   - Name: "JEE Mock Test"
   - Questions: 90
   - Marks: +4, -1, 0  ← Negative marking!
   - Sections:
     - Physics (Q1-Q30)
     - Chemistry (Q31-Q60)
     - Maths (Q61-Q90)
4. Save Template: "JEE_Mock_90.json"
5. Continue as above...
```

---

## 💡 Pro Tips

1. **Always save templates** for your common exam types
2. **Use demo mode** for testing before real exams
3. **Enable Debug ROI** if detection issues occur
4. **Check logs** if something goes wrong
5. **Backup templates** to cloud/network drive

---

## 🎉 You're Ready!

The system is fully tested and operational. Run it now:

```bash
py scanner_v2.py
```

**Need help?** Check README_V2.md or TEST_REPORT.md

**Found a bug?** Check logs/omr_processing.log

---

**Enjoy your new powerful OMR scanner! 🚀**

**Rise Krishna Sai Polytechnic**
