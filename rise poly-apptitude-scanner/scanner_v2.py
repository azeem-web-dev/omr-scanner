"""
Smart Scan OMR System v2.0
Advanced OMR Scanner for Rise Krishna Sai Polytechnic

Features:
- Custom question count and marking scheme
- Flexible section configuration
- Multithreaded processing
- Template save/load
- Enhanced security
"""
import sys
import os
import cv2
import numpy as np
from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QTextEdit, QMessageBox, QLineEdit, QSpacerItem, QSizePolicy,
    QTableWidget, QTableWidgetItem, QHeaderView, QProgressBar, QDialog,
    QDialogButtonBox, QFormLayout, QGroupBox, QMenu, QMainWindow, QToolBar,
    QStatusBar, QComboBox, QListWidget, QScrollArea, QGridLayout, QSplitter
)
from PyQt6.QtGui import QPixmap, QImage, QFont, QColor, QBrush, QIcon, QAction
from PyQt6.QtCore import Qt, QSize, QLocale

# Import our custom modules
from config import Config, ExamSettings, Section
from license_system import LicenseManager, LicenseDialog
from dialogs import ExamConfigDialog, SectionEditDialog
from models import ResultsManager, StudentResult
from omr_processor import OMRScanThread, OMRProcessor

# Optional PDF support
try:
    from pdf2image import convert_from_path
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


