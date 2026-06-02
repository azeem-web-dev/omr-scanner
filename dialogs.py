"""
Advanced Configuration Dialogs for Smart Scan OMR System
Includes exam settings, section configuration, and marking scheme setup
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QPushButton, QSpinBox, QDoubleSpinBox, QTableWidget, QTableWidgetItem,
    QDialogButtonBox, QMessageBox, QColorDialog, QHeaderView, QGroupBox,
    QComboBox, QTextEdit, QFileDialog, QWidget, QScrollArea, QListWidget,
    QSplitter, QListWidgetItem, QWizard, QWizardPage, QProgressBar, QCheckBox
)
from PyQt6.QtGui import QColor, QBrush, QFont
from PyQt6.QtCore import Qt
from config import ExamSettings, Section, Config, Subject, Topic, SubjectAllocation
from candidate_database import Candidate, CandidateDatabase
import os


class ExamConfigDialog(QDialog):
    """
    Advanced dialog for configuring exam settings including:
    - Total number of questions
    - Marking scheme (correct/wrong/skipped)
    - Section configuration
    - Answer key setup
    """

    def __init__(self, current_settings: ExamSettings = None, parent=None):
        super().__init__(parent)
        self.settings = current_settings or ExamSettings()
        self.setWindowTitle("Exam Configuration")
        self.setMinimumSize(1000, 750)
        self.resize(1100, 800)
        self._init_ui()
        self._apply_theme()
        self._load_current_settings()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(20)

        # Header
        header = QLabel("<b style='font-size: 16pt; color: #0D6EFD;'>Configure Exam Settings</b>")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(header)

        # Scrollable content area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(20)

        # Basic Settings Group
        basic_group = QGroupBox("Basic Settings")
        basic_layout = QVBoxLayout()
        basic_layout.setSpacing(15)

        # Exam Name
        name_layout = QHBoxLayout()
        name_label = QLabel("Exam Name:")
        name_label.setMinimumWidth(150)
        name_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.exam_name_input = QLineEdit()
        self.exam_name_input.setPlaceholderText("e.g., Mid-Term Exam 2025")
        self.exam_name_input.setMinimumHeight(35)
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.exam_name_input, stretch=1)
        basic_layout.addLayout(name_layout)

        # Total Questions
        questions_layout = QHBoxLayout()
        questions_label = QLabel("Total Questions:")
        questions_label.setMinimumWidth(150)
        questions_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.total_questions_spin = QSpinBox()
        self.total_questions_spin.setRange(1, 500)
        self.total_questions_spin.setValue(160)
        self.total_questions_spin.setSuffix(" questions")
        self.total_questions_spin.setMinimumHeight(35)
        self.total_questions_spin.setMinimumWidth(200)
        questions_layout.addWidget(questions_label)
        questions_layout.addWidget(self.total_questions_spin)
        questions_layout.addStretch()
        basic_layout.addLayout(questions_layout)

        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)

        # Marking Scheme Group
        marking_group = QGroupBox("Marking Scheme")
        marking_layout = QVBoxLayout()
        marking_layout.setSpacing(15)

        # Marks for Correct
        correct_layout = QHBoxLayout()
        correct_label = QLabel("Marks for Correct:")
        correct_label.setMinimumWidth(150)
        correct_label.setStyleSheet("font-weight: 600; color: #198754;")
        self.marks_correct_spin = QDoubleSpinBox()
        self.marks_correct_spin.setRange(0, 100)
        self.marks_correct_spin.setValue(1.0)
        self.marks_correct_spin.setSingleStep(0.25)
        self.marks_correct_spin.setPrefix("+ ")
        self.marks_correct_spin.setMinimumHeight(35)
        self.marks_correct_spin.setMinimumWidth(200)
        correct_layout.addWidget(correct_label)
        correct_layout.addWidget(self.marks_correct_spin)
        correct_layout.addStretch()
        marking_layout.addLayout(correct_layout)

        # Marks for Wrong
        wrong_layout = QHBoxLayout()
        wrong_label = QLabel("Marks for Wrong:")
        wrong_label.setMinimumWidth(150)
        wrong_label.setStyleSheet("font-weight: 600; color: #DC3545;")
        self.marks_wrong_spin = QDoubleSpinBox()
        self.marks_wrong_spin.setRange(-100, 100)
        self.marks_wrong_spin.setValue(0.0)
        self.marks_wrong_spin.setSingleStep(0.25)
        self.marks_wrong_spin.setPrefix("- ")
        self.marks_wrong_spin.setMinimumHeight(35)
        self.marks_wrong_spin.setMinimumWidth(200)
        wrong_layout.addWidget(wrong_label)
        wrong_layout.addWidget(self.marks_wrong_spin)
        wrong_layout.addStretch()
        marking_layout.addLayout(wrong_layout)

        # Marks for Skipped
        skipped_layout = QHBoxLayout()
        skipped_label = QLabel("Marks for Skipped:")
        skipped_label.setMinimumWidth(150)
        skipped_label.setStyleSheet("font-weight: 600; color: #FFA500;")
        self.marks_skipped_spin = QDoubleSpinBox()
        self.marks_skipped_spin.setRange(-100, 100)
        self.marks_skipped_spin.setValue(0.0)
        self.marks_skipped_spin.setSingleStep(0.25)
        self.marks_skipped_spin.setMinimumHeight(35)
        self.marks_skipped_spin.setMinimumWidth(200)
        skipped_layout.addWidget(skipped_label)
        skipped_layout.addWidget(self.marks_skipped_spin)
        skipped_layout.addStretch()
        marking_layout.addLayout(skipped_layout)

        # Marking example
        self.marking_example = QLabel()
        self.marking_example.setStyleSheet("color: #6C757D; font-style: italic; padding: 10px; background: #F8F9FA; border-radius: 6px;")
        self.marking_example.setMinimumHeight(40)
        self.marking_example.setAlignment(Qt.AlignmentFlag.AlignCenter)
        marking_layout.addWidget(self.marking_example)
        self._update_marking_example()

        # Connect signals to update example
        self.marks_correct_spin.valueChanged.connect(self._update_marking_example)
        self.marks_wrong_spin.valueChanged.connect(self._update_marking_example)
        self.marks_skipped_spin.valueChanged.connect(self._update_marking_example)

        marking_group.setLayout(marking_layout)
        layout.addWidget(marking_group)

        # Sections Group
        sections_group = QGroupBox("Sections Configuration")
        sections_layout = QVBoxLayout()
        sections_layout.setSpacing(15)

        # Info label
        info_label = QLabel("Define sections to categorize questions (e.g., Physics, Chemistry, Maths)")
        info_label.setStyleSheet("color: #6C757D; font-size: 9pt;")
        sections_layout.addWidget(info_label)

        # Buttons for section management
        section_buttons = QHBoxLayout()
        section_buttons.setSpacing(10)

        self.btn_add_section = QPushButton("Add Section")
        self.btn_add_section.clicked.connect(self._add_section)
        self.btn_add_section.setMinimumHeight(28)

        self.btn_edit_section = QPushButton("Edit Section")
        self.btn_edit_section.clicked.connect(self._edit_section)
        self.btn_edit_section.setMinimumHeight(28)

        self.btn_remove_section = QPushButton("Remove")
        self.btn_remove_section.clicked.connect(self._remove_section)
        self.btn_remove_section.setMinimumHeight(28)

        self.btn_auto_sections = QPushButton("Auto: PCM Sections")
        self.btn_auto_sections.clicked.connect(self._auto_create_pcm_sections)
        self.btn_auto_sections.setMinimumHeight(28)
        self.btn_auto_sections.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #77DD77, stop:1 #5FCC5F);
            color: white;
            font-weight: 600;
            border-radius: 10px;
        """)

        section_buttons.addWidget(self.btn_add_section)
        section_buttons.addWidget(self.btn_edit_section)
        section_buttons.addWidget(self.btn_remove_section)
        section_buttons.addStretch()
        section_buttons.addWidget(self.btn_auto_sections)

        sections_layout.addLayout(section_buttons)

        # Sections table - Add # column for row numbers
        self.sections_table = QTableWidget(0, 5)  # Added one column for row numbers
        self.sections_table.setHorizontalHeaderLabels(["#", "Section Name", "Start Q", "End Q", "Questions"])
        header = self.sections_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # Fixed width for # column
        header.setDefaultSectionSize(40)  # Width for # column
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Section name stretches
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.sections_table.setColumnWidth(0, 40)  # Set # column width
        self.sections_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.sections_table.setMinimumHeight(250)
        self.sections_table.setAlternatingRowColors(False)
        # Force table to respect cell background colors
        self.sections_table.setStyleSheet("""
            QTableWidget {
                alternate-background-color: transparent;
            }
        """)
        # Hide the vertical header completely to avoid locale numeral issues
        self.sections_table.verticalHeader().setVisible(False)
        sections_layout.addWidget(self.sections_table)

        sections_group.setLayout(sections_layout)
        layout.addWidget(sections_group)

        # Set content widget to scroll area
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll, stretch=1)

        # Bottom section - Template Management and Buttons
        bottom_layout = QVBoxLayout()
        bottom_layout.setSpacing(15)

        # Template Management
        template_layout = QHBoxLayout()
        template_label = QLabel("Templates:")
        template_label.setStyleSheet("font-weight: 600; color: #212529;")

        self.btn_save_template = QPushButton("Save as Template")
        self.btn_save_template.clicked.connect(self._save_template)
        self.btn_save_template.setMinimumHeight(28)

        self.btn_load_template = QPushButton("Load Exam Template")
        self.btn_load_template.clicked.connect(self._load_template)
        self.btn_load_template.setMinimumHeight(28)

        self.btn_load_omr_design = QPushButton("Load OMR Design")
        self.btn_load_omr_design.clicked.connect(self._load_omr_design)
        self.btn_load_omr_design.setMinimumHeight(28)
        self.btn_load_omr_design.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #FF8C00, stop:1 #E67E00);
            color: white;
            font-weight: 600;
            border-radius: 10px;
        """)
        self.btn_load_omr_design.setToolTip("Load OMR design from Ultra OMR Designer (includes roll number config)")

        template_layout.addWidget(template_label)
        template_layout.addWidget(self.btn_save_template)
        template_layout.addWidget(self.btn_load_template)
        template_layout.addWidget(self.btn_load_omr_design)
        template_layout.addStretch()
        bottom_layout.addLayout(template_layout)

        # Dialog buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.button(QDialogButtonBox.StandardButton.Ok).setText("Apply Settings")
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancel")
        button_box.button(QDialogButtonBox.StandardButton.Ok).setMinimumHeight(32)
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setMinimumHeight(32)
        button_box.accepted.connect(self._accept)
        button_box.rejected.connect(self.reject)
        bottom_layout.addWidget(button_box)

        main_layout.addLayout(bottom_layout)

    def _apply_theme(self):
        """Apply modern clean white theme"""
        stylesheet = """
            QDialog {
                background: #FFFFFF;
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
            }

            QGroupBox {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 10px;
                margin-top: 20px;
                padding: 20px 15px 15px 15px;
                font-weight: 700;
                font-size: 11pt;
                color: #0D6EFD;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 15px;
                top: 10px;
                padding: 0 10px;
                background: #FFFFFF;
            }

            QLineEdit, QSpinBox, QDoubleSpinBox {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 6px;
                padding: 8px 12px;
                color: #212529;
                font-size: 10pt;
            }

            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #0D6EFD;
            }

            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-size: 10pt;
                font-weight: 600;
            }

            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8FC9F0, stop:1 #7CB9E8);
            }

            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6BA3D0, stop:1 #5A92BF);
            }

            QTableWidget {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                gridline-color: #E9ECEF;
            }

            QTableWidget::item {
                padding: 10px;
                border: none;
                color: #212529;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }

            QTableWidget::item:selected {
                border: 2px solid #0D6EFD;
                background: #E7F3FF;
            }

            QHeaderView::section {
                background: #F8F9FA;
                color: #0D6EFD;
                padding: 12px 8px;
                border: none;
                border-bottom: 2px solid #0D6EFD;
                border-right: 1px solid #DEE2E6;
                font-weight: 700;
                font-size: 10pt;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }

            QHeaderView::section:last {
                border-right: none;
            }

            QHeaderView {
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }

            QScrollArea {
                border: none;
                background: #FFFFFF;
            }

            QScrollBar:vertical {
                background: #F8F9FA;
                width: 12px;
                border-radius: 6px;
            }

            QScrollBar::handle:vertical {
                background: #DEE2E6;
                border-radius: 6px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background: #ADB5BD;
            }

            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """
        self.setStyleSheet(stylesheet)

    def _update_marking_example(self):
        correct = self.marks_correct_spin.value()
        wrong = self.marks_wrong_spin.value()
        skipped = self.marks_skipped_spin.value()
        example = f"<b>Example:</b> 40 correct, 10 wrong, 10 skipped = <b style='color: #0D6EFD;'>"
        example += f"{40 * correct + 10 * (-abs(wrong)) + 10 * skipped:.2f} marks</b>"
        self.marking_example.setText(example)

    def _load_current_settings(self):
        """Load current settings into UI"""
        self.exam_name_input.setText(self.settings.name)
        self.total_questions_spin.setValue(self.settings.total_questions)
        self.marks_correct_spin.setValue(self.settings.marks_correct)
        self.marks_wrong_spin.setValue(abs(self.settings.marks_wrong))  # Display as positive
        self.marks_skipped_spin.setValue(self.settings.marks_skipped)
        self._refresh_sections_table()

    def _refresh_sections_table(self):
        """Refresh sections table from settings"""
        self.sections_table.setRowCount(0)
        for idx, section in enumerate(self.settings.sections):
            self._add_section_to_table(section, idx + 1)

    def _add_section_to_table(self, section: Section, row_number: int = None):
        """Add a section to the table"""
        row = self.sections_table.rowCount()
        self.sections_table.insertRow(row)

        # Column 0: Row number (#)
        if row_number is None:
            row_number = row + 1
        num_item = QTableWidgetItem(str(row_number))
        num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        num_item.setForeground(QBrush(QColor("#6C757D")))
        num_font = QFont("Arial", 10)
        num_font.setBold(True)
        num_item.setFont(num_font)
        self.sections_table.setItem(row, 0, num_item)

        # Column 1: Section name
        name_item = QTableWidgetItem(section.name)
        name_item.setBackground(QBrush(QColor(section.color)))
        # Make text color white if background is dark
        color = QColor(section.color)
        if color.lightness() < 128:
            name_item.setForeground(QBrush(QColor("#FFFFFF")))
        else:
            name_item.setForeground(QBrush(QColor("#212529")))
        font = name_item.font()
        font.setBold(True)
        name_item.setFont(font)
        self.sections_table.setItem(row, 1, name_item)

        # Column 2: Start question
        start_item = QTableWidgetItem(str(section.start_question))
        start_item.setForeground(QBrush(QColor("#212529")))
        start_item.setBackground(QBrush(QColor("#FFFFFF")))
        start_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        start_font = QFont("Arial", 10)
        start_item.setFont(start_font)
        self.sections_table.setItem(row, 2, start_item)

        # Column 3: End question
        end_item = QTableWidgetItem(str(section.end_question))
        end_item.setForeground(QBrush(QColor("#212529")))
        end_item.setBackground(QBrush(QColor("#FFFFFF")))
        end_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        end_font = QFont("Arial", 10)
        end_item.setFont(end_font)
        self.sections_table.setItem(row, 3, end_item)

        # Column 4: Question count
        count_item = QTableWidgetItem(str(section.question_count()))
        count_item.setForeground(QBrush(QColor(section.color)))
        count_item.setBackground(QBrush(QColor("#FFFFFF")))
        count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        count_font = QFont("Arial", 10)
        count_font.setBold(True)
        count_item.setFont(count_font)
        self.sections_table.setItem(row, 4, count_item)

    def _add_section(self):
        """Add new section"""
        dialog = SectionEditDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            section = dialog.get_section()
            if self._validate_section(section):
                self.settings.sections.append(section)
                self._refresh_sections_table()

    def _edit_section(self):
        """Edit selected section"""
        row = self.sections_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select a section to edit.")
            return

        section = self.settings.sections[row]
        dialog = SectionEditDialog(section, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_section = dialog.get_section()
            if self._validate_section(updated_section, exclude_index=row):
                self.settings.sections[row] = updated_section
                self._refresh_sections_table()

    def _remove_section(self):
        """Remove selected section"""
        row = self.sections_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select a section to remove.")
            return

        reply = QMessageBox.question(
            self, "Confirm Removal",
            f"Remove section '{self.settings.sections[row].name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            del self.settings.sections[row]
            self._refresh_sections_table()

    def _validate_section(self, section: Section, exclude_index: int = -1) -> bool:
        """Validate section ranges don't overlap"""
        total_q = self.total_questions_spin.value()

        if section.start_question < 1 or section.end_question > total_q:
            QMessageBox.warning(
                self, "Invalid Range",
                f"Section range must be between 1 and {total_q}."
            )
            return False

        if section.start_question > section.end_question:
            QMessageBox.warning(
                self, "Invalid Range",
                "Start question must be less than or equal to end question."
            )
            return False

        # Check for overlaps
        for i, existing in enumerate(self.settings.sections):
            if i == exclude_index:
                continue

            if (section.start_question <= existing.end_question and
                section.end_question >= existing.start_question):
                QMessageBox.warning(
                    self, "Overlapping Sections",
                    f"This section overlaps with '{existing.name}'."
                )
                return False

        return True

    def _auto_create_pcm_sections(self):
        """Auto-create Physics, Chemistry, Maths sections"""
        total_q = self.total_questions_spin.value()

        if total_q == 160:
            # Long-term pattern: 40 each for P, C; 80 for M
            sections = [
                Section("Physics", 1, 40, "#FF8C00"),      # Orange
                Section("Chemistry", 41, 80, "#00C853"),   # Green
                Section("Maths", 81, 160, "#0096FF"),      # Blue
            ]
        elif total_q == 80:
            # Short-term pattern: 20 each for P, C; 40 for M
            sections = [
                Section("Physics", 1, 20, "#FF8C00"),
                Section("Chemistry", 21, 40, "#00C853"),
                Section("Maths", 41, 80, "#0096FF"),
            ]
        else:
            # Equal distribution
            q_per_section = total_q // 3
            sections = [
                Section("Physics", 1, q_per_section, "#FF8C00"),
                Section("Chemistry", q_per_section + 1, 2 * q_per_section, "#00C853"),
                Section("Maths", 2 * q_per_section + 1, total_q, "#0096FF"),
            ]

        reply = QMessageBox.question(
            self, "Auto-Create Sections",
            "This will replace existing sections. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.settings.sections = sections
            self._refresh_sections_table()

    def _save_template(self):
        """Save current settings as template"""
        fname, _ = QFileDialog.getSaveFileName(
            self, "Save Exam Template",
            str(Config.TEMPLATES_DIR),
            "JSON Files (*.json)"
        )
        if fname:
            try:
                self._apply_settings_from_ui()
                self.settings.save_template(fname)
                QMessageBox.information(self, "Success", f"Template saved to:\n{fname}")
            except Exception as e:
                QMessageBox.warning(self, "Save Error", str(e))

    def _load_template(self):
        """Load settings from template"""
        fname, _ = QFileDialog.getOpenFileName(
            self, "Load Exam Template",
            str(Config.TEMPLATES_DIR),
            "JSON Files (*.json)"
        )
        if fname:
            try:
                self.settings = ExamSettings.load_template(fname)

                # CRITICAL DEBUG: Verify custom roll grid loaded
                print(f"[DIALOG LOAD] enable_custom_roll_grid = {self.settings.enable_custom_roll_grid}")
                print(f"[DIALOG LOAD] roll_row_configs count = {len(self.settings.roll_row_configs)}")
                if self.settings.roll_row_configs:
                    for i, cfg in enumerate(self.settings.roll_row_configs):
                        print(f"[DIALOG LOAD] Row {i}: character_set='{cfg.character_set}'")
                self._load_current_settings()
                QMessageBox.information(self, "Success", "Template loaded successfully!")
            except Exception as e:
                QMessageBox.warning(self, "Load Error", str(e))

    def _load_omr_design(self):
        """Load OMR design from Ultra OMR Designer"""
        fname, _ = QFileDialog.getOpenFileName(
            self, "Load OMR Design",
            "",
            "JSON Files (*.json)"
        )
        if not fname:
            return

        try:
            import json
            with open(fname, 'r', encoding='utf-8') as f:
                design = json.load(f)

            # Extract roll number configuration
            roll_rows = design.get('roll_grid_rows', 6)
            roll_cols = design.get('roll_grid_cols', 10)
            total_questions = design.get('total_questions', 160)

            # Update Config dynamically
            Config.ROLLNO_ROWS = roll_rows
            Config.ROLLNO_COLS = roll_cols
            Config.ROLLNO_DIGITS = roll_rows  # Number of digits = number of rows
            Config.ROLLNO_MIN_BUBBLES = max(10, roll_rows * 3)  # Minimum 3 bubbles per row

            # Update exam settings
            self.total_questions_spin.setValue(total_questions)

            # Show confirmation
            QMessageBox.information(
                self, "OMR Design Loaded",
                f"OMR Design Loaded Successfully!\n\n"
                f"Roll Number Configuration:\n"
                f"  • Rows (Digits): {roll_rows}\n"
                f"  • Columns: {roll_cols}\n"
                f"  • Total Questions: {total_questions}\n\n"
                f"Scanner is now configured to match your OMR design!"
            )

        except Exception as e:
            QMessageBox.warning(self, "Load Error", f"Failed to load OMR design:\n{str(e)}")

    def _apply_settings_from_ui(self):
        """Apply UI values to settings object"""
        self.settings.name = self.exam_name_input.text().strip() or "Untitled Exam"
        self.settings.total_questions = self.total_questions_spin.value()
        self.settings.marks_correct = self.marks_correct_spin.value()
        self.settings.marks_wrong = -abs(self.marks_wrong_spin.value())  # Store as negative
        self.settings.marks_skipped = self.marks_skipped_spin.value()

    def _accept(self):
        """Validate and accept dialog"""
        if not self.exam_name_input.text().strip():
            QMessageBox.warning(self, "Missing Name", "Please enter an exam name.")
            return

        if not self.settings.sections:
            reply = QMessageBox.question(
                self, "No Sections",
                "No sections defined. Results will not be categorized by section. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

        self._apply_settings_from_ui()
        self.accept()

    def get_settings(self) -> ExamSettings:
        """Return configured settings"""
        return self.settings


class SectionEditDialog(QDialog):
    """Dialog for editing a single section"""

    def __init__(self, section: Section = None, parent=None):
        super().__init__(parent)
        self.section = section or Section()
        self.setWindowTitle("Edit Section" if section else "Add Section")
        self.setMinimumWidth(500)
        self.setMinimumHeight(350)
        self._init_ui()
        self._apply_theme()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Header
        header = QLabel("<b style='font-size: 14pt; color: #0D6EFD;'>Section Details</b>")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Form layout
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(15)

        # Section Name
        name_layout = QHBoxLayout()
        name_label = QLabel("Section Name:")
        name_label.setMinimumWidth(120)
        name_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.name_input = QLineEdit(self.section.name)
        self.name_input.setPlaceholderText("e.g., Physics")
        self.name_input.setMinimumHeight(35)
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_input, stretch=1)
        form_layout.addLayout(name_layout)

        # Start Question
        start_layout = QHBoxLayout()
        start_label = QLabel("Start Question:")
        start_label.setMinimumWidth(120)
        start_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.start_spin = QSpinBox()
        self.start_spin.setRange(1, 500)
        self.start_spin.setValue(self.section.start_question)
        self.start_spin.setMinimumHeight(35)
        self.start_spin.setMinimumWidth(150)
        start_layout.addWidget(start_label)
        start_layout.addWidget(self.start_spin)
        start_layout.addStretch()
        form_layout.addLayout(start_layout)

        # End Question
        end_layout = QHBoxLayout()
        end_label = QLabel("End Question:")
        end_label.setMinimumWidth(120)
        end_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.end_spin = QSpinBox()
        self.end_spin.setRange(1, 500)
        self.end_spin.setValue(self.section.end_question)
        self.end_spin.setMinimumHeight(35)
        self.end_spin.setMinimumWidth(150)
        end_layout.addWidget(end_label)
        end_layout.addWidget(self.end_spin)
        end_layout.addStretch()
        form_layout.addLayout(end_layout)

        # Color picker
        color_layout = QHBoxLayout()
        color_label = QLabel("Section Color:")
        color_label.setMinimumWidth(120)
        color_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.color_display = QLabel("  ")
        self.color_display.setStyleSheet(f"background-color: {self.section.color}; border: 2px solid #DEE2E6; border-radius: 6px;")
        self.color_display.setFixedSize(60, 35)
        self.btn_pick_color = QPushButton("Choose Color")
        self.btn_pick_color.clicked.connect(self._pick_color)
        self.btn_pick_color.setMinimumHeight(28)
        color_layout.addWidget(color_label)
        color_layout.addWidget(self.color_display)
        color_layout.addWidget(self.btn_pick_color)
        color_layout.addStretch()
        form_layout.addLayout(color_layout)

        layout.addWidget(form_widget)
        layout.addStretch()

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Save")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancel")
        buttons.button(QDialogButtonBox.StandardButton.Ok).setMinimumHeight(32)
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setMinimumHeight(32)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _apply_theme(self):
        """Apply modern clean white theme"""
        stylesheet = """
            QDialog {
                background: #FFFFFF;
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
            }

            QLineEdit, QSpinBox {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 6px;
                padding: 8px 12px;
                color: #212529;
                font-size: 10pt;
            }

            QLineEdit:focus, QSpinBox:focus {
                border: 2px solid #0D6EFD;
            }

            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-size: 10pt;
                font-weight: 600;
            }

            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8FC9F0, stop:1 #7CB9E8);
            }

            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6BA3D0, stop:1 #5A92BF);
            }
        """
        self.setStyleSheet(stylesheet)

    def _pick_color(self):
        """Open color picker dialog"""
        color = QColorDialog.getColor(QColor(self.section.color), self, "Choose Section Color")
        if color.isValid():
            self.section.color = color.name()
            self.color_display.setStyleSheet(f"background-color: {self.section.color}; border: 2px solid #DEE2E6; border-radius: 6px;")

    def get_section(self) -> Section:
        """Return configured section"""
        self.section.name = self.name_input.text().strip() or "Section"
        self.section.start_question = self.start_spin.value()
        self.section.end_question = self.end_spin.value()
        return self.section


class SubjectMasterDialog(QDialog):
    """
    Advanced Subject Master Dialog (Addmen-style)
    Allows definition of subjects with topics and question allocation
    """

    def __init__(self, settings: ExamSettings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.current_subject_index = -1
        self.setWindowTitle("Subject Master - Configure Subjects & Topics")
        self.setMinimumSize(1300, 800)
        self.resize(1400, 850)
        self._init_ui()
        self._apply_theme()
        self._load_subjects()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Header
        header_layout = QHBoxLayout()
        header = QLabel("<b style='font-size: 16pt; color: #0D6EFD;'>Subject Master System</b>")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(header)

        # Enable/Disable Toggle
        self.enable_checkbox = QPushButton("Enable Subject Master")
        self.enable_checkbox.setCheckable(True)
        self.enable_checkbox.setChecked(self.settings.enable_subject_master)
        self.enable_checkbox.clicked.connect(self._toggle_subject_master)
        self.enable_checkbox.setMinimumHeight(35)
        self.enable_checkbox.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #28A745, stop:1 #218838);
            }
            QPushButton:checked {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FF6B6B, stop:1 #DC3545);
            }
        """)
        header_layout.addWidget(self.enable_checkbox)
        main_layout.addLayout(header_layout)

        # Info label
        info_label = QLabel("Define subjects with topics and allocate questions to each subject (like Addmen OMR Software)")
        info_label.setStyleSheet("color: #6C757D; font-size: 9pt; font-style: italic;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(info_label)

        # Main splitter: Left (Subjects) | Center (Topics) | Right (Allocations)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # === LEFT PANEL: Subject List ===
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        subjects_label = QLabel("<b>Subjects</b>")
        subjects_label.setStyleSheet("color: #0D6EFD; font-size: 11pt;")
        left_layout.addWidget(subjects_label)

        # Subject List
        self.subject_list = QListWidget()
        self.subject_list.setMinimumWidth(250)
        self.subject_list.setAlternatingRowColors(True)
        self.subject_list.currentRowChanged.connect(self._on_subject_selected)
        left_layout.addWidget(self.subject_list)

        # Subject buttons
        subject_buttons = QHBoxLayout()
        self.btn_add_subject = QPushButton("Add")
        self.btn_add_subject.clicked.connect(self._add_subject)
        self.btn_add_subject.setMinimumHeight(28)

        self.btn_edit_subject = QPushButton("Edit")
        self.btn_edit_subject.clicked.connect(self._edit_subject)
        self.btn_edit_subject.setMinimumHeight(28)

        self.btn_remove_subject = QPushButton("Remove")
        self.btn_remove_subject.clicked.connect(self._remove_subject)
        self.btn_remove_subject.setMinimumHeight(28)

        subject_buttons.addWidget(self.btn_add_subject)
        subject_buttons.addWidget(self.btn_edit_subject)
        subject_buttons.addWidget(self.btn_remove_subject)
        left_layout.addLayout(subject_buttons)

        # Quick presets
        presets_layout = QVBoxLayout()
        presets_label = QLabel("<b>Quick Presets:</b>")
        presets_label.setStyleSheet("color: #6C757D; font-size: 9pt;")
        presets_layout.addWidget(presets_label)

        self.btn_preset_pcm = QPushButton("Load PCM (Physics/Chemistry/Maths)")
        self.btn_preset_pcm.clicked.connect(self._load_pcm_preset)
        self.btn_preset_pcm.setMinimumHeight(28)
        self.btn_preset_pcm.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #77DD77, stop:1 #5FCC5F);
        """)
        presets_layout.addWidget(self.btn_preset_pcm)

        left_layout.addLayout(presets_layout)

        splitter.addWidget(left_widget)

        # === CENTER PANEL: Topics Editor ===
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)

        topics_label = QLabel("<b>Topics</b>")
        topics_label.setStyleSheet("color: #0D6EFD; font-size: 11pt;")
        center_layout.addWidget(topics_label)

        self.topics_info = QLabel("Select a subject to manage topics")
        self.topics_info.setStyleSheet("color: #6C757D; font-style: italic;")
        center_layout.addWidget(self.topics_info)

        # Topics Table
        self.topics_table = QTableWidget(0, 2)
        self.topics_table.setHorizontalHeaderLabels(["Topic Name", "Tag"])
        self.topics_table.setMinimumWidth(350)
        header = self.topics_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.topics_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        center_layout.addWidget(self.topics_table)

        # Topics buttons
        topics_buttons = QHBoxLayout()
        self.btn_add_topic = QPushButton("Add Topic")
        self.btn_add_topic.clicked.connect(self._add_topic)
        self.btn_add_topic.setMinimumHeight(28)

        self.btn_remove_topic = QPushButton("Remove")
        self.btn_remove_topic.clicked.connect(self._remove_topic)
        self.btn_remove_topic.setMinimumHeight(28)

        topics_buttons.addWidget(self.btn_add_topic)
        topics_buttons.addWidget(self.btn_remove_topic)
        center_layout.addLayout(topics_buttons)

        splitter.addWidget(center_widget)

        # === RIGHT PANEL: Question Allocation ===
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        allocation_label = QLabel("<b>Question Allocation</b>")
        allocation_label.setStyleSheet("color: #0D6EFD; font-size: 11pt;")
        right_layout.addWidget(allocation_label)

        alloc_info = QLabel("Assign question ranges to subjects")
        alloc_info.setStyleSheet("color: #6C757D; font-style: italic;")
        right_layout.addWidget(alloc_info)

        # Allocation Table
        self.allocation_table = QTableWidget(0, 5)
        self.allocation_table.setHorizontalHeaderLabels(["#", "Subject", "Start Q", "End Q", "Cutoff"])
        self.allocation_table.setMinimumWidth(450)
        header_alloc = self.allocation_table.horizontalHeader()
        header_alloc.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header_alloc.setDefaultSectionSize(40)
        header_alloc.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header_alloc.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header_alloc.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header_alloc.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.allocation_table.setColumnWidth(0, 40)
        self.allocation_table.verticalHeader().setVisible(False)
        right_layout.addWidget(self.allocation_table)

        # Allocation buttons
        alloc_buttons = QHBoxLayout()
        self.btn_add_allocation = QPushButton("Add Allocation")
        self.btn_add_allocation.clicked.connect(self._add_allocation)
        self.btn_add_allocation.setMinimumHeight(28)

        self.btn_edit_allocation = QPushButton("Edit")
        self.btn_edit_allocation.clicked.connect(self._edit_allocation)
        self.btn_edit_allocation.setMinimumHeight(28)

        self.btn_remove_allocation = QPushButton("Remove")
        self.btn_remove_allocation.clicked.connect(self._remove_allocation)
        self.btn_remove_allocation.setMinimumHeight(28)

        self.btn_auto_allocate = QPushButton("Auto-Allocate")
        self.btn_auto_allocate.clicked.connect(self._auto_allocate)
        self.btn_auto_allocate.setMinimumHeight(28)
        self.btn_auto_allocate.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #FF8C00, stop:1 #E67E00);
        """)

        alloc_buttons.addWidget(self.btn_add_allocation)
        alloc_buttons.addWidget(self.btn_edit_allocation)
        alloc_buttons.addWidget(self.btn_remove_allocation)
        alloc_buttons.addStretch()
        alloc_buttons.addWidget(self.btn_auto_allocate)
        right_layout.addLayout(alloc_buttons)

        # Visual preview
        preview_group = QGroupBox("Distribution Preview")
        preview_layout = QVBoxLayout()
        self.preview_label = QLabel("Question distribution will appear here")
        self.preview_label.setStyleSheet("color: #6C757D; padding: 10px;")
        self.preview_label.setWordWrap(True)
        self.preview_label.setMinimumHeight(100)
        preview_layout.addWidget(self.preview_label)
        preview_group.setLayout(preview_layout)
        right_layout.addWidget(preview_group)

        splitter.addWidget(right_widget)

        # Set splitter proportions
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 2)
        splitter.setStretchFactor(2, 3)
        main_layout.addWidget(splitter, stretch=1)

        # Bottom buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.button(QDialogButtonBox.StandardButton.Ok).setText("Save & Apply")
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancel")
        button_box.button(QDialogButtonBox.StandardButton.Ok).setMinimumHeight(35)
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setMinimumHeight(35)
        button_box.accepted.connect(self._accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)

    def _apply_theme(self):
        """Apply modern theme"""
        stylesheet = """
            QDialog {
                background: #FFFFFF;
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
            }

            QListWidget, QTableWidget {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                padding: 5px;
            }

            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
            }

            QListWidget::item:selected {
                background: #E7F3FF;
                color: #0D6EFD;
                font-weight: 600;
            }

            QTableWidget::item {
                padding: 8px;
            }

            QTableWidget::item:selected {
                background: #E7F3FF;
            }

            QHeaderView::section {
                background: #F8F9FA;
                color: #0D6EFD;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #0D6EFD;
                font-weight: 700;
            }

            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-weight: 600;
            }

            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8FC9F0, stop:1 #7CB9E8);
            }

            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6BA3D0, stop:1 #5A92BF);
            }

            QGroupBox {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                margin-top: 15px;
                padding: 15px 10px 10px 10px;
                font-weight: 700;
                color: #0D6EFD;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                top: 8px;
                padding: 0 5px;
                background: #FFFFFF;
            }
        """
        self.setStyleSheet(stylesheet)

    def _toggle_subject_master(self):
        """Toggle Subject Master system on/off"""
        enabled = self.enable_checkbox.isChecked()
        self.enable_checkbox.setText("Disable Subject Master" if enabled else "Enable Subject Master")
        self.settings.enable_subject_master = enabled

    def _load_subjects(self):
        """Load subjects from settings"""
        self.subject_list.clear()
        for subject in self.settings.subjects:
            item = QListWidgetItem(subject.name)
            item.setBackground(QBrush(QColor(subject.color)))
            color = QColor(subject.color)
            if color.lightness() < 128:
                item.setForeground(QBrush(QColor("#FFFFFF")))
            font = item.font()
            font.setBold(True)
            item.setFont(font)
            self.subject_list.addItem(item)

        self._refresh_allocation_table()
        self._update_preview()

    def _on_subject_selected(self, index):
        """Handle subject selection"""
        self.current_subject_index = index
        if index < 0 or index >= len(self.settings.subjects):
            self.topics_info.setText("Select a subject to manage topics")
            self.topics_table.setRowCount(0)
            return

        subject = self.settings.subjects[index]
        self.topics_info.setText(f"<b>Topics for {subject.name}</b>")

        # Load topics
        self.topics_table.setRowCount(0)
        for topic in subject.topics:
            row = self.topics_table.rowCount()
            self.topics_table.insertRow(row)
            self.topics_table.setItem(row, 0, QTableWidgetItem(topic.name))
            self.topics_table.setItem(row, 1, QTableWidgetItem(topic.tag))

    def _add_subject(self):
        """Add new subject"""
        dialog = SubjectEditDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            subject = dialog.get_subject()
            self.settings.subjects.append(subject)
            self._load_subjects()

    def _edit_subject(self):
        """Edit selected subject"""
        if self.current_subject_index < 0:
            QMessageBox.information(self, "No Selection", "Please select a subject to edit.")
            return

        subject = self.settings.subjects[self.current_subject_index]
        dialog = SubjectEditDialog(subject, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_subject = dialog.get_subject()
            self.settings.subjects[self.current_subject_index] = updated_subject
            self._load_subjects()

    def _remove_subject(self):
        """Remove selected subject"""
        if self.current_subject_index < 0:
            QMessageBox.information(self, "No Selection", "Please select a subject to remove.")
            return

        subject = self.settings.subjects[self.current_subject_index]
        reply = QMessageBox.question(
            self, "Confirm Removal",
            f"Remove subject '{subject.name}'? This will also remove associated allocations.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Remove subject
            del self.settings.subjects[self.current_subject_index]

            # Remove associated allocations
            self.settings.subject_allocations = [
                alloc for alloc in self.settings.subject_allocations
                if alloc.subject_name != subject.name
            ]

            self._load_subjects()

    def _load_pcm_preset(self):
        """Load Physics, Chemistry, Maths preset"""
        reply = QMessageBox.question(
            self, "Load PCM Preset",
            "This will replace existing subjects. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.settings.subjects = [
                Subject.create_physics_default(),
                Subject.create_chemistry_default(),
                Subject.create_maths_default()
            ]
            self._load_subjects()

    def _add_topic(self):
        """Add topic to current subject"""
        if self.current_subject_index < 0:
            QMessageBox.information(self, "No Subject", "Please select a subject first.")
            return

        dialog = TopicEditDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            topic = dialog.get_topic()
            self.settings.subjects[self.current_subject_index].topics.append(topic)
            self._on_subject_selected(self.current_subject_index)

    def _remove_topic(self):
        """Remove selected topic"""
        row = self.topics_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select a topic to remove.")
            return

        if self.current_subject_index < 0:
            return

        subject = self.settings.subjects[self.current_subject_index]
        del subject.topics[row]
        self._on_subject_selected(self.current_subject_index)

    def _add_allocation(self):
        """Add question allocation"""
        if not self.settings.subjects:
            QMessageBox.information(self, "No Subjects", "Please add subjects first.")
            return

        dialog = AllocationEditDialog(self.settings, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            allocation = dialog.get_allocation()
            if self._validate_allocation(allocation):
                self.settings.subject_allocations.append(allocation)
                self._refresh_allocation_table()
                self._update_preview()

    def _edit_allocation(self):
        """Edit selected allocation"""
        row = self.allocation_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select an allocation to edit.")
            return

        allocation = self.settings.subject_allocations[row]
        dialog = AllocationEditDialog(self.settings, allocation, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_allocation = dialog.get_allocation()
            if self._validate_allocation(updated_allocation, exclude_index=row):
                self.settings.subject_allocations[row] = updated_allocation
                self._refresh_allocation_table()
                self._update_preview()

    def _remove_allocation(self):
        """Remove selected allocation"""
        row = self.allocation_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select an allocation to remove.")
            return

        reply = QMessageBox.question(
            self, "Confirm Removal",
            "Remove this allocation?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            del self.settings.subject_allocations[row]
            self._refresh_allocation_table()
            self._update_preview()

    def _auto_allocate(self):
        """Auto-allocate questions to subjects"""
        if not self.settings.subjects:
            QMessageBox.information(self, "No Subjects", "Please add subjects first.")
            return

        total_q = self.settings.total_questions
        num_subjects = len(self.settings.subjects)
        q_per_subject = total_q // num_subjects

        allocations = []
        start_q = 1
        for i, subject in enumerate(self.settings.subjects):
            if i == num_subjects - 1:
                # Last subject gets remaining questions
                end_q = total_q
            else:
                end_q = start_q + q_per_subject - 1

            allocations.append(SubjectAllocation(
                subject_name=subject.name,
                start_question=start_q,
                end_question=end_q,
                cutoff=0.0
            ))
            start_q = end_q + 1

        reply = QMessageBox.question(
            self, "Auto-Allocate",
            f"This will create equal allocation for {num_subjects} subjects. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.settings.subject_allocations = allocations
            self._refresh_allocation_table()
            self._update_preview()

    def _validate_allocation(self, allocation: SubjectAllocation, exclude_index: int = -1) -> bool:
        """Validate allocation doesn't overlap"""
        total_q = self.settings.total_questions

        if allocation.start_question < 1 or allocation.end_question > total_q:
            QMessageBox.warning(
                self, "Invalid Range",
                f"Allocation range must be between 1 and {total_q}."
            )
            return False

        if allocation.start_question > allocation.end_question:
            QMessageBox.warning(
                self, "Invalid Range",
                "Start question must be less than or equal to end question."
            )
            return False

        # Check for overlaps
        for i, existing in enumerate(self.settings.subject_allocations):
            if i == exclude_index:
                continue

            if (allocation.start_question <= existing.end_question and
                allocation.end_question >= existing.start_question):
                QMessageBox.warning(
                    self, "Overlapping Allocation",
                    f"This allocation overlaps with '{existing.subject_name}'."
                )
                return False

        return True

    def _refresh_allocation_table(self):
        """Refresh allocation table"""
        self.allocation_table.setRowCount(0)
        for idx, alloc in enumerate(self.settings.subject_allocations):
            row = self.allocation_table.rowCount()
            self.allocation_table.insertRow(row)

            # Row number
            num_item = QTableWidgetItem(str(idx + 1))
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.allocation_table.setItem(row, 0, num_item)

            # Subject name
            subject = self.settings.get_subject_by_name(alloc.subject_name)
            name_item = QTableWidgetItem(alloc.subject_name)
            if subject:
                name_item.setBackground(QBrush(QColor(subject.color)))
                color = QColor(subject.color)
                if color.lightness() < 128:
                    name_item.setForeground(QBrush(QColor("#FFFFFF")))
            self.allocation_table.setItem(row, 1, name_item)

            # Start/End/Cutoff
            self.allocation_table.setItem(row, 2, QTableWidgetItem(str(alloc.start_question)))
            self.allocation_table.setItem(row, 3, QTableWidgetItem(str(alloc.end_question)))
            self.allocation_table.setItem(row, 4, QTableWidgetItem(f"{alloc.cutoff:.1f}"))

    def _update_preview(self):
        """Update distribution preview"""
        if not self.settings.subject_allocations:
            self.preview_label.setText("No allocations defined yet. Use 'Auto-Allocate' for quick setup.")
            return

        preview_text = "<b>Question Distribution:</b><br>"
        total_allocated = 0
        for alloc in self.settings.subject_allocations:
            count = alloc.question_count()
            total_allocated += count
            subject = self.settings.get_subject_by_name(alloc.subject_name)
            color = subject.color if subject else "#888888"
            preview_text += f"<span style='color: {color}; font-weight: bold;'>{alloc.subject_name}</span>: "
            preview_text += f"Q{alloc.start_question}-{alloc.end_question} ({count} questions)<br>"

        preview_text += f"<br><b>Total Allocated:</b> {total_allocated}/{self.settings.total_questions}"
        if total_allocated < self.settings.total_questions:
            preview_text += f" <span style='color: #FF6B6B;'>(Missing {self.settings.total_questions - total_allocated})</span>"
        elif total_allocated > self.settings.total_questions:
            preview_text += f" <span style='color: #FF6B6B;'>(Excess {total_allocated - self.settings.total_questions})</span>"
        else:
            preview_text += " <span style='color: #28A745;'>(Complete)</span>"

        self.preview_label.setText(preview_text)

    def _accept(self):
        """Validate and accept"""
        if self.settings.enable_subject_master:
            if not self.settings.subjects:
                QMessageBox.warning(self, "No Subjects", "Please add at least one subject.")
                return

            if not self.settings.subject_allocations:
                reply = QMessageBox.question(
                    self, "No Allocations",
                    "No question allocations defined. Continue without Subject Master?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply == QMessageBox.StandardButton.No:
                    return

        self.accept()


class SubjectEditDialog(QDialog):
    """Dialog for editing a subject"""

    def __init__(self, subject: Subject = None, parent=None):
        super().__init__(parent)
        self.subject = subject or Subject(name="", topics=[], color="#888888")
        self.setWindowTitle("Edit Subject" if subject else "Add Subject")
        self.setMinimumSize(450, 300)
        self._init_ui()
        self._apply_theme()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Subject Name
        name_layout = QHBoxLayout()
        name_label = QLabel("Subject Name:")
        name_label.setMinimumWidth(100)
        name_label.setStyleSheet("font-weight: 600;")
        self.name_input = QLineEdit(self.subject.name)
        self.name_input.setPlaceholderText("e.g., Physics, Chemistry")
        self.name_input.setMinimumHeight(35)
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)

        # Color
        color_layout = QHBoxLayout()
        color_label = QLabel("Color:")
        color_label.setMinimumWidth(100)
        color_label.setStyleSheet("font-weight: 600;")
        self.color_display = QLabel("  ")
        self.color_display.setStyleSheet(f"background-color: {self.subject.color}; border: 2px solid #DEE2E6; border-radius: 6px;")
        self.color_display.setFixedSize(60, 35)
        self.btn_pick_color = QPushButton("Choose Color")
        self.btn_pick_color.clicked.connect(self._pick_color)
        self.btn_pick_color.setMinimumHeight(28)
        color_layout.addWidget(color_label)
        color_layout.addWidget(self.color_display)
        color_layout.addWidget(self.btn_pick_color)
        color_layout.addStretch()
        layout.addLayout(color_layout)

        layout.addStretch()

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _apply_theme(self):
        self.setStyleSheet("""
            QDialog { background: #FFFFFF; }
            QLineEdit { border: 2px solid #DEE2E6; border-radius: 6px; padding: 8px; }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-weight: 600;
            }
        """)

    def _pick_color(self):
        color = QColorDialog.getColor(QColor(self.subject.color), self, "Choose Subject Color")
        if color.isValid():
            self.subject.color = color.name()
            self.color_display.setStyleSheet(f"background-color: {self.subject.color}; border: 2px solid #DEE2E6; border-radius: 6px;")

    def get_subject(self) -> Subject:
        self.subject.name = self.name_input.text().strip() or "Subject"
        return self.subject


