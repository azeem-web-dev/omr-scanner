"""
Test script to verify standard Arabic numerals (1,2,3) are displayed
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, QLocale

def test_arabic_numerals():
    app = QApplication(sys.argv)

    # Force English locale for standard Arabic numerals
    QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))

    # Create main window
    window = QMainWindow()
    window.setWindowTitle("Arabic Numeral Test - Should show 1,2,3...")
    window.resize(400, 300)

    # Create central widget
    central = QWidget()
    window.setCentralWidget(central)
    layout = QVBoxLayout(central)

    # Create table
    table = QTableWidget(10, 3)
    table.setHorizontalHeaderLabels(["Number", "Squared", "Cubed"])

    # Manually set row headers to force Arabic numerals
    for i in range(10):
        # Force standard Arabic numeral for row header
        header_item = QTableWidgetItem(str(i + 1))
        table.setVerticalHeaderItem(i, header_item)

        # Column 1: Number
        num_item = QTableWidgetItem(str(i + 1))
        table.setItem(i, 0, num_item)

        # Column 2: Squared
        sq_item = QTableWidgetItem(str((i + 1) ** 2))
        table.setItem(i, 1, sq_item)

        # Column 3: Cubed
        cube_item = QTableWidgetItem(str((i + 1) ** 3))
        table.setItem(i, 2, cube_item)

    layout.addWidget(table)

    print("Test window created successfully!")
    print("Row headers should display: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10")
    print("NOT Bengali/Devanagari numerals")

    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    test_arabic_numerals()