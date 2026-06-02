# app.py — Smart Scan By High-Flyer solutions
import sys
import os
import cv2
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
import requests
from datetime import datetime, timezone

from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QTextEdit, QMessageBox, QLineEdit, QSpacerItem, QSizePolicy,
    QComboBox, QProgressBar, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QDialogButtonBox, QFormLayout
)
from PyQt6.QtGui import QPixmap, QImage, QFont, QColor, QBrush, QIcon
from PyQt6.QtCore import Qt

# Optional PDF support
try:
    from pdf2image import convert_from_path
    PDF_AVAILABLE = True
except Exception:
    PDF_AVAILABLE = False

# ---------- Settings ----------
PDF_DPI = 150
MAX_PREVIEW_WIDTH = 1100
MAX_IMAGE_DIM = 4000
PROCESSING_SIZE = (1800, 1600)

# Subject colors (brighter for dark theme / better contrast)
# Chosen to be vivid on the dark background so table values and labels are clear
COLOR_MATH = QColor(0, 150, 255)     # vivid cyan-blue for Maths
COLOR_PHYS = QColor(255, 140, 0)     # bright orange for Physics
COLOR_CHEM = QColor(0, 200, 83)      # bright green for Chemistry
COLOR_TOPPER_BG = QColor(10, 35, 90)  # dark navy highlight for topper (better in dark theme)

# License file and Supabase settings (environment variables override these defaults)
# NOTE: For production, prefer setting SUPABASE_URL / SUPABASE_KEY as environment variables
# instead of hard‑coding. The provided key is an anon public key.
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://upgmlwoqccdpecybciax.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InVwZ21sd29xY2NkcGVjeWJjaWF4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTU5NjAwNDgsImV4cCI6MjA3MTUzNjA0OH0.-4JWEe4j2i_58eX372SzUAQ4rYCYsnDVWPZeyOilXXg")
LICENSE_CACHE_FILE = os.path.join(os.getcwd(), ".license_cache")

