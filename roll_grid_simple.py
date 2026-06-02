"""
COMPLETELY NEW APPROACH - Using QLineEdit widgets for direct editing
This bypasses all QTableWidget editing issues
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QPushButton,
    QLabel, QLineEdit, QScrollArea, QWidget, QGridLayout,
    QMessageBox, QCheckBox, QDialogButtonBox, QSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor
from config import RollNumberRowConfig
import json


class SimpleRollGridRow(QWidget):
    """A single row in the roll number grid - uses QLineEdit for easy editing"""

    changed = pyqtSignal()

    def __init__(self, row_num, charset="0123456789", description="", parent=None):
        super().__init__(parent)

        self.row_num = row_num
        self.init_ui(charset, description)

    def init_ui(self, charset, description):
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 2, 5, 2)

        # Row number label
        self.row_label = QLabel(str(self.row_num))
        self.row_label.setFixedWidth(40)
        self.row_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.row_label.setStyleSheet("background: #f0f0f0; padding: 5px; border: 1px solid #ccc;")
        layout.addWidget(self.row_label)

        # Character set input - DIRECT QLineEdit!
        self.charset_input = QLineEdit(charset)
        self.charset_input.setFixedWidth(300)
        self.charset_input.setPlaceholderText("Type characters here (e.g., 0123456789)")
        self.charset_input.textChanged.connect(self.on_charset_changed)
        self.charset_input.setStyleSheet("padding: 5px; font-size: 12px;")
        layout.addWidget(self.charset_input)

        # Count label (auto-updated)
        self.count_label = QLabel(str(len(charset)))
        self.count_label.setFixedWidth(50)
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.count_label.setStyleSheet("background: #f9f9f9; padding: 5px; border: 1px solid #ccc;")
        layout.addWidget(self.count_label)

        # Description input
        self.desc_input = QLineEdit(description)
        self.desc_input.setFixedWidth(200)
        self.desc_input.setPlaceholderText("Optional description")
        self.desc_input.setStyleSheet("padding: 5px; font-size: 12px;")
        layout.addWidget(self.desc_input)

        # Quick set buttons
        btn_09 = QPushButton("0-9")
        btn_09.setFixedWidth(40)
        btn_09.clicked.connect(lambda: self.set_charset("0123456789"))
        layout.addWidget(btn_09)

        btn_az = QPushButton("A-Z")
        btn_az.setFixedWidth(40)
        btn_az.clicked.connect(lambda: self.set_charset("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
        layout.addWidget(btn_az)

        layout.addStretch()

        self.setLayout(layout)

    def on_charset_changed(self, text):
        """Update count when charset changes"""
        self.count_label.setText(str(len(text)))
        self.changed.emit()

    def set_charset(self, charset):
        """Set character set from button"""
        self.charset_input.setText(charset)

    def get_data(self):
        """Get row data"""
        return {
            'row': self.row_num,
            'charset': self.charset_input.text(),
            'count': len(self.charset_input.text()),
            'description': self.desc_input.text()
        }

    def update_row_number(self, num):
        """Update row number after reordering"""
        self.row_num = num
        self.row_label.setText(str(num))


class SimpleRollGridDialog(QDialog):
    """Simple Roll Number Grid Configuration using QLineEdit widgets"""

    def __init__(self, config, parent=None):
        super().__init__(parent)

        self.config = config  # This will be EnhancedOMRConfig from enhanced_omr_designer.py
        self.rows = []

        self.setWindowTitle("Roll Number Grid Configuration - SIMPLE VERSION")
        self.setMinimumSize(900, 600)

        self.init_ui()
        self.load_config()

    def init_ui(self):
        main_layout = QVBoxLayout()

        # Title
        title = QLabel("Roll Number Grid Configuration")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        main_layout.addWidget(title)

        # Instructions
        instructions = QLabel("✅ Simply TYPE in the text boxes below - no double-clicking needed!")
        instructions.setStyleSheet("color: green; font-weight: bold; padding: 10px;")
        main_layout.addWidget(instructions)

        # Enable checkbox
        self.enable_check = QCheckBox("Enable Custom Roll Number Grid")
        self.enable_check.setChecked(self.config.enable_custom_roll_grid)
        main_layout.addWidget(self.enable_check)

        # Headers
        header_widget = QWidget()
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(5, 5, 5, 5)

        h1 = QLabel("Row")
        h1.setFixedWidth(40)
        h1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h1.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        header_layout.addWidget(h1)

        h2 = QLabel("Character Set (Type directly here!)")
        h2.setFixedWidth(300)
        h2.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        header_layout.addWidget(h2)

        h3 = QLabel("Count")
        h3.setFixedWidth(50)
        h3.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h3.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        header_layout.addWidget(h3)

        h4 = QLabel("Description")
        h4.setFixedWidth(200)
        h4.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        header_layout.addWidget(h4)

        h5 = QLabel("Quick Set")
        h5.setFixedWidth(80)
        h5.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        header_layout.addWidget(h5)

        header_layout.addStretch()
        header_widget.setLayout(header_layout)
        main_layout.addWidget(header_widget)

        # Scroll area for rows
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(300)

        # Container for rows
        self.rows_container = QWidget()
        self.rows_layout = QVBoxLayout()
        self.rows_layout.setSpacing(2)
        self.rows_container.setLayout(self.rows_layout)

        scroll.setWidget(self.rows_container)
        main_layout.addWidget(scroll)

        # Control buttons
        btn_layout = QHBoxLayout()

        add_btn = QPushButton("+ Add Row")
        add_btn.clicked.connect(self.add_row)
        btn_layout.addWidget(add_btn)

        remove_btn = QPushButton("- Remove Last Row")
        remove_btn.clicked.connect(self.remove_last_row)
        btn_layout.addWidget(remove_btn)

        clear_btn = QPushButton("Clear All")
        clear_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(clear_btn)

        # Preset buttons
        preset_6 = QPushButton("Preset: 6 Digits")
        preset_6.clicked.connect(lambda: self.apply_preset(6, "digits"))
        btn_layout.addWidget(preset_6)

        preset_mixed = QPushButton("Preset: Letter + 5 Digits")
        preset_mixed.clicked.connect(lambda: self.apply_preset(6, "mixed"))
        btn_layout.addWidget(preset_mixed)

        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        # Status
        self.status_label = QLabel("Ready. Simply type in the text boxes above!")
        self.status_label.setStyleSheet("background: #e8f5e9; padding: 10px; border-radius: 5px;")
        main_layout.addWidget(self.status_label)

        # Dialog buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.save_and_close)
        buttons.rejected.connect(self.reject)
        main_layout.addWidget(buttons)

        self.setLayout(main_layout)

    def add_row(self, charset="0123456789", description=""):
        """Add a new row"""
        row_num = len(self.rows)
        row_widget = SimpleRollGridRow(row_num, charset, description)
        row_widget.changed.connect(self.on_row_changed)

        self.rows.append(row_widget)
        self.rows_layout.addWidget(row_widget)

        self.update_status(f"Added row {row_num}")

    def remove_last_row(self):
        """Remove the last row"""
        if self.rows:
            row = self.rows.pop()
            self.rows_layout.removeWidget(row)
            row.deleteLater()
            self.update_status(f"Removed last row")

    def clear_all(self):
        """Clear all rows"""
        for row in self.rows:
            self.rows_layout.removeWidget(row)
            row.deleteLater()
        self.rows = []
        self.update_status("Cleared all rows")

    def apply_preset(self, num_rows, preset_type):
        """Apply a preset configuration"""
        self.clear_all()

        if preset_type == "digits":
            for i in range(num_rows):
                self.add_row("0123456789", f"Digit {i+1}")
        elif preset_type == "mixed":
            self.add_row("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "Letter prefix")
            for i in range(num_rows - 1):
                self.add_row("0123456789", f"Digit {i+1}")

        self.update_status(f"Applied preset: {preset_type}")

    def on_row_changed(self):
        """Handle row changes"""
        self.update_status("Configuration updated")

    def update_status(self, message):
        """Update status message"""
        self.status_label.setText(f"✅ {message}")
        self.status_label.setStyleSheet("background: #e8f5e9; color: green; padding: 10px; border-radius: 5px;")

    def load_config(self):
        """Load existing configuration"""
        if self.config.roll_row_configs:
            for row_config in self.config.roll_row_configs:
                self.add_row(row_config.character_set, row_config.label)
        else:
            # Default: 6 digit rows
            for i in range(6):
                self.add_row("0123456789", f"Digit {i+1}")

    def save_and_close(self):
        """Save configuration and close"""
        # Update config
        self.config.enable_custom_roll_grid = self.enable_check.isChecked()

        # Save row configs
        self.config.roll_row_configs = []
        for row_widget in self.rows:
            data = row_widget.get_data()
            row_config = RollNumberRowConfig(
                row_index=data['row'],
                character_set=data['charset'],
                num_columns=data['count'],
                label=data['description']
            )
            self.config.roll_row_configs.append(row_config)

        self.update_status("Configuration saved!")
        self.accept()


# Test function
def test_simple_dialog():
    """Test the simple dialog"""
    from PyQt6.QtWidgets import QApplication
    import sys

    app = QApplication(sys.argv)

    # Create a mock config object with necessary attributes
    class MockConfig:
        def __init__(self):
            self.enable_custom_roll_grid = False
            self.roll_row_configs = []

    config = MockConfig()

    # Create and show dialog
    dialog = SimpleRollGridDialog(config)

    print("=" * 60)
    print("SIMPLE ROLL GRID DIALOG TEST")
    print("=" * 60)
    print()
    print("✅ This uses QLineEdit widgets - just TYPE directly!")
    print("✅ No double-clicking needed!")
    print("✅ No table editing issues!")
    print()
    print("INSTRUCTIONS:")
    print("1. Click in any 'Character Set' text box")
    print("2. Type your characters (e.g., 0123456789)")
    print("3. Count updates automatically")
    print("4. Use Quick Set buttons for convenience")
    print()
    print("=" * 60)

    result = dialog.exec()

    if result:
        print("\n✅ Configuration saved!")
        print(f"Enabled: {config.enable_custom_roll_grid}")
        print(f"Rows configured: {len(config.roll_row_configs)}")
        for row_config in config.roll_row_configs:
            print(f"  Row {row_config.row_index}: {row_config.character_set} ({row_config.num_columns} chars)")
    else:
        print("\n❌ Cancelled")

    sys.exit(0)


if __name__ == "__main__":
    test_simple_dialog()