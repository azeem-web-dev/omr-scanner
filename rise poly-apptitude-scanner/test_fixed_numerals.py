"""
Test script to verify the fix for standard Arabic numerals (1,2,3)
by using a custom # column instead of vertical headers
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QLabel, QHeaderView
from PyQt6.QtGui import QFont, QColor, QBrush
from PyQt6.QtCore import Qt, QLocale

def test_fixed_numerals():
    app = QApplication(sys.argv)

    # Force English locale for standard Arabic numerals
    QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))

    # Create main window
    window = QMainWindow()
    window.setWindowTitle("Fixed Numerals Test - Using Custom # Column")
    window.resize(500, 400)

    # Create central widget
    central = QWidget()
    window.setCentralWidget(central)
    layout = QVBoxLayout(central)

    # Add description
    description = QLabel("This table uses a custom '#' column for row numbers\n" +
                        "to avoid locale-specific numeral issues.\n" +
                        "Should display: 1, 2, 3, 4, 5...")
    description.setStyleSheet("padding: 10px; font-size: 11pt; color: #212529;")
    layout.addWidget(description)

    # Create table with # column
    table = QTableWidget(10, 4)
    table.setHorizontalHeaderLabels(["#", "Number", "Squared", "Cubed"])

    # Configure # column
    header = table.horizontalHeader()
    header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
    table.setColumnWidth(0, 40)
    for i in range(1, 4):
        header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)

    # Hide vertical header completely
    table.verticalHeader().setVisible(False)

    # Fill table with data
    for i in range(10):
        # Column 0: Row number (#) - This is what fixes the issue
        num_item = QTableWidgetItem(str(i + 1))
        num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        num_item.setForeground(QBrush(QColor("#6C757D")))
        num_font = QFont("Arial", 10)
        num_font.setBold(True)
        num_item.setFont(num_font)
        table.setItem(i, 0, num_item)

        # Column 1: Number
        table.setItem(i, 1, QTableWidgetItem(str(i + 1)))

        # Column 2: Squared
        table.setItem(i, 2, QTableWidgetItem(str((i + 1) ** 2)))

        # Column 3: Cubed
        table.setItem(i, 3, QTableWidgetItem(str((i + 1) ** 3)))

    layout.addWidget(table)

    print("Fixed numerals test created successfully!")
    print("The '#' column should show: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10")
    print("NOT Bengali/Devanagari numerals")
    print("\nSolution: By using a custom column instead of the vertical header,")
    print("we completely bypass the locale numeral rendering issue.")

    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    test_fixed_numerals()