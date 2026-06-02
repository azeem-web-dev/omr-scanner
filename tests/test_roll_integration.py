"""
Test script to verify custom roll grid integration with preview and PDF generation
"""

from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QImage
import sys
import os

# Import the necessary modules
from enhanced_omr_designer import EnhancedOMRConfig, UltraOMRGenerator
from roll_grid_simple import SimpleRollGridDialog
from config import RollNumberRowConfig
import fitz  # PyMuPDF


class TestRollGridIntegration(QMainWindow):
    """Test window to verify roll grid integration"""

    def __init__(self):
        super().__init__()

        # Create config
        self.config = EnhancedOMRConfig()

        # Set up basic config
        self.config.total_questions = 50
        self.config.num_columns = 2

        self.setWindowTitle("Test Roll Grid Integration")
        self.setGeometry(100, 100, 1000, 700)

        # Create UI
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Status label
        self.status_label = QLabel("Ready to test roll grid integration")
        self.status_label.setStyleSheet("padding: 10px; background: #f0f0f0;")
        layout.addWidget(self.status_label)

        # Buttons
        btn_configure = QPushButton("1. Configure Custom Roll Grid")
        btn_configure.clicked.connect(self.configure_roll_grid)
        layout.addWidget(btn_configure)

        btn_check = QPushButton("2. Check Configuration")
        btn_check.clicked.connect(self.check_configuration)
        layout.addWidget(btn_check)

        btn_generate = QPushButton("3. Generate PDF with Custom Grid")
        btn_generate.clicked.connect(self.generate_pdf)
        layout.addWidget(btn_generate)

        btn_preview = QPushButton("4. Show Preview")
        btn_preview.clicked.connect(self.show_preview)
        layout.addWidget(btn_preview)

        # Preview label
        self.preview_label = QLabel("Preview will appear here")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumHeight(400)
        self.preview_label.setStyleSheet("border: 1px solid #ccc;")
        layout.addWidget(self.preview_label)

    def configure_roll_grid(self):
        """Open the roll grid configuration dialog"""
        self.status_label.setText("Opening roll grid configuration...")

        # Open the simple roll grid dialog
        dialog = SimpleRollGridDialog(self.config, self)

        if dialog.exec():
            self.status_label.setText("✅ Roll grid configured successfully!")
            self.status_label.setStyleSheet("padding: 10px; background: #e8f5e9; color: green;")

            # Show what was configured
            if self.config.enable_custom_roll_grid:
                msg = f"Custom grid ENABLED with {len(self.config.roll_row_configs)} rows:\n"
                for row_config in self.config.roll_row_configs:
                    msg += f"  Row {row_config.row_index}: {row_config.character_set[:20]}... ({row_config.num_columns} chars)\n"
                QMessageBox.information(self, "Configuration Saved", msg)
            else:
                QMessageBox.information(self, "Configuration Saved",
                                      "Custom grid DISABLED - will use standard numeric grid")
        else:
            self.status_label.setText("Configuration cancelled")

    def check_configuration(self):
        """Check current configuration"""
        if self.config.enable_custom_roll_grid:
            msg = f"✅ Custom roll grid is ENABLED\n\n"
            msg += f"Number of rows configured: {len(self.config.roll_row_configs)}\n\n"

            for i, row_config in enumerate(self.config.roll_row_configs):
                msg += f"Row {i}: \n"
                msg += f"  Character set: {row_config.character_set}\n"
                msg += f"  Number of columns: {row_config.num_columns}\n"
                msg += f"  Label: {row_config.label}\n\n"
        else:
            msg = "❌ Custom roll grid is DISABLED\n"
            msg += "Standard numeric grid (0-9) will be used"

        QMessageBox.information(self, "Current Configuration", msg)

    def generate_pdf(self):
        """Generate PDF with current configuration"""
        self.status_label.setText("Generating PDF...")

        try:
            # Generate PDF
            filename = "test_roll_grid.pdf"
            generator = UltraOMRGenerator(self.config)
            generator.generate_pdf(filename, num_sheets=1)

            self.status_label.setText(f"✅ PDF generated: {filename}")
            self.status_label.setStyleSheet("padding: 10px; background: #e8f5e9; color: green;")

            # Check what was used
            if self.config.enable_custom_roll_grid:
                msg = f"PDF generated with CUSTOM roll grid:\n"
                for row_config in self.config.roll_row_configs:
                    msg += f"  {row_config.character_set}\n"
            else:
                msg = "PDF generated with STANDARD numeric grid (0-9)"

            QMessageBox.information(self, "PDF Generated", msg)

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
            self.status_label.setStyleSheet("padding: 10px; background: #ffebee; color: red;")
            QMessageBox.critical(self, "Error", f"Failed to generate PDF:\n{str(e)}")

    def show_preview(self):
        """Show preview of generated PDF"""
        self.status_label.setText("Loading preview...")

        filename = "test_roll_grid.pdf"
        if not os.path.exists(filename):
            QMessageBox.warning(self, "No PDF", "Please generate PDF first (button 3)")
            return

        try:
            # Open PDF and convert to image
            pdf = fitz.open(filename)
            page = pdf[0]

            # Render at higher resolution for better quality
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)

            # Convert to QPixmap
            img_data = pix.tobytes("ppm")
            qimg = QImage.fromData(img_data)
            pixmap = QPixmap.fromImage(qimg)

            # Scale to fit
            scaled = pixmap.scaled(800, 600, Qt.AspectRatioMode.KeepAspectRatio,
                                  Qt.TransformationMode.SmoothTransformation)

            self.preview_label.setPixmap(scaled)
            pdf.close()

            self.status_label.setText("✅ Preview loaded - check if custom roll grid is visible!")
            self.status_label.setStyleSheet("padding: 10px; background: #e8f5e9; color: green;")

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
            QMessageBox.critical(self, "Error", f"Failed to load preview:\n{str(e)}")


def main():
    app = QApplication(sys.argv)

    print("=" * 60)
    print("ROLL GRID INTEGRATION TEST")
    print("=" * 60)
    print()
    print("This test verifies that custom roll grid configuration")
    print("properly integrates with PDF generation and preview.")
    print()
    print("STEPS TO TEST:")
    print("1. Click 'Configure Custom Roll Grid'")
    print("2. Enable custom grid and add some rows")
    print("3. Click 'Check Configuration' to verify")
    print("4. Click 'Generate PDF' to create PDF")
    print("5. Click 'Show Preview' to see result")
    print()
    print("The custom roll grid should appear in the PDF!")
    print("=" * 60)

    window = TestRollGridIntegration()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()