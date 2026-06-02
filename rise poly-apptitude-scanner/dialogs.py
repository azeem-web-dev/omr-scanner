"""
Advanced Configuration Dialogs for Smart Scan OMR System
Includes exam settings, section configuration, and marking scheme setup
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QPushButton, QSpinBox, QDoubleSpinBox, QTableWidget, QTableWidgetItem,
    QDialogButtonBox, QMessageBox, QColorDialog, QHeaderView, QGroupBox,
    QComboBox, QTextEdit, QFileDialog, QWidget, QScrollArea
)
from PyQt6.QtGui import QColor, QBrush, QFont
from PyQt6.QtCore import Qt
from config import ExamSettings, Section, Config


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
        header = QLabel("<b style='font-size: 16pt; color: #0D6EFD;'>⚙ Configure Exam Settings</b>")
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
        basic_group = QGroupBox("📋 Basic Settings")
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
        marking_group = QGroupBox("🎯 Marking Scheme")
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
        sections_group = QGroupBox("📑 Sections Configuration")
        sections_layout = QVBoxLayout()
        sections_layout.setSpacing(15)

        # Info label
        info_label = QLabel("Define sections to categorize questions (e.g., Physics, Chemistry, Maths)")
        info_label.setStyleSheet("color: #6C757D; font-size: 9pt;")
        sections_layout.addWidget(info_label)

        # Buttons for section management
        section_buttons = QHBoxLayout()
        section_buttons.setSpacing(10)

        self.btn_add_section = QPushButton("➕ Add Section")
        self.btn_add_section.clicked.connect(self._add_section)
        self.btn_add_section.setMinimumHeight(28)

        self.btn_edit_section = QPushButton("✏ Edit Section")
        self.btn_edit_section.clicked.connect(self._edit_section)
        self.btn_edit_section.setMinimumHeight(28)

        self.btn_remove_section = QPushButton("🗑 Remove")
        self.btn_remove_section.clicked.connect(self._remove_section)
        self.btn_remove_section.setMinimumHeight(28)

        self.btn_auto_sections = QPushButton("⚡ Auto: PCM Sections")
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
        template_label = QLabel("💾 Templates:")
        template_label.setStyleSheet("font-weight: 600; color: #212529;")

        self.btn_save_template = QPushButton("Save as Template")
        self.btn_save_template.clicked.connect(self._save_template)
        self.btn_save_template.setMinimumHeight(28)

        self.btn_load_template = QPushButton("Load Template")
        self.btn_load_template.clicked.connect(self._load_template)
        self.btn_load_template.setMinimumHeight(28)

        template_layout.addWidget(template_label)
        template_layout.addWidget(self.btn_save_template)
        template_layout.addWidget(self.btn_load_template)
        template_layout.addStretch()
        bottom_layout.addLayout(template_layout)

        # Dialog buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.button(QDialogButtonBox.StandardButton.Ok).setText("✓ Apply Settings")
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setText("✕ Cancel")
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
                self._load_current_settings()
                QMessageBox.information(self, "Success", "Template loaded successfully!")
            except Exception as e:
                QMessageBox.warning(self, "Load Error", str(e))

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
        header = QLabel("<b style='font-size: 14pt; color: #0D6EFD;'>📝 Section Details</b>")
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
        self.btn_pick_color = QPushButton("🎨 Choose Color")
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
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("✓ Save")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("✕ Cancel")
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