class SmartScanApp(QMainWindow):
    """Main OMR Scanner Application"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{Config.APP_NAME} v{Config.VERSION}")
        self.setMinimumSize(Config.MIN_WINDOW_WIDTH, Config.MIN_WINDOW_HEIGHT)
        self.resize(Config.DEFAULT_WINDOW_WIDTH, Config.DEFAULT_WINDOW_HEIGHT)

        # Application state
        self.exam_settings = self._load_default_settings()
        self.results_manager = ResultsManager(self.exam_settings)
        self.processing_queue = []
        self.answer_key_image = None
        self.current_preview_image = None
        self.scan_thread = None
        self.show_debug_roi = False

        # Setup UI
        self._setup_ui()
        self._apply_theme()

    def _load_default_settings(self) -> ExamSettings:
        """Load default exam settings"""
        settings = ExamSettings()
        settings.name = "Default Exam"
        settings.total_questions = 160
        settings.marks_correct = 1.0
        settings.marks_wrong = 0.0
        settings.marks_skipped = 0.0
        # Auto-create PCM sections
        settings.sections = [
            Section("Physics", 1, 40, "#FF8C00"),
            Section("Chemistry", 41, 80, "#00C853"),
            Section("Maths", 81, 160, "#0096FF"),
        ]
        return settings

    def _setup_ui(self):
        """Initialize user interface with three-column layout"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Create menu bar
        self._create_menu_bar()

        # Create toolbar
        self._create_toolbar()

        # Top control buttons (moved from bottom)
        controls = self._create_controls()
        main_layout.addLayout(controls)

        # Main three-column layout with resizable splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(3)
        splitter.setChildrenCollapsible(False)

        # Left Panel - Loaded Sheets
        left_panel = self._create_loaded_sheets_panel()
        splitter.addWidget(left_panel)

        # Middle Panel - Preview with Zoom
        middle_panel = self._create_preview_panel()
        splitter.addWidget(middle_panel)

        # Right Panel - Answer Key Editor (narrower)
        right_panel = self._create_answer_key_panel()
        splitter.addWidget(right_panel)

        # Set initial sizes: 20%, 65%, 15%
        total_width = Config.DEFAULT_WINDOW_WIDTH - 20
        splitter.setSizes([
            int(total_width * 0.20),  # Loaded Sheets: 20%
            int(total_width * 0.65),  # Preview: 65%
            int(total_width * 0.15)   # Answer Key: 15%
        ])

        main_layout.addWidget(splitter, stretch=1)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # Results window (separate window)
        self.results_window = None
        self.results_table = self._create_results_table()
        self.stat_total = QLabel("Students: 0")
        self.stat_avg = QLabel("Average: 0.00")
        self.stat_highest = QLabel("Highest: 0.00")
        self.stat_topper = QLabel("Topper: -")

        # Status bar
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        self.statusbar.showMessage("Ready")

        # Initialize zoom level
        self.current_zoom = 1.0
        self.current_preview_index = -1

    def _create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()

        # File Menu
        file_menu = menubar.addMenu("&File")

        action_new = QAction("&New Exam", self)
        action_new.setShortcut("Ctrl+N")
        action_new.triggered.connect(self._new_exam)
        file_menu.addAction(action_new)

        action_open_template = QAction("&Open Template...", self)
        action_open_template.setShortcut("Ctrl+O")
        action_open_template.triggered.connect(self._load_template)
        file_menu.addAction(action_open_template)

        action_save_template = QAction("&Save Template...", self)
        action_save_template.setShortcut("Ctrl+S")
        action_save_template.triggered.connect(self._save_template)
        file_menu.addAction(action_save_template)

        file_menu.addSeparator()

        action_export_csv = QAction("Export CSV...", self)
        action_export_csv.setShortcut("Ctrl+E")
        action_export_csv.triggered.connect(self._export_csv)
        file_menu.addAction(action_export_csv)

        action_export_json = QAction("Export Detailed JSON...", self)
        action_export_json.triggered.connect(self._export_json)
        file_menu.addAction(action_export_json)

        file_menu.addSeparator()

        action_exit = QAction("E&xit", self)
        action_exit.setShortcut("Ctrl+Q")
        action_exit.triggered.connect(self.close)
        file_menu.addAction(action_exit)

        # Exam Menu
        exam_menu = menubar.addMenu("&Exam")

        action_exam_config = QAction("&Configure Exam...", self)
        action_exam_config.setShortcut("Ctrl+Shift+C")
        action_exam_config.triggered.connect(self._configure_exam)
        exam_menu.addAction(action_exam_config)

        action_upload_key = QAction("Upload Answer &Key...", self)
        action_upload_key.setShortcut("Ctrl+K")
        action_upload_key.triggered.connect(self._upload_answer_key)
        exam_menu.addAction(action_upload_key)

        action_clear_key = QAction("Clear Answer Key", self)
        action_clear_key.triggered.connect(self._clear_answer_key)
        exam_menu.addAction(action_clear_key)

        # Tools Menu
        tools_menu = menubar.addMenu("&Tools")

        action_recalculate = QAction("&Recalculate Scores", self)
        action_recalculate.setShortcut("F5")
        action_recalculate.triggered.connect(self._recalculate_scores)
        tools_menu.addAction(action_recalculate)

        action_clear_results = QAction("Clear All Results", self)
        action_clear_results.triggered.connect(self._clear_results)
        tools_menu.addAction(action_clear_results)

        tools_menu.addSeparator()

        self.action_debug_roi = QAction("Debug ROI (Toggle)", self)
        self.action_debug_roi.setCheckable(True)
        self.action_debug_roi.toggled.connect(self._toggle_debug_roi)
        tools_menu.addAction(self.action_debug_roi)

        # Help Menu
        help_menu = menubar.addMenu("&Help")

        action_about = QAction("&About", self)
        action_about.triggered.connect(self._show_about)
        help_menu.addAction(action_about)

        action_docs = QAction("&Documentation", self)
        action_docs.triggered.connect(self._show_docs)
        help_menu.addAction(action_docs)

    def _create_toolbar(self):
        """Create toolbar with quick actions"""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)

        # Add toolbar actions
        btn_config = toolbar.addAction("⚙ Configure")
        btn_config.triggered.connect(self._configure_exam)

        toolbar.addSeparator()

        btn_upload_sheets = toolbar.addAction("📄 Upload Sheets")
        btn_upload_sheets.triggered.connect(self._upload_student_sheets)

        btn_upload_key = toolbar.addAction("🔑 Upload Key")
        btn_upload_key.triggered.connect(self._upload_answer_key)

        toolbar.addSeparator()

        btn_scan = toolbar.addAction("▶ Scan All")
        btn_scan.triggered.connect(self._start_scanning)

        toolbar.addSeparator()

        btn_export = toolbar.addAction("💾 Export")
        btn_export.triggered.connect(self._export_csv)

    def _create_loaded_sheets_panel(self) -> QWidget:
        """Create left panel showing loaded sheets list"""
        panel = QGroupBox("📄 Loaded Sheets")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        # Sheet list widget
        self.sheets_list = QListWidget()
        self.sheets_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.sheets_list.currentRowChanged.connect(self._on_sheet_selected)
        layout.addWidget(self.sheets_list)

        # Upload button
        btn_upload = QPushButton("📤 Upload Sheets")
        btn_upload.clicked.connect(self._upload_student_sheets)
        btn_upload.setMaximumHeight(32)
        layout.addWidget(btn_upload)

        # Clear button
        btn_clear = QPushButton("🗑 Clear All")
        btn_clear.clicked.connect(self._clear_sheets)
        btn_clear.setMaximumHeight(32)
        layout.addWidget(btn_clear)

        # Info label
        self.sheets_count_label = QLabel("No sheets loaded")
        self.sheets_count_label.setStyleSheet("color: #6C757D; font-size: 9pt;")
        self.sheets_count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.sheets_count_label)

        return panel

    def _create_preview_panel(self) -> QWidget:
        """Create middle panel with image preview"""
        panel = QGroupBox("🔍 Preview")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        # Scrollable preview area
        self.preview_scroll = QScrollArea()
        self.preview_scroll.setWidgetResizable(False)
        self.preview_scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_scroll.setStyleSheet("""
            QScrollArea {
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                background: #F8F9FA;
            }
        """)
        # Install event filter for wheel zoom
        self.preview_scroll.wheelEvent = self._preview_wheel_event

        self.preview_label = QLabel("No sheet selected\n\nUpload sheets and select from the left panel")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("color: #6C757D; font-size: 11pt; padding: 40px;")
        self.preview_label.setMinimumSize(400, 500)

        self.preview_scroll.setWidget(self.preview_label)
        layout.addWidget(self.preview_scroll, stretch=1)

        return panel

    def _create_answer_key_panel(self) -> QWidget:
        """Create right panel with answer key editor grid"""
        panel = QGroupBox("🔑 Answer Key Editor")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        # Info label
        info_label = QLabel("Edit answer key below (1→A, 2→B, etc.)")
        info_label.setStyleSheet("color: #6C757D; font-size: 9pt;")
        layout.addWidget(info_label)

        # Scrollable answer key grid
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #DEE2E6;
                border-radius: 6px;
                background: #FFFFFF;
            }
        """)

        # Grid container
        grid_container = QWidget()
        self.answer_key_grid = QGridLayout(grid_container)
        self.answer_key_grid.setSpacing(5)
        self.answer_key_grid.setContentsMargins(10, 10, 10, 10)

        # Create answer key combo boxes
        self.answer_key_combos = []
        options = ['A', 'B', 'C', 'D', 'NULL']

        for i in range(self.exam_settings.total_questions):
            # Question number label
            q_label = QLabel(f"{i+1}.")
            q_label.setStyleSheet("font-weight: 600; color: #212529;")
            q_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            # Answer combo box
            combo = QComboBox()
            combo.addItems(options)
            combo.setStyleSheet("""
                QComboBox {
                    padding: 5px;
                    font-size: 10pt;
                    min-width: 60px;
                }
            """)

            # Set current answer if exists
            if i < len(self.exam_settings.answer_key):
                current_ans = self.exam_settings.answer_key[i]
                if current_ans in options:
                    combo.setCurrentText(current_ans)

            self.answer_key_combos.append(combo)

            # Add to grid (2 columns: question | answer)
            row = i
            self.answer_key_grid.addWidget(q_label, row, 0)
            self.answer_key_grid.addWidget(combo, row, 1)

        scroll_area.setWidget(grid_container)
        layout.addWidget(scroll_area, stretch=1)

        # Action buttons
        btn_layout = QHBoxLayout()

        btn_apply = QPushButton("✓ Apply Key")
        btn_apply.clicked.connect(self._apply_answer_key)
        btn_apply.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #77DD77, stop:1 #5FCC5F);
            color: white;
            font-weight: 600;
            border-radius: 10px;
        """)

        btn_upload_key = QPushButton("📤 Upload Key")
        btn_upload_key.clicked.connect(self._upload_answer_key)

        btn_clear_key = QPushButton("🗑 Clear")
        btn_clear_key.clicked.connect(self._clear_answer_key_grid)

        btn_layout.addWidget(btn_upload_key)
        btn_layout.addWidget(btn_clear_key)
        btn_layout.addWidget(btn_apply)

        layout.addLayout(btn_layout)

        return panel

    def _create_header(self) -> QWidget:
        """Create header with logo and title"""
        header_widget = QWidget()
        header_widget.setObjectName("headerBar")
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(15, 15, 15, 15)

        # Logo
        logo_label = QLabel()
        logo_path = Path.cwd() / "logo.jpg"
        if logo_path.exists():
            pixmap = QPixmap(str(logo_path))
            if not pixmap.isNull():
                scaled = pixmap.scaledToHeight(80, Qt.TransformationMode.SmoothTransformation)
                logo_label.setPixmap(scaled)
                try:
                    self.setWindowIcon(QIcon(str(logo_path)))
                except Exception:
                    pass
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title
        title_layout = QVBoxLayout()
        title = QLabel(Config.ORGANIZATION)
        title.setObjectName("academyTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Smart OMR Examination System v2.0")
        subtitle.setObjectName("academySubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header_layout.addWidget(logo_label)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        return header_widget

    def _create_preview_section(self) -> QWidget:
        """Create preview section for answer key and student sheets"""
        preview_widget = QWidget()
        preview_layout = QHBoxLayout(preview_widget)
        preview_layout.setSpacing(20)
        preview_layout.setContentsMargins(0, 0, 0, 0)

        # Answer Key Preview Card
        key_layout = QVBoxLayout()
        key_layout.setSpacing(12)
        key_label = QLabel("<b style='font-size: 12pt; color: #212529;'>🔑 Answer Key</b>")
        key_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        key_label.setStyleSheet("padding: 10px; background: transparent;")

        self.preview_key = QLabel("📤 Click 'Upload Key' to load answer sheet")
        self.preview_key.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_key.setMinimumHeight(320)
        self.preview_key.setObjectName("previewArea")

        key_layout.addWidget(key_label)
        key_layout.addWidget(self.preview_key)

        # Student Sheet Preview Card
        student_layout = QVBoxLayout()
        student_layout.setSpacing(12)
        student_label = QLabel("<b style='font-size: 12pt; color: #212529;'>📄 Student Sheets</b>")
        student_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        student_label.setStyleSheet("padding: 10px; background: transparent;")

        self.preview_student = QLabel("📤 Click 'Upload Sheets' to load student OMRs")
        self.preview_student.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_student.setMinimumHeight(320)
        self.preview_student.setObjectName("previewArea")

        student_layout.addWidget(student_label)
        student_layout.addWidget(self.preview_student)

        preview_layout.addLayout(key_layout, 1)
        preview_layout.addLayout(student_layout, 1)

        return preview_widget

    def _create_controls(self) -> QHBoxLayout:
        """Create top control buttons with all main actions"""
        layout = QHBoxLayout()
        layout.setSpacing(8)

        # Left side - Configuration and uploads
        self.btn_configure = QPushButton("⚙ Configure Exam")
        self.btn_configure.clicked.connect(self._configure_exam)
        self.btn_configure.setMinimumHeight(32)

        self.btn_upload_sheets = QPushButton("📄 Upload Sheets")
        self.btn_upload_sheets.clicked.connect(self._upload_student_sheets)
        self.btn_upload_sheets.setMinimumHeight(32)

        self.btn_upload_key = QPushButton("🔑 Upload Key")
        self.btn_upload_key.clicked.connect(self._upload_answer_key)
        self.btn_upload_key.setMinimumHeight(32)

        # Right side - Actions
        self.btn_scan = QPushButton("▶ Scan All Sheets")
        self.btn_scan.clicked.connect(self._start_scanning)
        self.btn_scan.setMinimumHeight(32)
        self.btn_scan.setObjectName("btnScan")

        self.btn_cancel = QPushButton("⏹ Cancel Scan")
        self.btn_cancel.clicked.connect(self._cancel_scanning)
        self.btn_cancel.setVisible(False)
        self.btn_cancel.setMinimumHeight(32)
        self.btn_cancel.setObjectName("btnCancel")

        self.btn_view_results = QPushButton("📊 View Results")
        self.btn_view_results.clicked.connect(self._show_results_window)
        self.btn_view_results.setMinimumHeight(32)

        self.btn_export = QPushButton("💾 Export Results")
        self.btn_export.clicked.connect(self._export_csv)
        self.btn_export.setMinimumHeight(32)

        # Add buttons to layout
        layout.addWidget(self.btn_configure)
        layout.addWidget(self.btn_upload_sheets)
        layout.addWidget(self.btn_upload_key)
        layout.addStretch()
        layout.addWidget(self.btn_view_results)
        layout.addWidget(self.btn_export)
        layout.addWidget(self.btn_scan)
        layout.addWidget(self.btn_cancel)

        return layout

    def _create_results_table(self) -> QTableWidget:
        """Create results table"""
        table = QTableWidget(0, 6)  # Added one column for row numbers
        table.setHorizontalHeaderLabels(["#", "Roll No", "Total Score", "Correct", "Wrong", "Skipped"])
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # Fixed width for # column
        table.setColumnWidth(0, 40)  # Set # column width
        for i in range(1, 6):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setEditTriggers(QTableWidget.EditTrigger.DoubleClicked)
        table.cellClicked.connect(self._on_table_cell_clicked)
        table.cellChanged.connect(self._on_table_cell_changed)
        table.setAlternatingRowColors(True)
        # Hide vertical header to avoid locale numeral issues
        table.verticalHeader().setVisible(False)
        return table

    def _show_results_window(self):
        """Show the results window"""
        if self.results_window is None:
            self.results_window = ResultsWindow(self)
            self.results_window.set_table_and_stats(
                self.results_table,
                self.stat_total,
                self.stat_avg,
                self.stat_highest,
                self.stat_topper
            )
        self.results_window.show()
        self.results_window.raise_()
        self.results_window.activateWindow()

    def _on_sheet_selected(self, index: int):
        """Handle sheet selection from list"""
        if index < 0 or index >= len(self.processing_queue):
            return

        self.current_preview_index = index
        # Reset zoom to fit the image in the preview area
        self._zoom_to_fit_preview()
        self._update_preview()

    def _clear_sheets(self):
        """Clear all loaded sheets"""
        if self.processing_queue:
            reply = QMessageBox.question(
                self, "Clear Sheets",
                f"Remove all {len(self.processing_queue)} loaded sheets?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.processing_queue.clear()
                self.sheets_list.clear()
                self.sheets_count_label.setText("No sheets loaded")
                self.preview_label.clear()
                self.preview_label.setText("No sheet selected\n\nUpload sheets and select from the left panel")
                self.current_preview_index = -1
                self.statusbar.showMessage("All sheets cleared")

    def _zoom_in(self):
        """Zoom in on preview"""
        if self.current_preview_index >= 0:
            self.current_zoom = min(self.current_zoom * 1.25, 5.0)
            self._update_preview()

    def _zoom_out(self):
        """Zoom out on preview"""
        if self.current_preview_index >= 0:
            self.current_zoom = max(self.current_zoom / 1.25, 0.1)
            self._update_preview()

    def _zoom_fit(self):
        """Fit preview to window"""
        if self.current_preview_index >= 0:
            self._zoom_to_fit_preview()
            self._update_preview()

    def _zoom_to_fit_preview(self):
        """Calculate and set zoom to fit image in preview area"""
        if self.current_preview_index < 0 or self.current_preview_index >= len(self.processing_queue):
            self.current_zoom = 1.0
            return

        img = self.processing_queue[self.current_preview_index]
        img_h, img_w = img.shape[:2]

        # Get available space in scroll area (subtract some margin)
        scroll_w = self.preview_scroll.viewport().width() - 20
        scroll_h = self.preview_scroll.viewport().height() - 20

        # Calculate zoom to fit
        zoom_w = scroll_w / img_w
        zoom_h = scroll_h / img_h
        self.current_zoom = min(zoom_w, zoom_h, 1.0)  # Don't zoom larger than original

    def _preview_wheel_event(self, event):
        """Handle mouse wheel for zooming in preview"""
        if self.current_preview_index >= 0:
            # Get wheel delta (positive = zoom in, negative = zoom out)
            delta = event.angleDelta().y()

            if delta > 0:
                # Zoom in
                self.current_zoom = min(self.current_zoom * 1.15, 5.0)
            else:
                # Zoom out
                self.current_zoom = max(self.current_zoom / 1.15, 0.1)

            self._update_preview()
        else:
            # Call default wheel event if no image
            QScrollArea.wheelEvent(self.preview_scroll, event)

    def _update_preview(self):
        """Update preview with current sheet and zoom level"""
        if self.current_preview_index < 0 or self.current_preview_index >= len(self.processing_queue):
            return

        img = self.processing_queue[self.current_preview_index]

        # Convert to QPixmap
        h, w = img.shape[:2]
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        qimg = QImage(img_rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)

        # Apply zoom
        zoomed_w = int(w * self.current_zoom)
        zoomed_h = int(h * self.current_zoom)
        pixmap = pixmap.scaled(zoomed_w, zoomed_h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)

        self.preview_label.setPixmap(pixmap)
        self.preview_label.setMinimumSize(pixmap.size())
        self.preview_label.adjustSize()

    def _apply_answer_key(self):
        """Apply answer key from grid editor"""
        new_key = []
        for combo in self.answer_key_combos:
            new_key.append(combo.currentText())

        self.exam_settings.answer_key = new_key
        self.statusbar.showMessage(f"Answer key applied: {len(new_key)} answers")
        QMessageBox.information(
            self, "Answer Key Applied",
            f"Answer key with {len(new_key)} answers has been set successfully!"
        )

    def _clear_answer_key_grid(self):
        """Clear all answer key selections"""
        reply = QMessageBox.question(
            self, "Clear Answer Key",
            "Reset all answers to 'NULL'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            for combo in self.answer_key_combos:
                combo.setCurrentText('NULL')
            self.statusbar.showMessage("Answer key cleared")

    def _rebuild_answer_key_grid(self):
        """Rebuild answer key grid when question count changes"""
        # Clear existing grid
        for i in reversed(range(self.answer_key_grid.count())):
            widget = self.answer_key_grid.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Recreate combo boxes
        self.answer_key_combos.clear()
        options = ['A', 'B', 'C', 'D', 'NULL']

        for i in range(self.exam_settings.total_questions):
            # Question number label
            q_label = QLabel(f"{i+1}.")
            q_label.setStyleSheet("font-weight: 600; color: #212529;")
            q_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            # Answer combo box
            combo = QComboBox()
            combo.addItems(options)
            combo.setStyleSheet("""
                QComboBox {
                    padding: 5px;
                    font-size: 10pt;
                    min-width: 60px;
                }
            """)

            # Set current answer if exists
            if i < len(self.exam_settings.answer_key):
                current_ans = self.exam_settings.answer_key[i]
                if current_ans in options:
                    combo.setCurrentText(current_ans)

            self.answer_key_combos.append(combo)

            # Add to grid (2 columns: question | answer)
            row = i
            self.answer_key_grid.addWidget(q_label, row, 0)
            self.answer_key_grid.addWidget(combo, row, 1)

    def _apply_theme(self):
        """Apply modern professional theme styling - Clean white with colored text"""
        stylesheet = """
            /* ===== Global Styles ===== */
            QMainWindow {
                background: #FFFFFF;
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
            }

            QWidget {
                background: #FFFFFF;
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
            }

            /* ===== Header Styles ===== */
            QWidget#headerBar {
                background: #FFFFFF;
                border: none;
                border-bottom: 2px solid #E0E0E0;
                border-radius: 0px;
                padding: 15px;
            }

            QLabel#academyTitle {
                color: #0D6EFD;
                background: transparent;
                font-size: 26pt;
                font-weight: 700;
            }

            QLabel#academySubtitle {
                color: #6C757D;
                background: transparent;
                font-size: 13pt;
                font-weight: 500;
            }

            /* ===== Preview Areas (Cards) ===== */
            QLabel#previewArea {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                padding: 20px;
                color: #6C757D;
                font-size: 11pt;
                font-weight: 500;
            }

            /* ===== Buttons - Primary (Soft Blue) ===== */
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-size: 10pt;
                font-weight: 600;
                min-height: 20px;
            }

            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8FC9F0, stop:1 #7CB9E8);
            }

            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6BA3D0, stop:1 #5A92BF);
            }

            QPushButton:disabled {
                background: #E9ECEF;
                color: #ADB5BD;
            }

            /* ===== Button - Success (Soft Green for Scan) ===== */
            QPushButton#btnScan {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #77DD77, stop:1 #5FCC5F);
                font-size: 11pt;
                padding: 14px 28px;
                font-weight: 700;
            }

            QPushButton#btnScan:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #88EE88, stop:1 #70DD70);
            }

            QPushButton#btnScan:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5FCC5F, stop:1 #4EBB4E);
            }

            /* ===== Button - Danger (Soft Red for Cancel) ===== */
            QPushButton#btnCancel {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FF6B6B, stop:1 #EE5A5A);
            }

            QPushButton#btnCancel:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FF7C7C, stop:1 #FF6B6B);
            }

            QPushButton#btnCancel:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #EE5A5A, stop:1 #DD4949);
            }

            /* ===== Button - Secondary (Configure, Upload) ===== */
            QPushButton#btnSecondary {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FFE5B4, stop:1 #FFD89F);
                color: #8B4513;
                border: none;
                border-radius: 10px;
            }

            QPushButton#btnSecondary:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FFF0D1, stop:1 #FFE5B4);
                color: #8B4513;
            }

            QPushButton#btnSecondary:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FFD89F, stop:1 #FFCB8A);
                color: #8B4513;
            }

            /* ===== Table Widget ===== */
            QTableWidget {
                background: #FFFFFF;
                alternate-background-color: #FFFFFF;
                gridline-color: #E0E0E0;
                border: 1px solid #DEE2E6;
                border-radius: 6px;
                selection-background-color: #FFFFFF;
                color: #212529;
                padding: 5px;
            }

            QTableWidget::item {
                padding: 8px;
                border: none;
                border-bottom: 1px solid #F0F0F0;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }

            QHeaderView {
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }

            QTableWidget::item:selected {
                background: #FFFFFF;
                color: #0D6EFD;
                font-weight: 600;
            }

            QTableWidget::item:hover {
                background: #FFFFFF;
                color: #0D6EFD;
            }

            QHeaderView::section {
                background: #FFFFFF;
                color: #0D6EFD;
                padding: 12px 8px;
                border: none;
                border-bottom: 2px solid #0D6EFD;
                border-right: 1px solid #E0E0E0;
                font-weight: 700;
                font-size: 10pt;
            }

            QHeaderView::section:first {
                border-top-left-radius: 6px;
            }

            QHeaderView::section:last {
                border-top-right-radius: 6px;
                border-right: none;
            }

            /* ===== Group Box (Statistics Panel) ===== */
            QGroupBox {
                background: #FFFFFF;
                border: 1px solid #DEE2E6;
                border-radius: 6px;
                margin-top: 16px;
                padding: 20px 15px 15px 15px;
                font-weight: 700;
                font-size: 11pt;
                color: #212529;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 15px;
                top: 8px;
                padding: 0 8px;
                background: #FFFFFF;
                color: #0D6EFD;
                font-weight: 700;
            }

            QGroupBox QLabel {
                background: transparent;
                color: #212529;
                font-size: 10pt;
                font-weight: 600;
                padding: 10px;
            }

            /* ===== Progress Bar ===== */
            QProgressBar {
                border: 1px solid #DEE2E6;
                border-radius: 6px;
                text-align: center;
                background: #FFFFFF;
                color: #212529;
                font-weight: 600;
                height: 28px;
            }

            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7CB9E8, stop:1 #77DD77);
                border-radius: 4px;
            }

            /* ===== Splitter ===== */
            QSplitter::handle {
                background: #E9ECEF;
                border-radius: 2px;
            }

            QSplitter::handle:hover {
                background: #7CB9E8;
            }

            QSplitter::handle:pressed {
                background: #6BA3D0;
            }

            /* ===== Menu Bar ===== */
            QMenuBar {
                background: #FFFFFF;
                border-bottom: 1px solid #E0E0E0;
                color: #212529;
                padding: 5px;
            }

            QMenuBar::item {
                background: transparent;
                padding: 8px 12px;
                border-radius: 4px;
                color: #212529;
            }

            QMenuBar::item:selected {
                background: #FFFFFF;
                color: #0D6EFD;
                font-weight: 600;
            }

            QMenuBar::item:pressed {
                background: #FFFFFF;
                color: #0D6EFD;
            }

            /* ===== Menu (Dropdown) ===== */
            QMenu {
                background: #FFFFFF;
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                padding: 8px;
                color: #212529;
            }

            QMenu::item {
                padding: 10px 30px 10px 15px;
                border-radius: 4px;
            }

            QMenu::item:selected {
                background: #FFFFFF;
                color: #0D6EFD;
                font-weight: 600;
            }

            QMenu::separator {
                height: 1px;
                background: #E0E0E0;
                margin: 5px 10px;
            }

            /* ===== Tool Bar ===== */
            QToolBar {
                background: #FFFFFF;
                border: none;
                border-bottom: 1px solid #E0E0E0;
                spacing: 15px;
                padding: 10px 15px;
            }

            QToolBar QToolButton {
                background: transparent;
                border: none;
                border-radius: 4px;
                padding: 8px 12px;
                color: #212529;
                font-weight: 600;
            }

            QToolBar QToolButton:hover {
                background: #FFFFFF;
                color: #0D6EFD;
            }

            QToolBar QToolButton:pressed {
                background: #FFFFFF;
                color: #0D6EFD;
            }

            QToolBar::separator {
                background: #E0E0E0;
                width: 1px;
                margin: 5px;
            }

            /* ===== Status Bar ===== */
            QStatusBar {
                background: #FFFFFF;
                border-top: 1px solid #E0E0E0;
                color: #6C757D;
                padding: 8px 15px;
                font-weight: 500;
            }

            QStatusBar::item {
                border: none;
            }

            /* ===== Scroll Bars ===== */
            QScrollBar:vertical {
                background: #FFFFFF;
                width: 10px;
                border-radius: 5px;
                margin: 0px;
                border: 1px solid #E0E0E0;
            }

            QScrollBar::handle:vertical {
                background: #DEE2E6;
                border-radius: 5px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background: #ADB5BD;
            }

            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }

            QScrollBar:horizontal {
                background: #FFFFFF;
                height: 10px;
                border-radius: 5px;
                border: 1px solid #E0E0E0;
            }

            QScrollBar::handle:horizontal {
                background: #DEE2E6;
                border-radius: 5px;
                min-width: 30px;
            }

            QScrollBar::handle:horizontal:hover {
                background: #ADB5BD;
            }

            /* ===== Input Fields ===== */
            QLineEdit, QTextEdit {
                background: #FFFFFF;
                border: 1px solid #DEE2E6;
                border-radius: 4px;
                padding: 10px 12px;
                color: #212529;
                selection-background-color: #FFFFFF;
                selection-color: #0D6EFD;
            }

            QLineEdit:focus, QTextEdit:focus {
                border: 2px solid #0D6EFD;
            }

            /* ===== Combo Box ===== */
            QComboBox {
                background: #FFFFFF;
                border: 1px solid #DEE2E6;
                border-radius: 4px;
                padding: 10px 12px;
                color: #212529;
            }

            QComboBox:hover {
                border: 2px solid #0D6EFD;
            }

            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }

            /* ===== Labels ===== */
            QLabel {
                background: transparent;
                color: #212529;
                font-size: 10pt;
            }
        """
        self.setStyleSheet(stylesheet)

        # Apply object names for specific styling
        self.btn_scan.setObjectName("btnScan")
        self.btn_cancel.setObjectName("btnCancel")
        self.btn_configure.setObjectName("btnSecondary")

    # ========== Event Handlers ==========

    def _configure_exam(self):
        """Open exam configuration dialog"""
        dialog = ExamConfigDialog(self.exam_settings, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            old_question_count = self.exam_settings.total_questions
            self.exam_settings = dialog.get_settings()
            self.results_manager = ResultsManager(self.exam_settings)
            self._update_results_table_headers()

            # Rebuild answer key grid if question count changed
            if old_question_count != self.exam_settings.total_questions:
                self._rebuild_answer_key_grid()

            self.statusbar.showMessage(
                f"Exam configured: {self.exam_settings.name} "
                f"({self.exam_settings.total_questions} questions, "
                f"{len(self.exam_settings.sections)} sections)"
            )

    def _upload_answer_key(self):
        """Upload and process answer key OMR"""
        fname, _ = QFileDialog.getOpenFileName(
            self, "Open Answer Key",
            "", "Images (*.png *.jpg *.jpeg);;PDF Files (*.pdf)"
        )
        if not fname:
            return

        try:
            arr = self._load_image_or_pdf(fname)
            if arr is None:
                return

            # Process answer key
            proc_img = cv2.resize(arr, Config.PROCESSING_SIZE)
            detected = OMRProcessor.detect_answers(
                proc_img,
                Config.ROI_ANSWERS,
                self.exam_settings.total_questions
            )

            self.exam_settings.answer_key = detected
            self.answer_key_image = arr

            # Update answer key grid combo boxes
            for i, answer in enumerate(detected):
                if i < len(self.answer_key_combos):
                    if answer in ['A', 'B', 'C', 'D', 'NULL']:
                        self.answer_key_combos[i].setCurrentText(answer)

            self._update_preview_images()
            self.statusbar.showMessage(
                f"Answer key loaded: {len(detected)} answers detected"
            )

            QMessageBox.information(
                self, "Answer Key Loaded",
                f"Successfully detected {len(detected)} answers from OMR sheet!\n\n"
                f"The answer key grid has been populated. You can review and edit it if needed."
            )

        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load answer key: {str(e)}")

    def _clear_answer_key(self):
        """Clear loaded answer key"""
        if self.exam_settings.answer_key:
            reply = QMessageBox.question(
                self, "Clear Answer Key",
                "Are you sure you want to clear the answer key?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.exam_settings.answer_key = []
                self.answer_key_image = None
                self._update_preview_images()
                self.statusbar.showMessage("Answer key cleared")

    def _upload_student_sheets(self):
        """Upload student OMR sheets"""
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Student OMR Sheets",
            "", "Images (*.png *.jpg *.jpeg);;PDF Files (*.pdf)"
        )
        if not files:
            return

        self.processing_queue.clear()
        self.sheets_list.clear()
        sheet_number = 1

        for filepath in files:
            if filepath.lower().endswith('.pdf'):
                if not PDF_AVAILABLE:
                    QMessageBox.warning(
                        self, "PDF Support",
                        "PDF support not available. Install pdf2image and poppler."
                    )
                    continue
                try:
                    pages = convert_from_path(filepath, dpi=Config.PDF_DPI)
                    for pil_img in pages:
                        arr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                        arr = self._clamp_image_size(arr)
                        self.processing_queue.append(arr)
                        # Add to list
                        self.sheets_list.addItem(f"Sheet {sheet_number}")
                        sheet_number += 1
                except Exception as e:
                    QMessageBox.warning(self, "PDF Error", f"Failed to load {filepath}: {str(e)}")
            else:
                img = cv2.imread(filepath)
                if img is not None:
                    img = self._clamp_image_size(img)
                    self.processing_queue.append(img)
                    # Add to list
                    filename = Path(filepath).name
                    self.sheets_list.addItem(f"Sheet {sheet_number}: {filename[:20]}")
                    sheet_number += 1

        # Update count label
        count = len(self.processing_queue)
        self.sheets_count_label.setText(f"{count} sheet{'s' if count != 1 else ''} loaded")

        # Auto-select first sheet
        if count > 0:
            self.sheets_list.setCurrentRow(0)
            self.current_preview_index = 0
            self._update_preview()

        self.statusbar.showMessage(f"Loaded {count} sheets")

    def _start_scanning(self):
        """Start OMR scanning process"""
        if not self.processing_queue:
            QMessageBox.warning(self, "No Sheets", "Please upload student sheets first.")
            return

        if not self.exam_settings.answer_key:
            reply = QMessageBox.question(
                self, "No Answer Key",
                "No answer key loaded. All answers will be marked as incorrect. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
            # Generate dummy key
            self.exam_settings.answer_key = ['A'] * self.exam_settings.total_questions

        # Clear previous results
        self.results_manager.clear_all()
        self.results_table.setRowCount(0)

        # Setup UI for scanning
        self.btn_scan.setVisible(False)
        self.btn_cancel.setVisible(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(len(self.processing_queue))

        # Create and start scan thread
        self.scan_thread = OMRScanThread(
            images=self.processing_queue,
            settings=self.exam_settings,
            answer_key=self.exam_settings.answer_key,
            show_debug_roi=self.show_debug_roi
        )

        # Connect signals
        self.scan_thread.progress_update.connect(self._on_scan_progress)
        self.scan_thread.result_ready.connect(self._on_result_ready)
        self.scan_thread.scan_complete.connect(self._on_scan_complete)
        self.scan_thread.error_occurred.connect(self._on_scan_error)

        # Start scanning
        self.scan_thread.start()
        self.statusbar.showMessage("Scanning in progress...")

    def _cancel_scanning(self):
        """Cancel ongoing scan"""
        if self.scan_thread and self.scan_thread.isRunning():
            self.scan_thread.cancel()
            self.statusbar.showMessage("Cancelling scan...")

    def _on_scan_progress(self, current: int, total: int, message: str):
        """Handle scan progress update"""
        self.progress_bar.setValue(current)
        self.statusbar.showMessage(f"[{current}/{total}] {message}")

    def _on_result_ready(self, result: StudentResult):
        """Handle new scan result"""
        self.results_manager.add_result(result)
        self._add_result_to_table(result)
        self._update_statistics()

        # Update preview to show current sheet
        if result.raw_image is not None:
            self.current_preview_image = result.raw_image
            self._update_preview_images()

    def _on_scan_complete(self, processed: int, failed: int):
        """Handle scan completion"""
        self.btn_scan.setVisible(True)
        self.btn_cancel.setVisible(False)
        self.progress_bar.setVisible(False)

        message = f"Scan complete: {processed} processed"
        if failed > 0:
            message += f", {failed} failed"

        self.statusbar.showMessage(message)
        QMessageBox.information(self, "Scan Complete", message)

        # Highlight topper
        self._highlight_topper()

    def _on_scan_error(self, error_message: str):
        """Handle scan error"""
        self.statusbar.showMessage(f"Error: {error_message}")

    def _recalculate_scores(self):
        """Recalculate all scores with current answer key"""
        if not self.results_manager.results:
            QMessageBox.information(self, "No Results", "No results to recalculate.")
            return

        if not self.exam_settings.answer_key:
            QMessageBox.warning(self, "No Answer Key", "Please load an answer key first.")
            return

        self.results_manager.recalculate_all_scores(self.exam_settings.answer_key)
        self._refresh_results_table()
        self._update_statistics()
        self._highlight_topper()
        self.statusbar.showMessage("Scores recalculated")

    def _view_selected_answers(self):
        """View detailed answers for selected student"""
        row = self.results_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select a student row first.")
            return

        result = self.results_manager.get_result_by_index(row)
        if result:
            dialog = AnswerDetailsDialog(result, self.exam_settings, self)
            dialog.exec()

    def _clear_results(self):
        """Clear all scan results"""
        if self.results_manager.results:
            reply = QMessageBox.question(
                self, "Clear Results",
                "Are you sure you want to clear all results?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.results_manager.clear_all()
                self.results_table.setRowCount(0)
                self._update_statistics()
                self.statusbar.showMessage("Results cleared")

    def _export_csv(self):
        """Export results to CSV"""
        if not self.results_manager.results:
            QMessageBox.warning(self, "No Results", "No results to export.")
            return

        fname, _ = QFileDialog.getSaveFileName(
            self, "Save CSV",
            f"{self.exam_settings.name}_results.csv",
            "CSV Files (*.csv)"
        )
        if fname:
            try:
                self.results_manager.export_to_csv(fname)
                QMessageBox.information(self, "Success", f"Results exported to:\n{fname}")
                self.statusbar.showMessage(f"Exported to {fname}")
            except Exception as e:
                QMessageBox.warning(self, "Export Error", str(e))

    def _export_json(self):
        """Export detailed results to JSON"""
        if not self.results_manager.results:
            QMessageBox.warning(self, "No Results", "No results to export.")
            return

        fname, _ = QFileDialog.getSaveFileName(
            self, "Save JSON",
            f"{self.exam_settings.name}_detailed.json",
            "JSON Files (*.json)"
        )
        if fname:
            try:
                self.results_manager.export_detailed_json(fname)
                QMessageBox.information(self, "Success", f"Detailed results exported to:\n{fname}")
                self.statusbar.showMessage(f"Exported to {fname}")
            except Exception as e:
                QMessageBox.warning(self, "Export Error", str(e))

    def _save_template(self):
        """Save current exam settings as template"""
        fname, _ = QFileDialog.getSaveFileName(
            self, "Save Exam Template",
            str(Config.TEMPLATES_DIR / f"{self.exam_settings.name}.json"),
            "JSON Files (*.json)"
        )
        if fname:
            try:
                self.exam_settings.save_template(fname)
                QMessageBox.information(self, "Success", f"Template saved to:\n{fname}")
            except Exception as e:
                QMessageBox.warning(self, "Save Error", str(e))

    def _load_template(self):
        """Load exam settings from template"""
        fname, _ = QFileDialog.getOpenFileName(
            self, "Load Exam Template",
            str(Config.TEMPLATES_DIR),
            "JSON Files (*.json)"
        )
        if fname:
            try:
                self.exam_settings = ExamSettings.load_template(fname)
                self.results_manager = ResultsManager(self.exam_settings)
                self._update_results_table_headers()
                self.statusbar.showMessage(f"Template loaded: {self.exam_settings.name}")
            except Exception as e:
                QMessageBox.warning(self, "Load Error", str(e))

    def _new_exam(self):
        """Create new exam (reset current state)"""
        if self.results_manager.results:
            reply = QMessageBox.question(
                self, "New Exam",
                "Current results will be cleared. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

        self.exam_settings = self._load_default_settings()
        self.results_manager = ResultsManager(self.exam_settings)
        self.results_table.setRowCount(0)
        self.processing_queue.clear()
        self._update_results_table_headers()
        self._update_statistics()
        self.statusbar.showMessage("New exam created")

    def _toggle_debug_roi(self, checked: bool):
        """Toggle debug ROI display"""
        self.show_debug_roi = checked
        status = "enabled" if checked else "disabled"
        self.statusbar.showMessage(f"Debug ROI {status}")

    def _show_about(self):
        """Show about dialog"""
        about_text = f"""
        <h2>{Config.APP_NAME} v{Config.VERSION}</h2>
        <p><b>{Config.ORGANIZATION}</b></p>
        <p>Advanced OMR Scanner with flexible configuration</p>
        <p>Features:</p>
        <ul>
            <li>Custom question count and marking schemes</li>
            <li>Flexible section configuration</li>
            <li>Multi-threaded processing</li>
            <li>Template save/load functionality</li>
            <li>Detailed answer analysis</li>
        </ul>
        <p>Developed by High-Flyer Solutions</p>
        """
        QMessageBox.about(self, "About", about_text)

    def _show_docs(self):
        """Show documentation"""
        docs_text = """
        Quick Start Guide:

        1. Configure Exam (Ctrl+Shift+C):
           - Set number of questions
           - Define marking scheme
           - Configure sections

        2. Upload Answer Key (Ctrl+K):
           - Scan the answer key OMR sheet

        3. Upload Student Sheets:
           - Select one or more OMR images/PDFs

        4. Scan All:
           - Process all uploaded sheets

        5. Export Results (Ctrl+E):
           - Save as CSV or detailed JSON

        For detailed documentation, visit:
        [Documentation URL]
        """
        QMessageBox.information(self, "Documentation", docs_text)

    # ========== Helper Methods ==========

    def _load_image_or_pdf(self, filepath: str) -> Optional[np.ndarray]:
        """Load image from file or PDF"""
        if filepath.lower().endswith('.pdf'):
            if not PDF_AVAILABLE:
                QMessageBox.warning(
                    self, "PDF Support",
                    "PDF support not available. Install pdf2image and poppler."
                )
                return None
            try:
                pages = convert_from_path(filepath, dpi=Config.PDF_DPI)
                if pages:
                    return cv2.cvtColor(np.array(pages[0]), cv2.COLOR_RGB2BGR)
            except Exception as e:
                QMessageBox.warning(self, "PDF Error", str(e))
                return None
        else:
            img = cv2.imread(filepath)
            if img is None:
                QMessageBox.warning(self, "Image Error", "Failed to load image")
            return img

    def _clamp_image_size(self, img: np.ndarray) -> np.ndarray:
        """Clamp image size to prevent memory issues"""
        h, w = img.shape[:2]
        if max(h, w) <= Config.MAX_IMAGE_DIM:
            return img
        scale = Config.MAX_IMAGE_DIM / float(max(h, w))
        new_w = int(w * scale)
        new_h = int(h * scale)
        return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

    def _bgr_to_qpixmap(self, img: np.ndarray, max_width: int = 550) -> QPixmap:
        """Convert BGR image to QPixmap"""
        h, w = img.shape[:2]
        if w > max_width:
            scale = max_width / float(w)
            img = cv2.resize(img, (int(w * scale), int(h * scale)))

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h2, w2 = img_rgb.shape[:2]
        qimg = QImage(img_rgb.data, w2, h2, 3 * w2, QImage.Format.Format_RGB888)
        return QPixmap.fromImage(qimg)

    def _update_preview_images(self):
        """Update preview images (deprecated in new three-column layout)"""
        # In the new three-column layout, the preview panel shows selected sheets
        # This method is kept for compatibility but does nothing
        pass

    def _update_results_table_headers(self):
        """Update table headers based on sections"""
        headers = ["#", "Roll No", "Total Score", "Correct", "Wrong", "Skipped"]
        for section in self.exam_settings.sections:
            headers.append(f"{section.name}")

        self.results_table.setColumnCount(len(headers))
        self.results_table.setHorizontalHeaderLabels(headers)
        # Keep # column fixed width
        self.results_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.results_table.setColumnWidth(0, 40)

    def _add_result_to_table(self, result: StudentResult):
        """Add a single result to the table"""
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)

        # Column 0: Row number (#)
        num_item = QTableWidgetItem(str(row + 1))
        num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        num_item.setForeground(QBrush(QColor("#6C757D")))
        num_font = QFont("Arial", 10)
        num_font.setBold(True)
        num_item.setFont(num_font)
        self.results_table.setItem(row, 0, num_item)

        # Column 1: Roll number (editable)
        roll_item = QTableWidgetItem(result.roll_number)
        roll_item.setFlags(roll_item.flags() | Qt.ItemFlag.ItemIsEditable)
        self.results_table.setItem(row, 1, roll_item)

        # Column 2: Total score
        self.results_table.setItem(row, 2, QTableWidgetItem(f"{result.total_score:.2f}"))

        # Column 3-5: Statistics
        self.results_table.setItem(row, 3, QTableWidgetItem(str(result.correct_count)))
        self.results_table.setItem(row, 4, QTableWidgetItem(str(result.incorrect_count)))
        self.results_table.setItem(row, 5, QTableWidgetItem(str(result.skipped_count)))

        # Section scores (starting from column 6)
        for i, section in enumerate(self.exam_settings.sections):
            score = result.section_score(section)
            item = QTableWidgetItem(f"{score:.2f}")
            item.setForeground(QBrush(QColor(section.color)))
            self.results_table.setItem(row, 6 + i, item)

    def _refresh_results_table(self):
        """Refresh entire results table"""
        self.results_table.setRowCount(0)
        for result in self.results_manager.results:
            self._add_result_to_table(result)

    def _update_statistics(self):
        """Update statistics panel"""
        stats = self.results_manager.get_statistics()
        if stats:
            self.stat_total.setText(f"Students: {stats['total_students']}")
            self.stat_avg.setText(f"Average: {stats['average_score']:.2f}")
            self.stat_highest.setText(f"Highest: {stats['highest_score']:.2f}")
            self.stat_topper.setText(f"Topper: {stats['topper_roll']}")
        else:
            self.stat_total.setText("Students: 0")
            self.stat_avg.setText("Average: 0.00")
            self.stat_highest.setText("Highest: 0.00")
            self.stat_topper.setText("Topper: -")

    def _highlight_topper(self):
        """Highlight the topper row in the table with colored text"""
        # Clear previous highlights - restore default text color
        for r in range(self.results_table.rowCount()):
            for c in range(self.results_table.columnCount()):
                item = self.results_table.item(r, c)
                if item:
                    item.setBackground(QBrush())
                    # Restore section colors or default color
                    if c >= 6:  # Section score columns (now starting from column 6)
                        section_idx = c - 6
                        if section_idx < len(self.exam_settings.sections):
                            section = self.exam_settings.sections[section_idx]
                            item.setForeground(QBrush(QColor(section.color)))
                    elif c == 0:  # Keep # column gray
                        item.setForeground(QBrush(QColor('#6C757D')))
                    else:
                        item.setForeground(QBrush(QColor('#212529')))  # Default text color

        # Highlight topper with gold text only
        topper = self.results_manager.get_topper()
        if topper:
            for i, result in enumerate(self.results_manager.results):
                if result == topper:
                    for c in range(self.results_table.columnCount()):
                        item = self.results_table.item(i, c)
                        if item and c > 0:  # Don't change # column color
                            item.setForeground(QBrush(QColor('#FF8C00')))  # Gold/orange text for topper
                            font = item.font()
                            font.setBold(True)
                            item.setFont(font)
                    break

    def _on_table_cell_clicked(self, row: int, col: int):
        """Handle table cell click"""
        result = self.results_manager.get_result_by_index(row)
        if result and result.raw_image is not None:
            self.current_preview_image = result.raw_image
            self._update_preview_images()

    def _on_table_cell_changed(self, row: int, col: int):
        """Handle table cell edit (roll number)"""
        if col == 1:  # Roll number column (now column 1, not 0)
            new_roll = self.results_table.item(row, col).text().strip()
            self.results_manager.update_roll_number(row, new_roll)
            self.statusbar.showMessage(f"Roll number updated to: {new_roll}")


class ResultsWindow(QMainWindow):
    """Separate window for displaying scan results and statistics"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_app = parent
        self.setWindowTitle("Scan Results & Statistics")
        self.setMinimumSize(1000, 600)
        self.resize(1200, 700)

        # Main widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title = QLabel("<b style='font-size: 14pt; color: #0D6EFD;'>📊 Scan Results & Statistics</b>")
        title.setStyleSheet("background: transparent;")
        layout.addWidget(title)

        # Statistics panel placeholder
        self.stats_widget = QGroupBox("Statistics")
        self.stats_layout = QHBoxLayout(self.stats_widget)
        layout.addWidget(self.stats_widget)

        # Results table placeholder
        self.table_container = QWidget()
        self.table_layout = QVBoxLayout(self.table_container)
        self.table_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.table_container, stretch=1)

        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.btn_view_answers = QPushButton("👁 View Answer Details")
        self.btn_view_answers.clicked.connect(self._view_selected_answers)
        self.btn_view_answers.setMinimumHeight(32)

        self.btn_export_csv = QPushButton("💾 Export CSV")
        self.btn_export_csv.clicked.connect(self._export_csv)
        self.btn_export_csv.setMinimumHeight(32)

        self.btn_export_json = QPushButton("📄 Export JSON")
        self.btn_export_json.clicked.connect(self._export_json)
        self.btn_export_json.setMinimumHeight(32)

        button_layout.addStretch()
        button_layout.addWidget(self.btn_view_answers)
        button_layout.addWidget(self.btn_export_csv)
        button_layout.addWidget(self.btn_export_json)

        layout.addLayout(button_layout)

        # Apply same theme as main window
        self._apply_theme()

    def set_table_and_stats(self, table, stat_total, stat_avg, stat_highest, stat_topper):
        """Set the results table and statistics widgets"""
        # Add statistics labels
        for label in [stat_total, stat_avg, stat_highest, stat_topper]:
            self.stats_layout.addWidget(label)

        # Add results table
        self.table_layout.addWidget(table)
        self.results_table = table

    def _view_selected_answers(self):
        """View detailed answers for selected student"""
        if not self.parent_app:
            return

        row = self.results_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select a student row first.")
            return

        result = self.parent_app.results_manager.get_result_by_index(row)
        if result:
            dialog = AnswerDetailsDialog(result, self.parent_app.exam_settings, self)
            dialog.exec()

    def _export_csv(self):
        """Export results to CSV"""
        if self.parent_app:
            self.parent_app._export_csv()

    def _export_json(self):
        """Export results to JSON"""
        if self.parent_app:
            self.parent_app._export_json()

    def _apply_theme(self):
        """Apply theme to match main window"""
        stylesheet = """
            QMainWindow {
                background: #FFFFFF;
            }
            QWidget {
                background: #FFFFFF;
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QGroupBox {
                background: #FFFFFF;
                border: 1px solid #DEE2E6;
                border-radius: 6px;
                margin-top: 16px;
                padding: 20px 15px 15px 15px;
                font-weight: 700;
                font-size: 11pt;
                color: #212529;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 15px;
                top: 8px;
                padding: 0 8px;
                background: #FFFFFF;
                color: #0D6EFD;
                font-weight: 700;
            }
            QGroupBox QLabel {
                background: transparent;
                color: #212529;
                font-size: 10pt;
                font-weight: 600;
                padding: 10px;
            }
        """
        self.setStyleSheet(stylesheet)


class AnswerDetailsDialog(QDialog):
    """Dialog showing detailed answer-by-answer breakdown"""

    def __init__(self, result: StudentResult, settings: ExamSettings, parent=None):
        super().__init__(parent)
        self.result = result
        self.settings = settings
        self.setWindowTitle(f"Answer Details - {result.roll_number}")
        self.setMinimumSize(1000, 700)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        # Header info
        info_text = (
            f"<b>Roll No:</b> {self.result.roll_number} | "
            f"<b>Total Score:</b> {self.result.total_score:.2f} | "
            f"<b>Correct:</b> {self.result.correct_count} | "
            f"<b>Wrong:</b> {self.result.incorrect_count} | "
            f"<b>Skipped:</b> {self.result.skipped_count}"
        )
        info_label = QLabel(info_text)
        layout.addWidget(info_label)

        # Table
        table = QTableWidget()
        table.setColumnCount(7)  # Added one column for row numbers
        table.setHorizontalHeaderLabels(["#", "Q.No", "Student", "Key", "Status", "Section", "Marks"])
        table.setRowCount(len(self.result.answers))
        # Hide vertical header to avoid locale numeral issues
        table.verticalHeader().setVisible(False)
        # Set # column width
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(0, 40)

        for i, answer in enumerate(self.result.answers):
            # Column 0: Row number (#)
            num_item = QTableWidgetItem(str(i + 1))
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            num_item.setForeground(QBrush(QColor("#6C757D")))
            num_font = QFont("Arial", 10)
            num_font.setBold(True)
            num_item.setFont(num_font)
            table.setItem(i, 0, num_item)

            # Column 1: Q.No
            qno_item = QTableWidgetItem(str(answer.question_number))
            qno_font = QFont("Arial", 10)
            qno_item.setFont(qno_font)
            table.setItem(i, 1, qno_item)

            # Column 2: Student answer
            table.setItem(i, 2, QTableWidgetItem(answer.student_answer))

            # Column 3: Correct answer (Key)
            table.setItem(i, 3, QTableWidgetItem(answer.correct_answer))

            # Column 4: Status
            status_item = QTableWidgetItem(answer.status)
            if answer.status == "Correct":
                status_item.setBackground(QBrush(QColor("#1e8a3e")))
                status_item.setForeground(QBrush(QColor("white")))
            elif answer.status == "Incorrect":
                status_item.setBackground(QBrush(QColor("#d32f2f")))
                status_item.setForeground(QBrush(QColor("white")))
            else:
                status_item.setBackground(QBrush(QColor("#ff9800")))
            table.setItem(i, 4, status_item)

            # Column 5: Section
            table.setItem(i, 5, QTableWidgetItem(answer.section or "-"))

            # Column 6: Marks
            marks_item = QTableWidgetItem(f"{answer.marks_awarded:.2f}")
            marks_font = QFont("Arial", 10)
            marks_item.setFont(marks_font)
            table.setItem(i, 6, marks_item)

        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(table)

        # Close button
        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        btn_box.rejected.connect(self.close)
        layout.addWidget(btn_box)


def main():
    """Application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName(Config.APP_NAME)
    app.setOrganizationName(Config.ORGANIZATION)

    # Force English locale for standard Arabic numerals (1,2,3)
    QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))

    # License verification
    attempt_count = 0
    max_attempts = 3
    license_valid = False

    while attempt_count < max_attempts and not license_valid:
        # Check cached license first
        cached_key = LicenseManager.read_cached_license()
        if cached_key:
            is_valid, msg = LicenseManager.verify_license_remote(cached_key)
            if is_valid:
                license_valid = True
                break

        # Show license dialog
        dialog = LicenseDialog(allow_skip=(attempt_count == max_attempts - 1))
        if dialog.exec() == QDialog.DialogCode.Accepted:
            key = dialog.get_license_key()
            if key:
                license_valid = True
                break
        else:
            attempt_count += 1

    if not license_valid:
        QMessageBox.critical(None, "License Required", "Valid license is required to run this application.")
        sys.exit(1)

    # Create and show main window
    window = SmartScanApp()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