class TopicEditDialog(QDialog):
    """Dialog for editing a topic"""

    def __init__(self, topic: Topic = None, parent=None):
        super().__init__(parent)
        self.topic = topic or Topic(name="", tag="")
        self.setWindowTitle("Edit Topic" if topic else "Add Topic")
        self.setMinimumSize(400, 200)
        self._init_ui()
        self._apply_theme()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Topic Name
        name_layout = QHBoxLayout()
        name_label = QLabel("Topic Name:")
        name_label.setMinimumWidth(80)
        self.name_input = QLineEdit(self.topic.name)
        self.name_input.setPlaceholderText("e.g., Light, Sound")
        self.name_input.setMinimumHeight(35)
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)

        # Tag
        tag_layout = QHBoxLayout()
        tag_label = QLabel("Tag:")
        tag_label.setMinimumWidth(80)
        self.tag_input = QLineEdit(self.topic.tag)
        self.tag_input.setPlaceholderText("e.g., LGT, SND")
        self.tag_input.setMinimumHeight(35)
        tag_layout.addWidget(tag_label)
        tag_layout.addWidget(self.tag_input)
        layout.addLayout(tag_layout)

        layout.addStretch()

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _apply_theme(self):
        self.setStyleSheet("""
            QDialog { background: #FFFFFF; }
            QLineEdit { border: 2px solid #DEE2E6; border-radius: 6px; padding: 8px; }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-weight: 600;
            }
        """)

    def get_topic(self) -> Topic:
        return Topic(
            name=self.name_input.text().strip() or "Topic",
            tag=self.tag_input.text().strip().upper()
        )


