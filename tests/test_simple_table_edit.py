"""
Simple test to verify QTableWidget editing works
This is a minimal example to test table editing
"""

from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLabel
)
from PyQt6.QtCore import Qt
import sys

class SimpleTableTest(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple Table Edit Test")
        self.setMinimumSize(600, 400)

        layout = QVBoxLayout()

        # Instructions
        label = QLabel("TEST: Click any cell in 'Editable' column and type!")
        layout.addWidget(label)

        # Create table
        self.table = QTableWidget()
        self.table.setRowCount(5)
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Read-Only", "Editable", "Count"])

        # Set column widths
        self.table.setColumnWidth(0, 100)
        self.table.setColumnWidth(1, 200)
        self.table.setColumnWidth(2, 100)

        # Enable editing
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.DoubleClicked |
            QTableWidget.EditTrigger.SelectedClicked |
            QTableWidget.EditTrigger.EditKeyPressed |
            QTableWidget.EditTrigger.AnyKeyPressed
        )

        # Add sample data
        for row in range(5):
            # Read-only column
            item0 = QTableWidgetItem(f"Row {row}")
            item0.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
            self.table.setItem(row, 0, item0)

            # Editable column
            item1 = QTableWidgetItem("Click to edit")
            item1.setFlags(Qt.ItemFlag.ItemIsSelectable |
                          Qt.ItemFlag.ItemIsEnabled |
                          Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 1, item1)

            # Count column
            item2 = QTableWidgetItem("0")
            item2.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
            self.table.setItem(row, 2, item2)

        # Connect to update count
        self.table.cellChanged.connect(self.on_cell_changed)

        layout.addWidget(self.table)

        # Test buttons
        btn_layout = QHBoxLayout()

        test_btn = QPushButton("Set Test Data")
        test_btn.clicked.connect(self.set_test_data)
        btn_layout.addWidget(test_btn)

        check_btn = QPushButton("Check Editable Status")
        check_btn.clicked.connect(self.check_editable)
        btn_layout.addWidget(check_btn)

        layout.addLayout(btn_layout)

        # Status label
        self.status = QLabel("Status: Ready")
        layout.addWidget(self.status)

        self.setLayout(layout)

    def on_cell_changed(self, row, col):
        """Update count when editable column changes"""
        if col == 1:  # Editable column
            item = self.table.item(row, 1)
            if item:
                text = item.text()
                count_item = self.table.item(row, 2)
                if count_item:
                    self.table.blockSignals(True)
                    count_item.setText(str(len(text)))
                    self.table.blockSignals(False)
                self.status.setText(f"Status: Changed row {row} to '{text}' (length: {len(text)})")

    def set_test_data(self):
        """Set test data in editable column"""
        test_data = ["0123456789", "ABCDEFG", "Hello", "Test", "12345"]
        self.table.blockSignals(True)
        for row in range(min(5, len(test_data))):
            item = self.table.item(row, 1)
            if item:
                item.setText(test_data[row])
            count_item = self.table.item(row, 2)
            if count_item:
                count_item.setText(str(len(test_data[row])))
        self.table.blockSignals(False)
        self.status.setText("Status: Test data set")

    def check_editable(self):
        """Check if cells are editable"""
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 1)
            if item:
                flags = item.flags()
                is_editable = bool(flags & Qt.ItemFlag.ItemIsEditable)
                print(f"Row {row}: Editable = {is_editable}, Flags = {flags}")
        self.status.setText("Status: Check console for editable status")

def main():
    app = QApplication(sys.argv)
    dialog = SimpleTableTest()

    print("=" * 60)
    print("SIMPLE TABLE EDIT TEST")
    print("=" * 60)
    print()
    print("INSTRUCTIONS:")
    print("1. Click any cell in 'Editable' column")
    print("2. Type something (e.g., '0123456789')")
    print("3. Press Enter or click elsewhere")
    print("4. Count column should update")
    print()
    print("If editing works here but not in Roll Number Grid,")
    print("then there's a specific issue with that dialog.")
    print("=" * 60)

    dialog.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()