# ---------- OMR functions (kept from your logic) ----------
def extract_rollno_digits(image, roi_coords, roi_size=(680, 360), area_thresh=50, aspect_ratio_range=(0.5, 1.6)):
    x1, y1, x2, y2 = roi_coords
    rollno = image[y1:y2, x1:x2]
    rollno = cv2.resize(rollno, roi_size)

    gray = cv2.cvtColor(rollno, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    bubbled_contours = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > area_thresh:
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = float(w) / h
            if aspect_ratio_range[0] < aspect_ratio < aspect_ratio_range[1]:
                bubbled_contours.append(cnt)

    bubbles = []
    for cnt in bubbled_contours:
        x, y, w, h = cv2.boundingRect(cnt)
        cx = x + w // 2
        cy = y + h // 2
        mask = np.zeros(thresh.shape, dtype=np.uint8)
        cv2.drawContours(mask, [cnt], -1, 255, -1)
        fill_val = cv2.countNonZero(mask & thresh)
        bubbles.append({'cnt': cnt, 'cx': cx, 'cy': cy, 'fill': fill_val})

    if len(bubbles) < 30:
        return None

    cy_array = np.array([[b['cy']] for b in bubbles])
    kmeans_row = KMeans(n_clusters=6, n_init=10, random_state=42).fit(cy_array)
    row_labels = kmeans_row.labels_
    row_centers = kmeans_row.cluster_centers_.flatten()

    cx_array = np.array([[b['cx']] for b in bubbles])
    kmeans_col = KMeans(n_clusters=10, n_init=10, random_state=42).fit(cx_array)
    col_labels = kmeans_col.labels_
    col_centers = kmeans_col.cluster_centers_.flatten()

    for i, b in enumerate(bubbles):
        b['row'] = row_labels[i]
        b['col'] = col_labels[i]

    row_order = np.argsort(row_centers)
    col_order = np.argsort(col_centers)

    grid = [[None for _ in range(10)] for _ in range(6)]
    for b in bubbles:
        row_idx = np.where(row_order == b['row'])[0][0]
        col_idx = np.where(col_order == b['col'])[0][0]
        grid[row_idx][col_idx] = b

    roll_digits = []
    for row_idx in range(6):
        max_fill = -1
        digit = None
        for col_idx in range(10):
            b = grid[row_idx][col_idx]
            if b and b['fill'] > max_fill:
                max_fill = b['fill']
                digit = col_idx
        roll_digits.append(str(digit) if digit is not None else '?')

    return ''.join(roll_digits)


def detect_answers(image, roi_coords):
    x1, y1, x2, y2 = roi_coords
    roi = image[y1:y2, x1:x2]

    height, width = roi.shape[:2]
    crop_width = int(width * 0.25)
    all_answers = []
    option_labels = ['A', 'B', 'C', 'D']

    for block in range(4):
        x_start = block * crop_width
        roi_img = roi[:, x_start:x_start+crop_width]

        gray = cv2.cvtColor(roi_img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        bubble_contours = []
        for c in contours:
            area = cv2.contourArea(c)
            if 300 < area < 5000:
                perimeter = cv2.arcLength(c, True)
                circularity = 4 * np.pi * (area / (perimeter * perimeter)) if perimeter > 0 else 0
                if circularity > 0.5:
                    bubble_contours.append(c)

        bubbles = []
        for c in bubble_contours:
            x, y, w, h = cv2.boundingRect(c)
            bubbles.append({'rect': (x, y, w, h), 'cx': x + w // 2, 'cy': y + h // 2})

        bubbles.sort(key=lambda b: b['cy'])
        row_groups = []
        for b in bubbles:
            placed = False
            for row in row_groups:
                if abs(row[0]['cy'] - b['cy']) < 25:
                    row.append(b)
                    placed = True
                    break
            if not placed:
                row_groups.append([b])

        for row in row_groups:
            row_sorted = sorted(row, key=lambda b: b['cx'])
            pixel_counts = []
            for b in row_sorted:
                x, y, w, h = b['rect']
                bubble_roi = thresh[y:y+h, x:x+w]
                pixel_counts.append(cv2.countNonZero(bubble_roi))

            if len(row) == 4:
                sorted_counts = sorted(pixel_counts, reverse=True)
                if len(sorted_counts) > 1 and (sorted_counts[0] - sorted_counts[1]) < (0.10 * sorted_counts[0]):
                    selected = 'NULL'
                else:
                    selected = option_labels[pixel_counts.index(max(pixel_counts))]
                all_answers.append(selected)

    return all_answers

# ---------- Utilities ----------
def clamp_image_size(img_bgr, max_dim=MAX_IMAGE_DIM):
    h, w = img_bgr.shape[:2]
    if max(h, w) <= max_dim:
        return img_bgr
    scale = max_dim / float(max(h, w))
    new_w = int(w * scale)
    new_h = int(h * scale)
    return cv2.resize(img_bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)


def qpixmap_from_bgr_preview(img_bgr, max_width=MAX_PREVIEW_WIDTH):
    h, w = img_bgr.shape[:2]
    if w > max_width:
        scale = max_width / float(w)
        img_bgr = cv2.resize(img_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    h2, w2, _ = img_rgb.shape
    qimg = QImage(img_rgb.data, w2, h2, 3 * w2, QImage.Format.Format_RGB888)
    return QPixmap.fromImage(qimg)


# Choose best foreground (black or white) against a background QColor for readable contrast
def best_foreground_for_bg(bg: QColor) -> QColor:
    try:
        r, g, b = bg.red(), bg.green(), bg.blue()
    except Exception:
        return QColor(240, 247, 242)
    # Perceived luminance (simple): use weighted sum
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    return QColor(0, 0, 0) if lum > 150 else QColor(255, 255, 255)

# ---------- License dialog ----------
class LicenseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("License Verification")
        self.setModal(True)
        self.license_key = None

        layout = QFormLayout()
        self.info = QLabel("Enter your license key to continue.")
        self.info.setWordWrap(True)
        self.input = QLineEdit()
        self.input.setPlaceholderText("XXXX-XXXX-XXXX-XXXX")
        layout.addRow(self.info)
        layout.addRow("License Key:", self.input)

        # stronger red for license errors
        self.status = QLabel("")
        self.status.setStyleSheet("color:#ff5252; font-weight:600")
        layout.addRow(self.status)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.attempt_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.setLayout(layout)
        self.resize(420, 180)

    def attempt_accept(self):
        key = self.input.text().strip()
        if not key:
            self.status.setText("Key required.")
            return
        ok, msg = verify_license_remote(key)
        if ok:
            self.license_key = key
            cache_license(key)
            self.accept()
        else:
            self.status.setText(msg or "Invalid key")

# --- License helpers ---
def cache_license(key):
    try:
        with open(LICENSE_CACHE_FILE, 'w', encoding='utf-8') as f:
            f.write(key)
    except Exception:
        pass

def read_cached_license():
    if os.path.exists(LICENSE_CACHE_FILE):
        try:
            with open(LICENSE_CACHE_FILE, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception:
            return None
    return None

def verify_license_remote(key: str):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return False, "Server config missing (SUPABASE_URL / SUPABASE_KEY)."
    try:
        # REST endpoint pattern: {url}/rest/v1/{table}?select=*&license_key=eq.KEY
        url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/licenses"
        params = {
            'select': 'id,license_key,active,expires_at,meta',
            'license_key': f"eq.{key}"
        }
        headers = {
            'apikey': SUPABASE_KEY,
            'Authorization': f"Bearer {SUPABASE_KEY}",
            'Accept': 'application/json'
        }
        r = requests.get(url, headers=headers, params=params, timeout=10)
        if r.status_code != 200:
            return False, f"Server error {r.status_code}"
        data = r.json()
        if not data:
            return False, "License not found"
        row = data[0]
        if not row.get('active', False):
            return False, "License inactive"
        exp = row.get('expires_at')
        if exp:
            try:
                # Supabase returns timestamptz; parse basic form
                dt = datetime.fromisoformat(exp.replace('Z', '+00:00'))
                if dt < datetime.now(timezone.utc):
                    return False, "License expired"
            except Exception:
                pass
        return True, "OK"
    except requests.exceptions.RequestException as e:
        return False, f"Network error: {e}" 
    except Exception as e:
        return False, str(e)

# ---------- Main App ----------
class OMRApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Scan By High Flyer Solutions")
        self.setMinimumSize(900, 680)
        self.resize(1200, 840)

        # data
        self.processing_queue = []
        self.answer_key = []
        self.results = []
        self.key_image = None
        self.student_preview_image = None

        # scaling params
        self.base_width = 1200
        self.base_height = 820
        self.base_font_pt = 12
        self.min_font = 10
        self.max_font = 24

        self._build_ui()
        self._apply_theme()
        self._apply_scaling(initial=True)

    def _build_ui(self):
        # --- Fixed header banner ---
        self.header_bar = QWidget()
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(12, 10, 12, 10)
        header_layout.setSpacing(12)

        self.logo_label = QLabel()
        self.logo_label.setFixedHeight(80)
        self.logo_label.setScaledContents(True)
        wlogo_path = os.path.join(os.getcwd(), "logo.jpg")
        logo_path = os.path.join(os.getcwd(), "logo.jpg")
        chosen_logo = wlogo_path if os.path.exists(wlogo_path) else logo_path if os.path.exists(logo_path) else None
        if chosen_logo:
            pix = QPixmap(chosen_logo)
            if not pix.isNull():
                scaled = pix.scaledToHeight(80, Qt.TransformationMode.SmoothTransformation)
                self.logo_label.setPixmap(scaled)
                try:
                    self.setWindowIcon(QIcon(chosen_logo))
                except Exception:
                    pass
        else:
            self.logo_label.setText("")
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_text_wrap = QVBoxLayout()
        self.academy_title = QLabel("Nakshatra IIT JEE Academy")
        self.academy_title.setObjectName("academyTitle")
        self.academy_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.academy_title.setStyleSheet("color: #1976d2; font-size: 32px; font-weight: bold;")
        self.academy_subtitle = QLabel("Exam Evaluation System")
        self.academy_subtitle.setObjectName("academySubtitle")
        self.academy_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.academy_subtitle.setStyleSheet("color: #555; font-size: 18px;")
        header_text_wrap.addWidget(self.academy_title)
        header_text_wrap.addWidget(self.academy_subtitle)
        header_layout.addWidget(self.logo_label)
        header_layout.addLayout(header_text_wrap)
        header_layout.addItem(QSpacerItem(12, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        self.header_bar.setLayout(header_layout)
        self.header_bar.setObjectName("headerBar")

        # --- Controls row ---
        self.exam_combo = QComboBox()
        self.exam_combo.addItems(["Long-Term (160 Q)", "Short-Term (80 Q)"])

        self.btn_upload_key = QPushButton("Upload Key")
        self.btn_upload_key.clicked.connect(self.upload_answer_key)

        self.btn_clear_key = QPushButton("Clear Key")
        self.btn_clear_key.clicked.connect(self.clear_answer_key)
        self.btn_clear_key.setStyleSheet("background-color: #ff6b6b; color: white;")

        self.btn_upload = QPushButton("Upload Images ")
        self.btn_upload.clicked.connect(self.upload_files)

        self.show_roll_roi = False
        self.btn_toggle_roll = QPushButton("Deb-Roll Off")
        self.btn_toggle_roll.setCheckable(True)
        self.btn_toggle_roll.toggled.connect(self._toggle_roll_roi)

        self.btn_scan = QPushButton("Scan All")
        self.btn_scan.clicked.connect(self.scan_all)

        self.btn_export = QPushButton("Export CSV")
        self.btn_export.clicked.connect(self.export_csv)

        self.btn_view_answers = QPushButton("View Answers")
        self.btn_view_answers.clicked.connect(self.view_answers_for_selected)

        self.btn_recalc = QPushButton("Recalculate Scores")
        self.btn_recalc.clicked.connect(self.recalculate_scores)

        top_controls = QHBoxLayout()
        exam_label = QLabel("Exam:")
        top_controls.addWidget(exam_label)
        top_controls.addWidget(self.exam_combo)
        top_controls.addItem(QSpacerItem(12, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        top_controls.addWidget(self.btn_upload_key)
        top_controls.addWidget(self.btn_clear_key)
        top_controls.addWidget(self.btn_upload)
        top_controls.addWidget(self.btn_toggle_roll)
        top_controls.addWidget(self.btn_scan)
        top_controls.addWidget(self.btn_recalc)
        top_controls.addWidget(self.btn_export)
        top_controls.addWidget(self.btn_view_answers)

        # --- Preview Section ---
        preview_container = QWidget()
        preview_layout = QHBoxLayout()
        preview_layout.setContentsMargins(0, 0, 0, 0)
        preview_layout.setSpacing(10)

        key_preview_layout = QVBoxLayout()
        key_preview_label = QLabel("Answer Key Preview")
        key_preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_key = QLabel("Upload Answer Key OMR")
        self.preview_key.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_key.setMinimumHeight(360)
        self.preview_key.setObjectName("previewArea")
        key_preview_layout.addWidget(key_preview_label)
        key_preview_layout.addWidget(self.preview_key)

        student_preview_layout = QVBoxLayout()
        student_preview_label = QLabel("Current Sheet Preview")
        student_preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_student = QLabel("Upload student sheets")
        self.preview_student.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_student.setMinimumHeight(360)
        self.preview_student.setObjectName("previewArea")
        student_preview_layout.addWidget(student_preview_label)
        student_preview_layout.addWidget(self.preview_student)

        preview_layout.addLayout(key_preview_layout)
        preview_layout.addLayout(student_preview_layout)
        preview_container.setLayout(preview_layout)

        self.status = QLabel("Status: Waiting")
        self.key_input = QTextEdit()
        self.key_input.setPlaceholderText("Manual Answer Key: Enter comma-separated answers (A,B,C,D...) or upload OMR key above. Example: A,B,C,D,A,B...")
        self.key_input.setFixedHeight(80)

        self.result_table = QTableWidget(0, 5)
        self.result_table.setHorizontalHeaderLabels(["Roll No", "Total Score", "Physics", "Chemistry", "Maths"])
        header = self.result_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.result_table.verticalHeader().setVisible(False)
        self.result_table.setSelectionBehavior(self.result_table.SelectionBehavior.SelectRows)
        self.result_table.setEditTriggers(self.result_table.EditTrigger.DoubleClicked | self.result_table.EditTrigger.EditKeyPressed)
        self.result_table.cellClicked.connect(self.on_table_click)
        self.result_table.cellChanged.connect(self.on_cell_changed)

        self._bulk_updating = False

        self.subj_row = QHBoxLayout()
        self.math_big = QLabel("Maths: -")
        self.phy_big = QLabel("Physics: -")
        self.chem_big = QLabel("Chemistry: -")
        for lbl in (self.phy_big, self.chem_big, self.math_big):
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("border:1px solid #355c48; border-radius:6px; padding:8px;")
        self.subj_row.addWidget(self.phy_big)
        self.subj_row.addWidget(self.chem_big)
        self.subj_row.addWidget(self.math_big)

        self.roll_label = QLabel("Last Roll:")
        self.roll_value = QLineEdit(); self.roll_value.setReadOnly(True)
        self.score_label = QLabel("Last Score:")
        self.score_value = QLineEdit(); self.score_value.setReadOnly(True)
        bottom_row = QHBoxLayout()
        bottom_row.addWidget(self.roll_label)
        bottom_row.addWidget(self.roll_value)
        bottom_row.addItem(QSpacerItem(10, 10, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        bottom_row.addWidget(self.score_label)
        bottom_row.addWidget(self.score_value)

        self.progress = QProgressBar()
        self.progress.setVisible(False)

        layout = QVBoxLayout()
        layout.addLayout(top_controls)
        layout.addWidget(preview_container)
        layout.addWidget(self.status)
        layout.addWidget(QLabel("Answer Key (optional):"))
        layout.addWidget(self.key_input)
        layout.addWidget(QLabel("Results:"))
        layout.addWidget(self.result_table, stretch=1)
        layout.addLayout(self.subj_row)
        layout.addLayout(bottom_row)
        layout.addWidget(self.progress)
        layout.setContentsMargins(12, 12, 12, 12)
        self.setLayout(layout)

    def _apply_theme(self):
        """Apply dark theme styling to the UI."""
        stylesheet = (
            "QWidget { background: #0f1411; color: #f0f7f2; font-family: Arial; }"
            "QLabel#previewArea { background:#121916; border:1px solid #2e7a57; border-radius:8px; }"
            "QLabel#academyTitle { font-weight: 900; font-size: 20pt; color: #ffffff; }"
            "QLabel#academySubtitle { font-weight: 600; font-size: 11pt; color: #d0e6db; }"
            "QWidget#headerBar { background: #142920; border: 1px solid #2a5a44; border-radius: 10px; }"
            "QPushButton { background: #1e8a3e; color: #ffffff; border-radius: 8px; padding: 7px 12px; border: 1px solid #17692b; }"
            "QPushButton:hover { background: #23a144; }"
            "QPushButton:pressed { background: #17692b; }"
            "QLineEdit, QTextEdit { background: #0f1713; color: #eaf9f1; border: 1px solid #274f3b; border-radius: 6px; }"
            "QComboBox { background: #0f1713; color: #eaf9f1; border: 1px solid #274f3b; border-radius: 6px; padding: 4px; }"
            "QTableWidget { background: #0f1713; gridline-color: #274f3b; alternate-background-color: #0b1510; color: #f2fbf5; }"
            "QTableWidget::item { color: #eaf9f1; }"
            "QHeaderView::section { background: #173a2c; color: #f2fbf5; border: 1px solid #274f3b; font-weight: 700; }"
            "QTableWidget::item:selected { background: #255d3f; color: #ffffff; }"
            "QScrollBar:vertical { background: #0f1713; width: 12px; }"
            "QScrollBar::handle:vertical { background: #244635; min-height: 24px; border-radius: 5px; }"
            "QScrollBar::handle:vertical:hover { background: #2e6046; }"
            "QProgressBar { border: 1px solid #274f3b; border-radius: 6px; text-align: center; background: #0f1713; color: #eaf9f1; }"
            "QProgressBar::chunk { background-color: #1e8a3e; border-radius: 6px; }"
            "QLabel { selection-background-color: #1e8a3e; }"
        )
        self.setStyleSheet(stylesheet)

        # Font adjustments for header labels
        if hasattr(self, 'academy_title'):
            title_font = QFont("Arial", self.base_font_pt + 8, QFont.Weight.Black)
            self.academy_title.setFont(title_font)
        if hasattr(self, 'academy_subtitle'):
            subtitle_font = QFont("Arial", self.base_font_pt - 1, QFont.Weight.Medium)
            self.academy_subtitle.setFont(subtitle_font)

        subj_bg = "background:#1b2720; border:1px solid #355c48; border-radius:6px; padding:8px;"
        self.math_big.setStyleSheet(f"{subj_bg} color: rgb({COLOR_MATH.red()},{COLOR_MATH.green()},{COLOR_MATH.blue()});")
        self.phy_big.setStyleSheet(f"{subj_bg} color: rgb({COLOR_PHYS.red()},{COLOR_PHYS.green()},{COLOR_PHYS.blue()});")
        self.chem_big.setStyleSheet(f"{subj_bg} color: rgb({COLOR_CHEM.red()},{COLOR_CHEM.green()},{COLOR_CHEM.blue()});")

    def _toggle_roll_roi(self, checked: bool):
        self.show_roll_roi = checked
        self.btn_toggle_roll.setText("Deb-Roll On" if checked else "Deb-Roll Off")
        if not checked:
            try:
                cv2.destroyWindow("Roll ROI")
            except Exception:
                pass

    def _apply_scaling(self, initial=False):
        w = max(400, self.width())
        h = max(300, self.height())
        factor = min(w / self.base_width, h / self.base_height)
        pt = int(round(self.base_font_pt * factor))
        pt = max(self.min_font, min(pt, self.max_font))

        base_font = QFont("Arial", pt)
        self.setFont(base_font)

        # scale header fonts
        title_font = QFont("Arial", max(pt + 8, self.min_font + 6), QFont.Weight.Black)
        self.academy_title.setFont(title_font)
        subtitle_font = QFont("Arial", max(pt - 1, self.min_font), QFont.Weight.Medium)
        self.academy_subtitle.setFont(subtitle_font)

        # scale big subject labels
        subj_pt = max(pt + 2, self.min_font + 2)
        sfont = QFont("Arial", subj_pt, QFont.Weight.Bold)
        self.math_big.setFont(sfont)
        self.phy_big.setFont(sfont)
        self.chem_big.setFont(sfont)

        # preview update
        self._update_previews()

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._apply_scaling()

    # ---------- Helpers ----------
    def _num_questions(self):
        return 160 if "Long-Term" in self.exam_combo.currentText() else 80

    def _subject_ranges(self, num_q):
        # Returns (physics_range, chemistry_range, maths_range)
        if num_q == 160:
            # Physics 1-40 => 0-40, Chemistry 41-80 => 40-80, Maths 81-160 => 80-160
            return ((0, 40), (40, 80), (80, 160))
        else:
            # Physics 1-20 => 0-20, Chemistry 21-40 => 20-40, Maths 41-80 => 40-80
            return ((0, 20), (20, 40), (40, 80))

    def _get_key(self, n):
        if self.answer_key:
            k = self.answer_key[:n]
            if len(k) < n:
                k += ["A"] * (n - len(k))
            return k
        txt = self.key_input.toPlainText().strip()
        if not txt:
            return ["A"] * n
        parts = [s.strip().upper() for s in txt.split(",") if s.strip()]
        if len(parts) < n:
            parts += ["A"] * (n - len(parts))
        return parts[:n]

    def _choose_effective_key(self, num_q: int, ask_user: bool = True):
        """Return the effective answer key considering uploaded key and manual text.
        If both exist and ask_user True, prompt user which to use for this operation.
        Does not mutate self.answer_key except temporary swap logic.
        """
        manual_text = self.key_input.toPlainText().strip()
        if self.answer_key and manual_text:
            if ask_user:
                reply = QMessageBox.question(
                    self,
                    "Answer Key Source",
                    "Both uploaded answer key and manual text are present.\n\n"
                    "Yes = use manual text box\nNo = use uploaded key",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                use_manual = reply == QMessageBox.StandardButton.Yes
            else:
                # Prefer manual silently for viewing to reflect latest edits
                use_manual = True
            if use_manual:
                temp = self.answer_key
                self.answer_key = []
                key = self._get_key(num_q)
                self.answer_key = temp
                source = "Manual"
            else:
                key = self._get_key(num_q)
                source = "Uploaded"
        else:
            key = self._get_key(num_q)
            source = "Uploaded" if self.answer_key else "Manual" if manual_text else "Default"  # Default means auto-filled A's
        return key, source

    # ---------- File handling ----------
    def upload_answer_key(self):
        num_q = self._num_questions()
        fname, _ = QFileDialog.getOpenFileName(self, "Open Answer Key OMR", "", "Images (*.png *.jpg *.jpeg);;PDF Files (*.pdf)")
        if not fname:
            return
        arr = None
        if fname.lower().endswith(".pdf"):
            if not PDF_AVAILABLE:
                QMessageBox.warning(self, "PDF support missing", "Install pdf2image and poppler to load PDF keys.")
                return
            try:
                pages = convert_from_path(fname, dpi=PDF_DPI)
            except Exception as e:
                QMessageBox.warning(self, "PDF read error", str(e))
                return
            if not pages:
                QMessageBox.warning(self, "PDF empty", "No pages found in PDF.")
                return
            pil = pages[0]
            arr = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        else:
            img = cv2.imread(fname)
            if img is None:
                QMessageBox.warning(self, "Image load error", "Could not read the selected image.")
                return
            arr = img

        arr = clamp_image_size(arr, MAX_IMAGE_DIM)
        proc = cv2.resize(arr, PROCESSING_SIZE)
        detected = detect_answers(proc, (70, 218, 1720, 1548))
        if len(detected) < num_q:
            detected += ["A"] * (num_q - len(detected))
        detected = detected[:num_q]
        self.answer_key = detected
        self.key_input.setPlainText(", ".join(self.answer_key))
        self.key_image = arr.copy()
        self._update_previews()
        self.status.setText(f"Answer key loaded ({num_q} questions).")

    def clear_answer_key(self):
        """Clear the uploaded answer key to force use of manual input."""
        if self.answer_key:
            reply = QMessageBox.question(self, "Clear Answer Key", 
                                       "Are you sure you want to clear the uploaded answer key?\n\n"
                                       "After clearing, only manual input from the text box will be used.",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.answer_key = []
                self.status.setText("Uploaded answer key cleared. Use manual input in text box.")
                # Show current manual input if any
                manual_text = self.key_input.toPlainText().strip()
                if manual_text:
                    preview = manual_text[:50] + ("..." if len(manual_text) > 50 else "")
                    self.status.setText(f"Using manual key: {preview}")
                else:
                    self.status.setText("No answer key set. Please enter answers in text box.")
        else:
            QMessageBox.information(self, "No Key", "No uploaded answer key to clear. Use the text box for manual input.")

    def upload_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select OMR Images or PDF(s)", "", "Images (*.png *.jpg *.jpeg);;PDF Files (*.pdf)")
        if not files:
            return
        self.processing_queue = []
        total = 0
        preview_set = False
        for path in files:
            if path.lower().endswith(".pdf"):
                if not PDF_AVAILABLE:
                    QMessageBox.warning(self, "PDF support missing", "Install pdf2image and poppler to load PDFs.")
                    continue
                try:
                    pages = convert_from_path(path, dpi=PDF_DPI)
                except Exception as e:
                    QMessageBox.warning(self, "PDF read error", str(e))
                    continue
                for pil in pages:
                    arr = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
                    arr = clamp_image_size(arr, MAX_IMAGE_DIM)
                    self.processing_queue.append(arr)
                    total += 1
                    if not preview_set:
                        self.student_preview_image = arr.copy(); preview_set = True
            else:
                img = cv2.imread(path)
                if img is None:
                    continue
                img = clamp_image_size(img, MAX_IMAGE_DIM)
                self.processing_queue.append(img)
                total += 1
                if not preview_set:
                    self.student_preview_image = img.copy(); preview_set = True

        if total == 0:
            self.status.setText("No valid images loaded.")
            return
        self._update_previews()
        self.status.setText(f"Loaded {total} page(s). Ready to scan. Exam: {self.exam_combo.currentText()}")

    def _update_previews(self):
        if self.key_image is not None:
            try:
                pix = qpixmap_from_bgr_preview(self.key_image, max_width=MAX_PREVIEW_WIDTH // 2)
                scaled = pix.scaled(self.preview_key.width(), self.preview_key.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.preview_key.setPixmap(scaled)
            except Exception:
                self.preview_key.setText("Error displaying key")
        else:
            self.preview_key.setText("Upload Answer Key OMR")
            self.preview_key.setPixmap(QPixmap())

        if self.student_preview_image is not None:
            try:
                pix = qpixmap_from_bgr_preview(self.student_preview_image, max_width=MAX_PREVIEW_WIDTH // 2)
                scaled = pix.scaled(self.preview_student.width(), self.preview_student.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.preview_student.setPixmap(scaled)
            except Exception:
                self.preview_student.setText("Error displaying sheet")
        else:
            self.preview_student.setText("Upload student sheets")
            self.preview_student.setPixmap(QPixmap())

    # ---------- Scanning ----------
    def _color_subject_cells(self, row_index):
        # Apply per-subject colors to the row items in PCM columns: 2=Physics,3=Chemistry,4=Maths
        item_p = self.result_table.item(row_index, 2)
        item_c = self.result_table.item(row_index, 3)
        item_m = self.result_table.item(row_index, 4)
        if item_p:
            item_p.setForeground(QBrush(COLOR_PHYS))
        if item_c:
            item_c.setForeground(QBrush(COLOR_CHEM))
        if item_m:
            item_m.setForeground(QBrush(COLOR_MATH))

    def _highlight_topper(self):
        rows = self.result_table.rowCount()
        if rows == 0:
            return
        # clear previous highlights
        for r in range(rows):
            for c in range(self.result_table.columnCount()):
                item = self.result_table.item(r, c)
                if item:
                    item.setBackground(QBrush())
        # find max
        max_total = -1
        max_row = -1
        for r in range(rows):
            try:
                val = int(self.result_table.item(r, 1).text())
                if val > max_total:
                    max_total = val
                    max_row = r
            except Exception:
                continue
        # apply dark navy highlight (improves contrast on dark theme)
        if max_row >= 0:
            for c in range(self.result_table.columnCount()):
                item = self.result_table.item(max_row, c)
                if item:
                    item.setBackground(QBrush(COLOR_TOPPER_BG))
                    item.setForeground(QBrush(best_foreground_for_bg(COLOR_TOPPER_BG)))

    def scan_all(self):
        if not self.processing_queue:
            QMessageBox.warning(self, "No files", "Please upload images or PDFs first.")
            return
        num_q = self._num_questions()
        key = self._get_key(num_q)
        phy_range, chem_range, math_range = self._subject_ranges(num_q)

        self.results = []
        self.result_table.setRowCount(0)
        processed = 0
        failures = 0
        total = len(self.processing_queue)
        self.progress.setVisible(True)
        self.progress.setMaximum(total)
        self.progress.setValue(0)

        for idx, img in enumerate(self.processing_queue, start=1):
            try:
                self.student_preview_image = img.copy()
                self._update_previews()

                proc_img = cv2.resize(img, PROCESSING_SIZE)
                roll_roi_coords = (97, 43, 577, 210)
                roll = extract_rollno_digits(proc_img, roll_roi_coords) or "ENTER ROLL NO"
                if self.show_roll_roi:
                    try:
                        x1, y1, x2, y2 = roll_roi_coords
                        roll_roi_img = proc_img[y1:y2, x1:x2]
                        cv2.imshow("Roll ROI", roll_roi_img)
                        cv2.waitKey(1)
                    except Exception as e:
                        print("[Roll ROI display error]", e)

                answers = detect_answers(proc_img, (70, 218, 1720, 1548))
                if len(answers) < num_q:
                    answers += ["NULL"] * (num_q - len(answers))
                answers = answers[:num_q]

                phy_score = sum(1 for i in range(phy_range[0], phy_range[1]) if answers[i] == key[i])
                chem_score = sum(1 for i in range(chem_range[0], chem_range[1]) if answers[i] == key[i])
                math_score = sum(1 for i in range(math_range[0], math_range[1]) if answers[i] == key[i])
                total_score = phy_score + chem_score + math_score

                row = {"Roll No": roll, "Total Score": total_score, "Physics": phy_score, "Chemistry": chem_score, "Maths": math_score, "Answers": answers, "image_index": idx - 1}
                self.results.append(row)
                processed += 1

                r = self.result_table.rowCount()
                self._bulk_updating = True
                self.result_table.insertRow(r)
                roll_item = QTableWidgetItem(str(row["Roll No"]))
                roll_item.setFlags(roll_item.flags() | Qt.ItemFlag.ItemIsEditable)
                self.result_table.setItem(r, 0, roll_item)
                for col_key, col_index in [("Total Score",1),("Physics",2),("Chemistry",3),("Maths",4)]:
                    item = QTableWidgetItem(str(row[col_key]))
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.result_table.setItem(r, col_index, item)
                self._bulk_updating = False
                self._color_subject_cells(r)

                self.roll_value.setText(str(roll))
                self.score_value.setText(f"{total_score}/{num_q}")
                self.phy_big.setText(f"Physics: {phy_score}")
                self.chem_big.setText(f"Chemistry: {chem_score}")
                self.math_big.setText(f"Maths: {math_score}")

                self.status.setText(f"Processing {idx}/{total} — Last: {roll} ({total_score}/{num_q})")
                self.progress.setValue(idx)
                QApplication.processEvents()
            except Exception as e:
                failures += 1
                print(f"[Scan error item {idx}]: {e}")

        self.progress.setVisible(False)
        self._highlight_topper()
        self.status.setText(f"Done. Processed: {processed} | Failed: {failures}")
        if processed == 0:
            QMessageBox.warning(self, "Scan failed", "No sheets were successfully processed. Check image quality/ROIs.")

    # ---------- Table interaction ----------
    def on_table_click(self, row, col):
        try:
            roll = self.result_table.item(row, 0).text()
            total = self.result_table.item(row, 1).text()
            phys = self.result_table.item(row, 2).text()
            chem = self.result_table.item(row, 3).text()
            maths = self.result_table.item(row, 4).text()

            self.roll_value.setText(roll)
            self.score_value.setText(total)
            self.phy_big.setText(f"Physics: {phys}")
            self.chem_big.setText(f"Chemistry: {chem}")
            self.math_big.setText(f"Maths: {maths}")

            if 0 <= row < len(self.results):
                result_data = self.results[row]
                image_idx = result_data.get("image_index")
                if image_idx is not None and 0 <= image_idx < len(self.processing_queue):
                    self.student_preview_image = self.processing_queue[image_idx].copy()
                    self._update_previews()
        except Exception:
            pass

    def on_cell_changed(self, row, col):
        if self._bulk_updating:
            return
        if col == 0:  # Roll No edited
            try:
                new_roll = self.result_table.item(row, col).text().strip()
                if 0 <= row < len(self.results):
                    old_roll = self.results[row]["Roll No"]
                    self.results[row]["Roll No"] = new_roll
                    self.status.setText(f"Roll number updated: {old_roll} → {new_roll}")
                    # Visual feedback - briefly highlight the row
                    for c in range(self.result_table.columnCount()):
                        item = self.result_table.item(row, c)
                        if item:
                            original_bg = item.background()
                            # darker teal for temporary update highlight
                            bg = QColor(6, 86, 72)  # deep teal
                            item.setBackground(QBrush(bg))
                            item.setForeground(QBrush(best_foreground_for_bg(bg)))
                            # Note: In a real app, you'd use QTimer to restore original color after delay
            except Exception as e:
                self.status.setText(f"Error updating roll number: {str(e)}")
                pass

    # ---------- Recalculate after answer key edits ----------
    def recalculate_scores(self):
        if not self.results:
            QMessageBox.information(self, "No data", "Scan sheets first before recalculating.")
            return
        num_q = self._num_questions()
        key, source = self._choose_effective_key(num_q, ask_user=True)
        preview = ",".join(key[:20]) + ("..." if len(key) > 20 else "")
        self.status.setText(f"Recalculating with {source} key: {preview}")
        phy_range, chem_range, math_range = self._subject_ranges(num_q)
        self._bulk_updating = True
        for r, row in enumerate(self.results):
            answers = row.get("Answers")
            if not answers:
                continue
            padded = (answers + ["NULL"] * (num_q - len(answers)))[:num_q]
            phy_score = sum(1 for i in range(phy_range[0], phy_range[1]) if padded[i] == key[i])
            chem_score = sum(1 for i in range(chem_range[0], chem_range[1]) if padded[i] == key[i])
            math_score = sum(1 for i in range(math_range[0], math_range[1]) if padded[i] == key[i])
            total = phy_score + chem_score + math_score
            row["Physics"], row["Chemistry"], row["Maths"], row["Total Score"] = phy_score, chem_score, math_score, total
            for col_idx, val in [(1,total),(2,phy_score),(3,chem_score),(4,math_score)]:
                item = self.result_table.item(r, col_idx)
                if item:
                    item.setText(str(val))
        self._bulk_updating = False
        self._highlight_topper()
        self.status.setText(f"Scores recalculated ({source} key)")

    # ---------- Export ----------
    def export_csv(self):
        if not self.results:
            QMessageBox.warning(self, "No results", "Please scan sheets first.")
            return
        fname, _ = QFileDialog.getSaveFileName(self, "Save CSV (Roll & Total & Subjects)", "", "CSV Files (*.csv)")
        if not fname:
            return
        try:
            df = pd.DataFrame(self.results)[["Roll No", "Total Score", "Physics", "Chemistry", "Maths"]]
            df.to_csv(fname, index=False)
            QMessageBox.information(self, "Exported", f"Exported {len(df)} rows to:\n{fname}")
        except Exception as e:
            QMessageBox.warning(self, "Export error", str(e))

    def view_answers_for_selected(self):
        row = self.result_table.currentRow()
        if row < 0 or row >= len(self.results):
            QMessageBox.information(self, "Select Row", "Please select a student row first.")
            return
        result = self.results[row]
        answers = result.get("Answers", [])
        num_q = self._num_questions()
        key, source = self._choose_effective_key(num_q, ask_user=False)

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Answers - Roll {result['Roll No']}")
        dialog.resize(950, 640)
        v = QVBoxLayout(dialog)
        info = QLabel(
            f"Roll: <b>{result['Roll No']}</b> | Total: <b>{result['Total Score']}</b> | Key Source: <b>{source}</b>"
        )
        v.addWidget(info)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["Q.NO","Student","Key","Status","Subject","Mark"])
        table.verticalHeader().setVisible(False)
        table.setRowCount(num_q)
        phy_range, chem_range, math_range = self._subject_ranges(num_q)

        def subject_for(i):
            if phy_range[0] <= i < phy_range[1]:
                return "Physics"
            if chem_range[0] <= i < chem_range[1]:
                return "Chemistry"
            if math_range[0] <= i < math_range[1]:
                return "Maths"
            return "-"

        def populate():
            for i in range(num_q):
                stud_ans = answers[i] if i < len(answers) else "NULL"
                key_ans = key[i] if i < len(key) else "A"
                status = "Correct" if stud_ans == key_ans else ("Skipped" if stud_ans == "NULL" else "Incorrect")
                mark = 1 if status == "Correct" else 0
                if table.item(i,0) is None:
                    table.setItem(i,0, QTableWidgetItem(str(i+1)))
                table.setItem(i,1, QTableWidgetItem(stud_ans))
                table.setItem(i,2, QTableWidgetItem(key_ans))
                status_item = QTableWidgetItem(status)
                if status == "Correct":
                    bg = QColor(6, 86, 72)
                elif status == "Incorrect":
                    bg = QColor(110, 14, 20)
                else:
                    bg = QColor(45,45,50)
                status_item.setBackground(QBrush(bg))
                status_item.setForeground(QBrush(best_foreground_for_bg(bg)))
                table.setItem(i,3, status_item)
                table.setItem(i,4, QTableWidgetItem(subject_for(i)))
                table.setItem(i,5, QTableWidgetItem(str(mark)))

        populate()
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        v.addWidget(table)

        refresh_btn = QPushButton("Refresh Key & Recompute")

        def do_refresh():
            nonlocal key, source
            key, source = self._choose_effective_key(num_q, ask_user=False)
            populate()
            info.setText(
                f"Roll: <b>{result['Roll No']}</b> | Total: <b>{result['Total Score']}</b> | Key Source: <b>{source}</b>"
            )

        refresh_btn.clicked.connect(do_refresh)
        close_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        close_box.rejected.connect(dialog.reject)
        close_box.accepted.connect(dialog.accept)

        buttons_row = QHBoxLayout()
        buttons_row.addWidget(refresh_btn)
        buttons_row.addStretch(1)
        buttons_row.addWidget(close_box)
        v.addLayout(buttons_row)

        dialog.exec()
        

if __name__ == "__main__":
    # Always prompt for license each run (no silent reuse of cache)
    app = QApplication(sys.argv)
    attempt_ok = False
    while not attempt_ok:
        dlg = LicenseDialog()
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.license_key:
            ok, msg = verify_license_remote(dlg.license_key)
            if ok:
                attempt_ok = True
                break
            else:
                QMessageBox.warning(None, "License Invalid", msg or "Invalid key")
        else:
            # user cancelled
            QMessageBox.critical(None, "License Required", "A valid license key is required to run this application.")
            sys.exit(1)

    app.setFont(QFont("Arial", 11))
    w = OMRApp()
    w.show()
    sys.exit(app.exec())