class AllocationEditDialog(QDialog):
    """Dialog for editing question allocation"""

    def __init__(self, settings: ExamSettings, allocation: SubjectAllocation = None, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.allocation = allocation or SubjectAllocation(subject_name="", start_question=1, end_question=1)
        self.setWindowTitle("Edit Allocation" if allocation else "Add Allocation")
        self.setMinimumSize(450, 300)
        self._init_ui()
        self._apply_theme()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Subject selector
        subject_layout = QHBoxLayout()
        subject_label = QLabel("Subject:")
        subject_label.setMinimumWidth(120)
        subject_label.setStyleSheet("font-weight: 600;")
        self.subject_combo = QComboBox()
        for subject in self.settings.subjects:
            self.subject_combo.addItem(subject.name)
        if self.allocation.subject_name:
            index = self.subject_combo.findText(self.allocation.subject_name)
            if index >= 0:
                self.subject_combo.setCurrentIndex(index)
        self.subject_combo.setMinimumHeight(35)
        subject_layout.addWidget(subject_label)
        subject_layout.addWidget(self.subject_combo)
        layout.addLayout(subject_layout)

        # Start Question
        start_layout = QHBoxLayout()
        start_label = QLabel("Start Question:")
        start_label.setMinimumWidth(120)
        start_label.setStyleSheet("font-weight: 600;")
        self.start_spin = QSpinBox()
        self.start_spin.setRange(1, self.settings.total_questions)
        self.start_spin.setValue(self.allocation.start_question)
        self.start_spin.setMinimumHeight(35)
        start_layout.addWidget(start_label)
        start_layout.addWidget(self.start_spin)
        start_layout.addStretch()
        layout.addLayout(start_layout)

        # End Question
        end_layout = QHBoxLayout()
        end_label = QLabel("End Question:")
        end_label.setMinimumWidth(120)
        end_label.setStyleSheet("font-weight: 600;")
        self.end_spin = QSpinBox()
        self.end_spin.setRange(1, self.settings.total_questions)
        self.end_spin.setValue(self.allocation.end_question)
        self.end_spin.setMinimumHeight(35)
        end_layout.addWidget(end_label)
        end_layout.addWidget(self.end_spin)
        end_layout.addStretch()
        layout.addLayout(end_layout)

        # Cutoff
        cutoff_layout = QHBoxLayout()
        cutoff_label = QLabel("Cutoff Marks:")
        cutoff_label.setMinimumWidth(120)
        cutoff_label.setStyleSheet("font-weight: 600;")
        self.cutoff_spin = QDoubleSpinBox()
        self.cutoff_spin.setRange(0, 1000)
        self.cutoff_spin.setValue(self.allocation.cutoff)
        self.cutoff_spin.setSingleStep(0.5)
        self.cutoff_spin.setMinimumHeight(35)
        cutoff_layout.addWidget(cutoff_label)
        cutoff_layout.addWidget(self.cutoff_spin)
        cutoff_layout.addStretch()
        layout.addLayout(cutoff_layout)

        layout.addStretch()

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _apply_theme(self):
        self.setStyleSheet("""
            QDialog { background: #FFFFFF; }
            QComboBox, QSpinBox, QDoubleSpinBox {
                border: 2px solid #DEE2E6;
                border-radius: 6px;
                padding: 8px;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-weight: 600;
            }
        """)

    def get_allocation(self) -> SubjectAllocation:
        return SubjectAllocation(
            subject_name=self.subject_combo.currentText(),
            start_question=self.start_spin.value(),
            end_question=self.end_spin.value(),
            cutoff=self.cutoff_spin.value()
        )
"""
Phase 4 Dialog Additions - Candidate Database Management
These classes will be appended to dialogs.py
"""


class CandidateEditorDialog(QDialog):
    """
    Dialog for adding/editing candidate records
    Phase 4: Candidate Database Management
    """

    def __init__(self, candidate: Candidate = None, parent=None):
        super().__init__(parent)
        self.candidate = candidate
        self.setWindowTitle("Edit Candidate" if candidate else "Add Candidate")
        self.setMinimumSize(600, 500)
        self.resize(650, 550)
        self._init_ui()
        self._apply_theme()
        if candidate:
            self._load_candidate()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Header
        header = QLabel("<b style='font-size: 14pt; color: #0D6EFD;'>Candidate Details</b>")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Scrollable form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(15)

        # Required fields group
        required_group = QGroupBox("Required Information")
        required_layout = QVBoxLayout()
        required_layout.setSpacing(12)

        # Roll Number
        roll_layout = QHBoxLayout()
        roll_label = QLabel("Roll Number: *")
        roll_label.setMinimumWidth(130)
        roll_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.roll_input = QLineEdit()
        self.roll_input.setPlaceholderText("e.g., 12345, STU001")
        self.roll_input.setMinimumHeight(35)
        if self.candidate:
            self.roll_input.setReadOnly(True)
            self.roll_input.setStyleSheet("background: #F8F9FA;")
        roll_layout.addWidget(roll_label)
        roll_layout.addWidget(self.roll_input, stretch=1)
        required_layout.addLayout(roll_layout)

        # Name
        name_layout = QHBoxLayout()
        name_label = QLabel("Full Name: *")
        name_label.setMinimumWidth(130)
        name_label.setStyleSheet("font-weight: 600; color: #212529;")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g., John Doe")
        self.name_input.setMinimumHeight(35)
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_input, stretch=1)
        required_layout.addLayout(name_layout)

        required_group.setLayout(required_layout)
        form_layout.addWidget(required_group)

        # Optional fields group
        optional_group = QGroupBox("Additional Information (Optional)")
        optional_layout = QVBoxLayout()
        optional_layout.setSpacing(12)

        # Father's Name
        father_layout = QHBoxLayout()
        father_label = QLabel("Father's Name:")
        father_label.setMinimumWidth(130)
        father_label.setStyleSheet("font-weight: 600; color: #6C757D;")
        self.father_input = QLineEdit()
        self.father_input.setPlaceholderText("e.g., Robert Doe")
        self.father_input.setMinimumHeight(35)
        father_layout.addWidget(father_label)
        father_layout.addWidget(self.father_input, stretch=1)
        optional_layout.addLayout(father_layout)

        # Group
        group_layout = QHBoxLayout()
        group_label = QLabel("Group:")
        group_label.setMinimumWidth(130)
        group_label.setStyleSheet("font-weight: 600; color: #6C757D;")
        self.group_combo = QComboBox()
        self.group_combo.setEditable(True)
        self.group_combo.addItems(["", "Science", "Commerce", "Arts", "Medical", "Engineering"])
        self.group_combo.setMinimumHeight(35)
        group_layout.addWidget(group_label)
        group_layout.addWidget(self.group_combo, stretch=1)
        optional_layout.addLayout(group_layout)

        # Section
        section_layout = QHBoxLayout()
        section_label = QLabel("Section:")
        section_label.setMinimumWidth(130)
        section_label.setStyleSheet("font-weight: 600; color: #6C757D;")
        self.section_combo = QComboBox()
        self.section_combo.setEditable(True)
        self.section_combo.addItems(["", "A", "B", "C", "D", "E"])
        self.section_combo.setMinimumHeight(35)
        section_layout.addWidget(section_label)
        section_layout.addWidget(self.section_combo, stretch=1)
        optional_layout.addLayout(section_layout)

        # Contact
        contact_layout = QHBoxLayout()
        contact_label = QLabel("Contact:")
        contact_label.setMinimumWidth(130)
        contact_label.setStyleSheet("font-weight: 600; color: #6C757D;")
        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText("e.g., +1234567890")
        self.contact_input.setMinimumHeight(35)
        contact_layout.addWidget(contact_label)
        contact_layout.addWidget(self.contact_input, stretch=1)
        optional_layout.addLayout(contact_layout)

        # Email
        email_layout = QHBoxLayout()
        email_label = QLabel("Email:")
        email_label.setMinimumWidth(130)
        email_label.setStyleSheet("font-weight: 600; color: #6C757D;")
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("e.g., student@example.com")
        self.email_input.setMinimumHeight(35)
        email_layout.addWidget(email_label)
        email_layout.addWidget(self.email_input, stretch=1)
        optional_layout.addLayout(email_layout)

        optional_group.setLayout(optional_layout)
        form_layout.addWidget(optional_group)

        form_layout.addStretch()
        scroll.setWidget(form_widget)
        layout.addWidget(scroll, stretch=1)

        # Info label
        info_label = QLabel("* Required fields")
        info_label.setStyleSheet("color: #DC3545; font-size: 9pt; font-style: italic;")
        layout.addWidget(info_label)

        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.button(QDialogButtonBox.StandardButton.Ok).setText("Save Candidate")
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancel")
        button_box.button(QDialogButtonBox.StandardButton.Ok).setMinimumHeight(35)
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setMinimumHeight(35)
        button_box.accepted.connect(self._accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def _apply_theme(self):
        """Apply modern theme"""
        stylesheet = """
            QDialog {
                background: #FFFFFF;
                color: #212529;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
            }

            QGroupBox {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 10px;
                margin-top: 15px;
                padding: 15px 10px 10px 10px;
                font-weight: 700;
                font-size: 11pt;
                color: #0D6EFD;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                top: 8px;
                padding: 0 8px;
                background: #FFFFFF;
            }

            QLineEdit, QComboBox {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 6px;
                padding: 8px 12px;
                color: #212529;
                font-size: 10pt;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #0D6EFD;
            }

            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-size: 10pt;
                font-weight: 600;
            }

            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8FC9F0, stop:1 #7CB9E8);
            }

            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6BA3D0, stop:1 #5A92BF);
            }

            QScrollArea {
                border: none;
                background: #FFFFFF;
            }
        """
        self.setStyleSheet(stylesheet)

    def _load_candidate(self):
        """Load candidate data into form"""
        if not self.candidate:
            return

        self.roll_input.setText(self.candidate.roll_no)
        self.name_input.setText(self.candidate.name)
        self.father_input.setText(self.candidate.father_name)

        # Set group
        if self.candidate.group:
            index = self.group_combo.findText(self.candidate.group)
            if index >= 0:
                self.group_combo.setCurrentIndex(index)
            else:
                self.group_combo.setCurrentText(self.candidate.group)

        # Set section
        if self.candidate.section:
            index = self.section_combo.findText(self.candidate.section)
            if index >= 0:
                self.section_combo.setCurrentIndex(index)
            else:
                self.section_combo.setCurrentText(self.candidate.section)

        self.contact_input.setText(self.candidate.contact)
        self.email_input.setText(self.candidate.email)

    def _accept(self):
        """Validate and accept"""
        # Validate required fields
        roll_no = self.roll_input.text().strip()
        name = self.name_input.text().strip()

        if not roll_no:
            QMessageBox.warning(self, "Missing Information", "Roll number is required.")
            self.roll_input.setFocus()
            return

        if not name:
            QMessageBox.warning(self, "Missing Information", "Name is required.")
            self.name_input.setFocus()
            return

        self.accept()

    def get_candidate(self) -> Candidate:
        """Return candidate from form data"""
        return Candidate(
            roll_no=self.roll_input.text().strip(),
            name=self.name_input.text().strip(),
            father_name=self.father_input.text().strip(),
            group=self.group_combo.currentText().strip(),
            section=self.section_combo.currentText().strip(),
            contact=self.contact_input.text().strip(),
            email=self.email_input.text().strip()
        )


class ExcelImportWizard(QWizard):
    """
    Multi-page wizard for importing candidates from Excel
    Phase 4: Candidate Database Management

    Pages:
        1. File Selection
        2. Field Mapping with Auto-Detection
        3. Validation & Preview
        4. Import Progress & Results
    """

    def __init__(self, candidate_db: CandidateDatabase, parent=None):
        super().__init__(parent)
        self.candidate_db = candidate_db
        self.setWindowTitle("Import Candidates from Excel")
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)
        self.setMinimumSize(900, 700)

        # Shared data
        self.excel_data = None
        self.field_mapping = {}
        self.import_result = None

        # Add pages
        self.page1 = self._create_file_selection_page()
        self.page2 = self._create_field_mapping_page()
        self.page3 = self._create_validation_page()
        self.page4 = self._create_import_page()

        self.addPage(self.page1)
        self.addPage(self.page2)
        self.addPage(self.page3)
        self.addPage(self.page4)

        self._apply_theme()

    def _create_file_selection_page(self):
        """Page 1: Select Excel file"""
        page = QWizardPage()
        page.setTitle("Select Excel File")
        page.setSubTitle("Choose the Excel file containing candidate data (.xlsx or .xls)")

        layout = QVBoxLayout(page)
        layout.setSpacing(20)

        # File selector
        file_group = QGroupBox("Excel File")
        file_layout = QVBoxLayout()

        file_row = QHBoxLayout()
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("Click Browse to select Excel file...")
        self.file_path_edit.setMinimumHeight(40)
        self.file_path_edit.setReadOnly(True)
        file_row.addWidget(self.file_path_edit)

        btn_browse = QPushButton("Browse...")
        btn_browse.setMinimumHeight(40)
        btn_browse.setMinimumWidth(120)
        btn_browse.clicked.connect(self._browse_excel_file)
        file_row.addWidget(btn_browse)

        file_layout.addLayout(file_row)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)

        # Start row configuration
        config_group = QGroupBox("Configuration")
        config_layout = QFormLayout()

        self.spin_start_row = QSpinBox()
        self.spin_start_row.setMinimum(1)
        self.spin_start_row.setMaximum(1000000)
        self.spin_start_row.setValue(2)
        self.spin_start_row.setMinimumHeight(35)
        self.spin_start_row.setToolTip("Row number where data starts (typically row 2 if headers are in row 1)")
        config_layout.addRow("Data starts at row:", self.spin_start_row)

        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # Info
        info_widget = QWidget()
        info_widget.setStyleSheet("background: #E7F3FF; border: 2px solid #0D6EFD; border-radius: 8px; padding: 15px;")
        info_layout = QVBoxLayout(info_widget)

        info_title = QLabel("<b style='color: #0D6EFD;'>Tips:</b>")
        info_layout.addWidget(info_title)

        tips = QLabel(
            "• If your Excel file has column headers in row 1, set 'Data starts at row' to 2<br>"
            "• Supported formats: .xlsx, .xls<br>"
            "• Ensure roll numbers and names are present in your file<br>"
            "• You can map Excel columns to candidate fields in the next step"
        )
        tips.setWordWrap(True)
        tips.setStyleSheet("color: #495057; margin-left: 10px;")
        info_layout.addWidget(tips)

        layout.addWidget(info_widget)
        layout.addStretch()

        # Register field
        page.registerField("file_path*", self.file_path_edit)

        return page

    def _create_field_mapping_page(self):
        """Page 2: Map Excel columns to candidate fields"""
        page = QWizardPage()
        page.setTitle("Map Fields")
        page.setSubTitle("Map Excel columns to candidate fields")

        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        # Preview table
        preview_label = QLabel("<b>Excel Preview (first 5 rows):</b>")
        layout.addWidget(preview_label)

        self.preview_table = QTableWidget()
        self.preview_table.setMaximumHeight(200)
        self.preview_table.setAlternatingRowColors(True)
        layout.addWidget(self.preview_table)

        # Mapping section
        mapping_label = QLabel("<b>Field Mapping:</b>")
        layout.addWidget(mapping_label)

        mapping_widget = QWidget()
        mapping_layout = QFormLayout(mapping_widget)
        mapping_layout.setSpacing(10)

        self.mapping_combos = {}
        fields = [
            ('roll_no', 'Roll Number *', True),
            ('name', 'Full Name *', True),
            ('father_name', "Father's Name", False),
            ('group', 'Group', False),
            ('section', 'Section', False),
            ('contact', 'Contact', False),
            ('email', 'Email', False)
        ]

        for field_key, field_label, required in fields:
            combo = QComboBox()
            combo.setMinimumHeight(35)
            combo.addItem("-- Not Mapped --", None)
            self.mapping_combos[field_key] = combo

            label = QLabel(field_label)
            if required:
                label.setStyleSheet("font-weight: 600; color: #DC3545;")
            else:
                label.setStyleSheet("color: #6C757D;")

            mapping_layout.addRow(label, combo)

        layout.addWidget(mapping_widget)

        # Auto-detect button
        btn_auto_detect = QPushButton("Auto-Detect Field Mappings")
        btn_auto_detect.setMinimumHeight(35)
        btn_auto_detect.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #28A745, stop:1 #218838);
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34CE57, stop:1 #28A745);
            }
        """)
        btn_auto_detect.clicked.connect(self._auto_detect_mappings)
        layout.addWidget(btn_auto_detect)

        layout.addStretch()

        # Initialize when page is shown
        page.initializePage = self._initialize_mapping_page

        return page

    def _create_validation_page(self):
        """Page 3: Validate and preview import"""
        page = QWizardPage()
        page.setTitle("Validate Data")
        page.setSubTitle("Review validation results and preview import")

        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        # Validation results
        results_label = QLabel("<b>Validation Results:</b>")
        layout.addWidget(results_label)

        self.validation_text = QTextEdit()
        self.validation_text.setReadOnly(True)
        self.validation_text.setMaximumHeight(120)
        layout.addWidget(self.validation_text)

        # Options
        self.check_skip_duplicates = QCheckBox("Skip duplicate roll numbers (keep existing records)")
        self.check_skip_duplicates.setChecked(True)
        self.check_skip_duplicates.setMinimumHeight(30)
        layout.addWidget(self.check_skip_duplicates)

        # Preview table
        preview_label = QLabel("<b>Import Preview (first 10 records):</b>")
        layout.addWidget(preview_label)

        self.import_preview_table = QTableWidget()
        self.import_preview_table.setAlternatingRowColors(True)
        layout.addWidget(self.import_preview_table)

        # Initialize when shown
        page.initializePage = self._initialize_validation_page

        return page

    def _create_import_page(self):
        """Page 4: Perform import and show results"""
        page = QWizardPage()
        page.setTitle("Import Complete")
        page.setSubTitle("Candidate data has been imported into the database")

        layout = QVBoxLayout(page)
        layout.setSpacing(20)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(30)
        layout.addWidget(self.progress_bar)

        # Results display
        results_label = QLabel("<b>Import Results:</b>")
        layout.addWidget(results_label)

        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        layout.addWidget(self.results_text)

        # Initialize when shown
        page.initializePage = self._perform_import

        return page

    def _apply_theme(self):
        """Apply modern theme"""
        stylesheet = """
            QWizard {
                background: #FFFFFF;
                font-family: 'Segoe UI', Arial, sans-serif;
            }

            QGroupBox {
                background: #FFFFFF;
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                margin-top: 15px;
                padding: 15px 10px 10px 10px;
                font-weight: 600;
                color: #0D6EFD;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                padding: 0 5px;
                background: #FFFFFF;
            }

            QLineEdit, QSpinBox, QComboBox, QTextEdit {
                border: 2px solid #DEE2E6;
                border-radius: 6px;
                padding: 8px;
                background: #FFFFFF;
            }

            QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
                border: 2px solid #0D6EFD;
            }

            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
                font-weight: 600;
            }

            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8FC9F0, stop:1 #7CB9E8);
            }

            QTableWidget {
                border: 2px solid #DEE2E6;
                border-radius: 6px;
                background: #FFFFFF;
            }

            QTableWidget::item {
                padding: 5px;
            }

            QHeaderView::section {
                background: #F8F9FA;
                color: #0D6EFD;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #DEE2E6;
                font-weight: 600;
            }
        """
        self.setStyleSheet(stylesheet)

    def _browse_excel_file(self):
        """Browse for Excel file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Excel File",
            "",
            "Excel Files (*.xlsx *.xls);;All Files (*)"
        )
        if file_path:
            self.file_path_edit.setText(file_path)

    def _initialize_mapping_page(self):
        """Load Excel preview and populate column combos"""
        file_path = self.file_path_edit.text()
        if not file_path or not os.path.exists(file_path):
            return

        try:
            import openpyxl

            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet = workbook.active

            # Get first 5 rows
            rows_data = []
            for row in sheet.iter_rows(max_row=5, values_only=True):
                rows_data.append(row)

            workbook.close()

            if not rows_data or not rows_data[0]:
                QMessageBox.warning(self, "Empty File", "The Excel file appears to be empty.")
                return

            # Store for later use
            self.excel_data = rows_data

            # Populate preview table
            max_cols = max(len(row) for row in rows_data)
            self.preview_table.setRowCount(len(rows_data))
            self.preview_table.setColumnCount(max_cols)

            # Column headers (A, B, C, ...)
            col_headers = [openpyxl.utils.get_column_letter(i+1) for i in range(max_cols)]
            self.preview_table.setHorizontalHeaderLabels(col_headers)

            for row_idx, row in enumerate(rows_data):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if value is not None else "")
                    self.preview_table.setItem(row_idx, col_idx, item)

            self.preview_table.resizeColumnsToContents()

            # Populate mapping combos with column options
            for combo in self.mapping_combos.values():
                combo.clear()
                combo.addItem("-- Not Mapped --", None)
                for col_letter in col_headers:
                    combo.addItem(f"Column {col_letter}", col_letter)

        except ImportError:
            QMessageBox.critical(
                self,
                "Missing Library",
                "openpyxl library is required for Excel import.\n\n"
                "Install with: pip install openpyxl"
            )
        except Exception as e:
            QMessageBox.warning(self, "Preview Error", f"Failed to preview Excel file:\n{str(e)}")

    def _auto_detect_mappings(self):
        """Auto-detect field mappings based on header row"""
        if not self.excel_data or not self.excel_data[0]:
            return

        header_row = self.excel_data[0]

        # Mapping rules (case-insensitive partial match)
        mapping_rules = {
            'roll_no': ['roll', 'id', 'number', 'regno', 'admission', 'student id'],
            'name': ['name', 'student', 'candidate', 'full name'],
            'father_name': ['father', 'parent', 'guardian', "father's"],
            'group': ['group', 'stream', 'branch', 'course'],
            'section': ['section', 'class', 'division'],
            'contact': ['contact', 'phone', 'mobile', 'telephone', 'cell'],
            'email': ['email', 'mail', 'e-mail']
        }

        detected = {}
        import openpyxl

        for col_idx, header_value in enumerate(header_row):
            if header_value is None:
                continue

            header_lower = str(header_value).lower().strip()
            col_letter = openpyxl.utils.get_column_letter(col_idx + 1)

            # Try to match with rules
            for field, keywords in mapping_rules.items():
                if any(keyword in header_lower for keyword in keywords):
                    if field not in detected:  # First match wins
                        detected[field] = col_letter
                        break

        # Apply detected mappings
        for field, col_letter in detected.items():
            combo = self.mapping_combos[field]
            index = combo.findData(col_letter)
            if index >= 0:
                combo.setCurrentIndex(index)

        if detected:
            QMessageBox.information(
                self,
                "Auto-Detection Complete",
                f"Detected {len(detected)} field mappings:\n\n" +
                "\n".join([f"  {k.replace('_', ' ').title()} → Column {v}" for k, v in detected.items()])
            )
        else:
            QMessageBox.information(
                self,
                "Auto-Detection",
                "Could not auto-detect any field mappings.\n\n"
                "Please map fields manually."
            )

    def _initialize_validation_page(self):
        """Validate mappings and show preview"""
        # Get mappings
        self.field_mapping = {}
        for field, combo in self.mapping_combos.items():
            col_letter = combo.currentData()
            if col_letter:
                self.field_mapping[col_letter] = field

        # Check required fields
        if 'roll_no' not in self.field_mapping.values():
            self.validation_text.setPlainText("ERROR: Roll Number field must be mapped (required)")
            return

        if 'name' not in self.field_mapping.values():
            self.validation_text.setPlainText("ERROR: Name field must be mapped (required)")
            return

        # Try to read and validate some records
        file_path = self.file_path_edit.text()
        start_row = self.spin_start_row.value()

        try:
            import openpyxl

            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet = workbook.active

            candidates_preview = []
            errors = []
            duplicates = []

            for row_idx, row in enumerate(sheet.iter_rows(min_row=start_row, max_row=start_row+9), start=start_row):
                try:
                    candidate_data = {}
                    for col_letter, field_name in self.field_mapping.items():
                        col_idx = openpyxl.utils.column_index_from_string(col_letter) - 1
                        if col_idx < len(row):
                            cell_value = row[col_idx].value
                            if cell_value is not None:
                                candidate_data[field_name] = str(cell_value).strip()

                    if 'roll_no' not in candidate_data or not candidate_data['roll_no']:
                        errors.append(f"Row {row_idx}: Missing roll number")
                        continue

                    if 'name' not in candidate_data or not candidate_data['name']:
                        errors.append(f"Row {row_idx}: Missing name")
                        continue

                    # Check for duplicates in existing database
                    if self.candidate_db.get_candidate(candidate_data['roll_no']):
                        duplicates.append(candidate_data['roll_no'])

                    candidate = Candidate(**candidate_data)
                    candidates_preview.append(candidate)

                except Exception as e:
                    errors.append(f"Row {row_idx}: {str(e)}")

            workbook.close()

            # Show validation results
            validation_lines = []
            validation_lines.append(f"✓ Mapped {len(self.field_mapping)} fields")
            validation_lines.append(f"✓ Preview: {len(candidates_preview)} valid records (from first 10 rows)")

            if duplicates:
                validation_lines.append(f"\n⚠ Found {len(duplicates)} duplicate roll numbers:")
                validation_lines.append(f"  {', '.join(duplicates[:5])}")
                if len(duplicates) > 5:
                    validation_lines.append(f"  ... and {len(duplicates)-5} more")

            if errors:
                validation_lines.append(f"\n✗ Errors found ({len(errors)}):")
                for error in errors[:5]:
                    validation_lines.append(f"  - {error}")
                if len(errors) > 5:
                    validation_lines.append(f"  ... and {len(errors)-5} more")

            self.validation_text.setPlainText("\n".join(validation_lines))

            # Populate preview table
            if candidates_preview:
                self.import_preview_table.setRowCount(len(candidates_preview))
                self.import_preview_table.setColumnCount(7)
                self.import_preview_table.setHorizontalHeaderLabels([
                    'Roll No', 'Name', 'Father Name', 'Group', 'Section', 'Contact', 'Email'
                ])

                for row_idx, candidate in enumerate(candidates_preview):
                    self.import_preview_table.setItem(row_idx, 0, QTableWidgetItem(candidate.roll_no))
                    self.import_preview_table.setItem(row_idx, 1, QTableWidgetItem(candidate.name))
                    self.import_preview_table.setItem(row_idx, 2, QTableWidgetItem(candidate.father_name))
                    self.import_preview_table.setItem(row_idx, 3, QTableWidgetItem(candidate.group))
                    self.import_preview_table.setItem(row_idx, 4, QTableWidgetItem(candidate.section))
                    self.import_preview_table.setItem(row_idx, 5, QTableWidgetItem(candidate.contact))
                    self.import_preview_table.setItem(row_idx, 6, QTableWidgetItem(candidate.email))

                self.import_preview_table.resizeColumnsToContents()

        except Exception as e:
            self.validation_text.setPlainText(f"Validation failed:\n{str(e)}")

    def _perform_import(self):
        """Actually perform the import"""
        self.progress_bar.setValue(0)
        self.results_text.setPlainText("Importing candidates from Excel...\n\nPlease wait...")

        # Get parameters
        file_path = self.file_path_edit.text()
        start_row = self.spin_start_row.value()
        skip_duplicates = self.check_skip_duplicates.isChecked()

        # Perform import
        try:
            self.progress_bar.setValue(30)

            self.import_result = self.candidate_db.import_from_excel(
                file_path,
                self.field_mapping,
                skip_duplicates=skip_duplicates,
                start_row=start_row
            )

            self.progress_bar.setValue(100)

            # Show results
            results_lines = []
            results_lines.append("=" * 50)
            results_lines.append("IMPORT COMPLETE")
            results_lines.append("=" * 50)
            results_lines.append("")
            results_lines.append(f"✓ Successfully added: {self.import_result['added']} candidates")
            results_lines.append(f"⊘ Skipped (duplicates): {self.import_result['skipped']} candidates")
            results_lines.append(f"📊 Total rows processed: {self.import_result['total_rows']}")
            results_lines.append("")

            if self.import_result['errors']:
                results_lines.append(f"✗ Errors encountered: {len(self.import_result['errors'])}")
                results_lines.append("")
                results_lines.append("Error Details:")
                for error in self.import_result['errors'][:10]:
                    results_lines.append(f"  • {error}")
                if len(self.import_result['errors']) > 10:
                    results_lines.append(f"  ... and {len(self.import_result['errors'])-10} more errors")
            else:
                results_lines.append("✓ No errors encountered!")

            results_lines.append("")
            results_lines.append("=" * 50)
            results_lines.append("You can now close this wizard.")
            results_lines.append("=" * 50)

            self.results_text.setPlainText("\n".join(results_lines))

        except Exception as e:
            self.progress_bar.setValue(0)
            self.results_text.setPlainText(f"IMPORT FAILED\n\nError: {str(e)}")
