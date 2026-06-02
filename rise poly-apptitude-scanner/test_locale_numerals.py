"""
Test script to verify system locale numerals are being used
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

def test_locale_numerals():
    app = QApplication(sys.argv)

    # Create main window
    window = QMainWindow()
    window.setWindowTitle("Locale Numeral Test")
    window.resize(400, 300)

    # Create central widget
    central = QWidget()
    window.setCentralWidget(central)
    layout = QVBoxLayout(central)

    # Create table
    table = QTableWidget(10, 3)
    table.setHorizontalHeaderLabels(["Number", "Squared", "Cubed"])

    # Set vertical header font without forcing Western numerals
    font = QFont("Segoe UI", 10)
    # No StyleHint.SansSerif - allows system locale numerals
    table.verticalHeader().setFont(font)

    # Fill table with numbers
    for i in range(10):
        # Column 1: Number
        num_item = QTableWidgetItem(str(i + 1))
        num_font = QFont("Segoe UI", 10)
        # No StyleHint - allows system locale
        num_item.setFont(num_font)
        table.setItem(i, 0, num_item)

        # Column 2: Squared
        sq_item = QTableWidgetItem(str((i + 1) ** 2))
        sq_item.setFont(num_font)
        table.setItem(i, 1, sq_item)

        # Column 3: Cubed
        cube_item = QTableWidgetItem(str((i + 1) ** 3))
        cube_item.setFont(num_font)
        table.setItem(i, 2, cube_item)

    layout.addWidget(table)

    print("Test window created successfully!")
    print("Table should display numerals according to system locale settings.")
    print("- Row numbers (left side)")
    print("- Cell content")
    print("All should use your system's default numeral format.")

    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    test_locale_numerals()