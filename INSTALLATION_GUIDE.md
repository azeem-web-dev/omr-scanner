# Installation Guide - Smart Scan OMR System v2.0

## Quick Start

### Step 1: Install Core Dependencies

Install the required packages:

```bash
pip install PyQt6 opencv-python numpy pandas scikit-learn Pillow cryptography reportlab matplotlib seaborn
```

Or use the requirements file (installs only core dependencies):

```bash
pip install -r requirements.txt
```

### Step 2: Test the Application

```bash
python scanner_v2.py
```

The application should launch successfully!

---

## Optional Features Installation

### 🎨 OCR Handwriting Recognition (Optional)

**What it does:** Automatically detect handwritten names and roll numbers from OMR sheets

**Installation:**

```bash
pip install easyocr torch torchvision
```

**Note:**
- First run will download ~500MB of language models
- Requires 2-3 GB free disk space
- Works without GPU (CPU mode)

**To enable in requirements.txt:**
- Open `requirements.txt`
- Uncomment lines 28-30 (easyocr, torch, torchvision)
- Run: `pip install -r requirements.txt`

### 🌐 Student Portal (Optional)

**What it does:** Web-based interface for students to view their exam results online

**Installation:**

```bash
pip install fastapi uvicorn requests python-multipart
```

**To enable in requirements.txt:**
- Open `requirements.txt`
- Uncomment lines 20-23 (fastapi, uvicorn, requests, python-multipart)
- Run: `pip install -r requirements.txt`

**Usage:**
1. Start the API server: `python api_server.py`
2. Students can access: `http://localhost:8000/student_portal.html`

### 📄 PDF Support (Optional)

**What it does:** Scan OMR sheets directly from PDF files

**Installation:**

1. Install Python package:
```bash
pip install pdf2image
```

2. Install Poppler (system dependency):

**Windows:**
- Download from: https://github.com/oschwartz10612/poppler-windows/releases
- Extract and add `bin` folder to PATH

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**Mac:**
```bash
brew install poppler
```

---

## Installation Commands Summary

### Install Everything (All Features)

```bash
# Core + Analytics (Required)
pip install PyQt6 opencv-python numpy pandas scikit-learn Pillow cryptography reportlab matplotlib seaborn

# OCR (Optional)
pip install easyocr torch torchvision

# Student Portal (Optional)
pip install fastapi uvicorn requests python-multipart

# PDF Support (Optional)
pip install pdf2image
# + Install poppler (see above)
```

### One-Line Install (Core Only)

```bash
pip install PyQt6 opencv-python numpy pandas scikit-learn Pillow cryptography reportlab matplotlib seaborn
```

---

## Verification

### Check Installation

Run this command to verify all modules import correctly:

```bash
python -c "import config; import license_system; import dialogs; import models; import omr_processor; print('✅ All modules imported successfully!')"
```

### Check OCR Installation

```bash
python -c "import easyocr; print('✅ EasyOCR installed successfully!')"
```

### Check Portal Installation

```bash
python -c "import fastapi; import uvicorn; print('✅ FastAPI installed successfully!')"
```

---

## System Requirements

### Minimum Requirements:
- **OS:** Windows 10/11, Linux, macOS
- **Python:** 3.8 or higher
- **RAM:** 4 GB
- **Disk Space:** 2 GB (5 GB with OCR models)
- **CPU:** Dual-core processor

### Recommended:
- **Python:** 3.10 or higher
- **RAM:** 8 GB or more
- **CPU:** Quad-core processor
- **Disk Space:** 10 GB (for large batches)

---

## Troubleshooting

### "No module named 'PyQt6'"

**Solution:**
```bash
pip install PyQt6
```

### "No module named 'cv2'"

**Solution:**
```bash
pip install opencv-python
```

### "EasyOCR not available"

**This is normal if OCR is not installed.** The application will work fine without OCR.

To enable OCR:
```bash
pip install easyocr torch torchvision
```

### "ImportError: DLL load failed" (Windows)

**Solution:**
Install Visual C++ Redistributable from:
https://aka.ms/vs/17/release/vc_redist.x64.exe

