"""
OCR Review Dialog
Allows manual review and correction of OCR-detected names and roll numbers
"""
import cv2
import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QLineEdit, QSpinBox, QCheckBox, QGroupBox,
    QHeaderView, QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap, QColor
from typing import List, Optional
from models import StudentResult


class OCRReviewDialog(QDialog):
    """Dialog for reviewing and correcting OCR results"""

    # Signal emitted when corrections are saved
    corrections_saved = pyqtSignal()

    def __init__(self, results: List[StudentResult], parent=None):
        """
        Initialize OCR review dialog

        Args:
            results: List of StudentResult objects with OCR data
            parent: Parent widget
        """
        super().__init__(parent)
        self.results = results
        self.current_result_index = -1
        self.filtered_results = []  # Indices of results matching filter

        self.setWindowTitle("OCR Review & Correction")
        self.setMinimumSize(1000, 700)
        self.setup_ui()
        self.apply_filter()

    def setup_ui(self):
        """Setup the user interface"""
        layout = QVBoxLayout(self)

        # ===== Filter Section =====
        filter_group = QGroupBox("Filter Options")
        filter_layout = QHBoxLayout()

        # Confidence threshold
        filter_layout.addWidget(QLabel("Min Confidence:"))
        self.confidence_spin = QSpinBox()
        self.confidence_spin.setRange(0, 100)
        self.confidence_spin.setValue(80)
        self.confidence_spin.setSuffix("%")
        self.confidence_spin.setToolTip("Show only results with confidence below this threshold")
        self.confidence_spin.valueChanged.connect(self.apply_filter)
        filter_layout.addWidget(self.confidence_spin)

        # Quality filter
        filter_layout.addWidget(QLabel("Quality:"))
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["All", "Low Only", "Medium & Low", "High Only"])
        self.quality_combo.setCurrentIndex(2)  # Medium & Low by default
        self.quality_combo.currentIndexChanged.connect(self.apply_filter)
        filter_layout.addWidget(self.quality_combo)

        # Show all checkbox
        self.show_all_checkbox = QCheckBox("Show All Results")
        self.show_all_checkbox.stateChanged.connect(self.apply_filter)
        filter_layout.addWidget(self.show_all_checkbox)

        filter_layout.addStretch()

        # Results count
        self.results_count_label = QLabel()
        filter_layout.addWidget(self.results_count_label)

        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)

        # ===== Results Table =====
        table_label = QLabel("OCR Results (double-click to review):")
        layout.addWidget(table_label)

        self.results_table = QTableWidget()
        self.results_table.setColumnCount(6)
        self.results_table.setHorizontalHeaderLabels([
            "Roll No (Bubble)", "Name (OCR)", "Name Conf", "Roll (OCR)", "Roll Conf", "Status"
        ])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.results_table.itemDoubleClicked.connect(self.on_result_double_clicked)
        layout.addWidget(self.results_table)

        # ===== Review Panel =====
        review_group = QGroupBox("Review Current Result")
        review_layout = QVBoxLayout()

        # Image preview
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumHeight(150)
        self.image_label.setStyleSheet("border: 1px solid #ccc; background: #f5f5f5;")
        review_layout.addWidget(QLabel("Sheet Preview:"))
        review_layout.addWidget(self.image_label)

        # Correction fields
        correction_layout = QHBoxLayout()

        # Name correction
        name_layout = QVBoxLayout()
        name_layout.addWidget(QLabel("Student Name:"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter correct name")
        name_layout.addWidget(self.name_edit)
        self.name_conf_label = QLabel("Confidence: N/A")
        name_layout.addWidget(self.name_conf_label)
        correction_layout.addLayout(name_layout)

        # Roll number correction
        roll_layout = QVBoxLayout()
        roll_layout.addWidget(QLabel("Roll Number (OCR):"))
        self.roll_edit = QLineEdit()
        self.roll_edit.setPlaceholderText("Enter correct roll number")
        roll_layout.addWidget(self.roll_edit)
        self.roll_conf_label = QLabel("Confidence: N/A")
        roll_layout.addWidget(self.roll_conf_label)
        correction_layout.addLayout(roll_layout)

        review_layout.addLayout(correction_layout)

        # Save correction button
        save_btn_layout = QHBoxLayout()
        self.save_correction_btn = QPushButton("Save Correction")
        self.save_correction_btn.clicked.connect(self.save_current_correction)
        self.save_correction_btn.setEnabled(False)
        save_btn_layout.addStretch()
        save_btn_layout.addWidget(self.save_correction_btn)
        review_layout.addLayout(save_btn_layout)

        review_group.setLayout(review_layout)
        layout.addWidget(review_group)

        # ===== Action Buttons =====
        button_layout = QHBoxLayout()

        self.export_btn = QPushButton("Export Low Confidence Report")
        self.export_btn.clicked.connect(self.export_low_confidence_report)
        button_layout.addWidget(self.export_btn)

        button_layout.addStretch()

        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.close_btn)

        layout.addLayout(button_layout)

    def apply_filter(self):
        """Apply filters and update the results table"""
        show_all = self.show_all_checkbox.isChecked()
        min_confidence = self.confidence_spin.value() / 100.0
        quality_filter = self.quality_combo.currentText()

        self.filtered_results.clear()

        for idx, result in enumerate(self.results):
            # Skip if no OCR data
            if result.student_name is None and result.ocr_roll_number is None:
                continue

            # Check confidence threshold
            name_conf = result.name_confidence if result.student_name else 1.0
            roll_conf = result.roll_ocr_confidence if result.ocr_roll_number else 1.0
            min_conf = min(name_conf, roll_conf)

            if show_all:
                self.filtered_results.append(idx)
            else:
                # Apply quality filter
                quality = self.get_quality_category(min_conf)

                if quality_filter == "All":
                    self.filtered_results.append(idx)
                elif quality_filter == "Low Only" and quality == "Low":
                    self.filtered_results.append(idx)
                elif quality_filter == "Medium & Low" and quality in ["Low", "Medium"]:
                    self.filtered_results.append(idx)
                elif quality_filter == "High Only" and quality == "High":
                    self.filtered_results.append(idx)

        self.update_results_table()
        self.results_count_label.setText(f"Showing {len(self.filtered_results)} of {len(self.results)} results")

    def get_quality_category(self, confidence: float) -> str:
        """Get quality category from confidence score"""
        if confidence >= 0.8:
            return "High"
        elif confidence >= 0.5:
            return "Medium"
        else:
            return "Low"

    def update_results_table(self):
        """Update the results table with filtered results"""
        self.results_table.setRowCount(len(self.filtered_results))

        for row, result_idx in enumerate(self.filtered_results):
            result = self.results[result_idx]

            # Roll number (from bubbles)
            self.results_table.setItem(row, 0, QTableWidgetItem(result.roll_number))

            # Name (OCR)
            name_item = QTableWidgetItem(result.student_name or "N/A")
            if result.student_name:
                name_item.setBackground(self.get_confidence_color(result.name_confidence))
            self.results_table.setItem(row, 1, name_item)

            # Name confidence
            name_conf_text = f"{result.name_confidence:.2f}" if result.student_name else "N/A"
            self.results_table.setItem(row, 2, QTableWidgetItem(name_conf_text))

            # Roll (OCR)
            roll_item = QTableWidgetItem(result.ocr_roll_number or "N/A")
            if result.ocr_roll_number:
                roll_item.setBackground(self.get_confidence_color(result.roll_ocr_confidence))
            self.results_table.setItem(row, 3, roll_item)

            # Roll confidence
            roll_conf_text = f"{result.roll_ocr_confidence:.2f}" if result.ocr_roll_number else "N/A"
            self.results_table.setItem(row, 4, QTableWidgetItem(roll_conf_text))

            # Status
            min_conf = min(
                result.name_confidence if result.student_name else 1.0,
                result.roll_ocr_confidence if result.ocr_roll_number else 1.0
            )
            quality = self.get_quality_category(min_conf)
            self.results_table.setItem(row, 5, QTableWidgetItem(quality))

    def get_confidence_color(self, confidence: float) -> QColor:
        """Get color based on confidence level"""
        if confidence >= 0.8:
            return QColor(200, 255, 200)  # Light green
        elif confidence >= 0.5:
            return QColor(255, 255, 200)  # Light yellow
        else:
            return QColor(255, 200, 200)  # Light red

    def on_result_double_clicked(self, item):
        """Handle double-click on a result"""
        row = item.row()
        if 0 <= row < len(self.filtered_results):
            result_idx = self.filtered_results[row]
            self.load_result_for_review(result_idx)

    def load_result_for_review(self, result_idx: int):
        """Load a result for manual review"""
        self.current_result_index = result_idx
        result = self.results[result_idx]

        # Display thumbnail
        if result.raw_image is not None:
            self.display_image(result.raw_image)
        else:
            self.image_label.setText("No image available")

        # Load OCR data
        self.name_edit.setText(result.student_name or "")
        self.roll_edit.setText(result.ocr_roll_number or "")

        # Update confidence labels
        if result.student_name:
            quality = self.get_quality_category(result.name_confidence)
            self.name_conf_label.setText(f"Confidence: {result.name_confidence:.2f} ({quality})")
        else:
            self.name_conf_label.setText("Confidence: N/A")

        if result.ocr_roll_number:
            quality = self.get_quality_category(result.roll_ocr_confidence)
            self.roll_conf_label.setText(f"Confidence: {result.roll_ocr_confidence:.2f} ({quality})")
        else:
            self.roll_conf_label.setText("Confidence: N/A")

        self.save_correction_btn.setEnabled(True)

    def display_image(self, cv_img: np.ndarray):
        """Display OpenCV image in QLabel"""
        try:
            # Convert BGR to RGB
            rgb_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_img.shape
            bytes_per_line = ch * w
            qt_img = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)

            # Scale to fit
            pixmap = QPixmap.fromImage(qt_img)
            scaled_pixmap = pixmap.scaled(
                self.image_label.width() - 10,
                self.image_label.height() - 10,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
        except Exception as e:
            self.image_label.setText(f"Error displaying image: {e}")

    def save_current_correction(self):
        """Save the current correction"""
        if self.current_result_index < 0:
            return

        result = self.results[self.current_result_index]

        # Save corrections
        new_name = self.name_edit.text().strip()
        new_roll = self.roll_edit.text().strip()

        result.student_name = new_name if new_name else None
        result.ocr_roll_number = new_roll if new_roll else None

        # Refresh table
        self.update_results_table()

        # Emit signal
        self.corrections_saved.emit()

        QMessageBox.information(self, "Saved", "Correction saved successfully!")
        self.save_correction_btn.setEnabled(False)

    def export_low_confidence_report(self):
        """Export a report of low confidence detections"""
        from pathlib import Path
        from datetime import datetime

        try:
            output_dir = Path.cwd()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = output_dir / f"OCR_Low_Confidence_Report_{timestamp}.csv"

            import csv
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Roll Number (Bubble)",
                    "Student Name (OCR)",
                    "Name Confidence",
                    "Roll Number (OCR)",
                    "Roll Confidence",
                    "Overall Quality"
                ])

                for result in self.results:
                    if result.student_name or result.ocr_roll_number:
                        min_conf = min(
                            result.name_confidence if result.student_name else 1.0,
                            result.roll_ocr_confidence if result.ocr_roll_number else 1.0
                        )
                        quality = self.get_quality_category(min_conf)

                        if quality in ["Low", "Medium"]:
                            writer.writerow([
                                result.roll_number,
                                result.student_name or "N/A",
                                f"{result.name_confidence:.2f}" if result.student_name else "N/A",
                                result.ocr_roll_number or "N/A",
                                f"{result.roll_ocr_confidence:.2f}" if result.ocr_roll_number else "N/A",
                                quality
                            ])

            QMessageBox.information(
                self,
                "Report Exported",
                f"Low confidence report saved to:\n{filename}"
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Export Error",
                f"Failed to export report:\n{e}"
            )