### PyQt6 Installation Fails

**Solution:**
```bash
# Try upgrading pip first
python -m pip install --upgrade pip

# Then install PyQt6
pip install PyQt6
```

### Torch Installation is Slow

**This is normal.** Torch packages are large (~700MB). Be patient.

For faster CPU-only installation:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

---

## Virtual Environment (Recommended)

Using a virtual environment keeps dependencies isolated:

### Create Virtual Environment

```bash
# Create venv
python -m venv omr_env

# Activate (Windows)
omr_env\Scripts\activate

# Activate (Linux/Mac)
source omr_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Deactivate Virtual Environment

```bash
deactivate
```

---

## Platform-Specific Notes

### Windows
- Make sure Python is added to PATH
- Use `py` instead of `python` if command not found
- Administrator rights may be needed for some installations

### Linux
- Install system dependencies first:
```bash
sudo apt-get update
sudo apt-get install python3-pip python3-dev libopencv-dev
```

### macOS
- Use Homebrew to install Python:
```bash
brew install python@3.10
```

---

## Post-Installation Steps

### 1. Generate License Key

Run the license generator:
```bash
python license_system.py
```

### 2. Configure Settings

Edit `config.py` to customize:
- Organization name
- Default exam settings
- Roll number format
- Bubble detection parameters

### 3. Test with Sample Sheets

1. Open the application: `python scanner_v2.py`
2. Go to **Templates → Advanced OMR Designer**
3. Generate a sample OMR sheet
4. Print and fill it with a dark pen
5. Scan using your scanner/phone
6. Upload to the application and test

---

## Updating Dependencies

To update all packages to latest versions:

```bash
pip install --upgrade -r requirements.txt
```

To update a specific package:

```bash
pip install --upgrade PyQt6
```

---

## Uninstallation

To remove all installed packages:

```bash
pip uninstall -r requirements.txt -y
```

Or delete the virtual environment folder if used:

```bash
# Deactivate first
deactivate

# Delete folder
rm -rf omr_env  # Linux/Mac
rmdir /s omr_env  # Windows
```

---

## Getting Help

If you encounter issues:

1. **Check Python Version:**
   ```bash
   python --version
   ```
   Should be 3.8 or higher

2. **Check Pip Version:**
   ```bash
   pip --version
   ```
   Should be 20.0 or higher

3. **Check Installed Packages:**
   ```bash
   pip list
   ```

4. **Review Error Logs:**
   - Check `logs/omr_processing.log`
   - Check `logs/scanner.log`

5. **Common Solutions:**
   - Upgrade pip: `python -m pip install --upgrade pip`
   - Reinstall package: `pip uninstall <package> && pip install <package>`
   - Clear pip cache: `pip cache purge`

---

## Feature Matrix

| Feature | Core Install | With OCR | With Portal | Full Install |
|---------|-------------|----------|-------------|--------------|
| OMR Scanning | ✅ | ✅ | ✅ | ✅ |
| Answer Key Upload | ✅ | ✅ | ✅ | ✅ |
| Results Export (CSV/JSON) | ✅ | ✅ | ✅ | ✅ |
| Analytics & Reports | ✅ | ✅ | ✅ | ✅ |
| Checkpoints & Resume | ✅ | ✅ | ✅ | ✅ |
| Handwriting Recognition | ❌ | ✅ | ❌ | ✅ |
| Student Web Portal | ❌ | ❌ | ✅ | ✅ |
| PDF Scanning | Optional | Optional | Optional | Optional |

---

## Next Steps

After installation:

1. ✅ Read the [User Manual](USER_MANUAL.md) (if available)
2. ✅ Review [Student Portal Guide](STUDENT_PORTAL_README.md) (if using portal)
3. ✅ Try the sample templates in the Templates menu
4. ✅ Configure your exam settings in Exam → Configure
5. ✅ Test with a small batch before large-scale scanning

---

## License

Smart Scan OMR System v2.0
Rise Krishna Sai Polytechnic

© 2024 All Rights Reserved
