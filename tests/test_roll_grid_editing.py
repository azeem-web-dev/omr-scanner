"""
Quick test to verify Roll Number Grid table is editable
Run this to check if double-click editing works
"""

from PyQt6.QtWidgets import QApplication
from enhanced_omr_designer import RollNumberGridDialog
from config import EnhancedOMRConfig
import sys

def test_roll_grid():
    """Test the roll number grid dialog"""
    app = QApplication(sys.argv)

    # Create config
    config = EnhancedOMRConfig()

    # Open the dialog
    dialog = RollNumberGridDialog(config)

    print("=" * 60)
    print("ROLL NUMBER GRID - EDITING TEST")
    print("=" * 60)
    print()
    print("The dialog should open now.")
    print()
    print("TEST THESE:")
    print("1. DOUBLE-CLICK a cell in 'Character Set' column")
    print("   → Should show cursor and allow typing")
    print()
    print("2. TYPE: 0123456789")
    print("   → Should replace text")
    print()
    print("3. Press ENTER")
    print("   → Should save changes")
    print("   → 'Count' column should update to '10'")
    print()
    print("4. Try scrolling with mouse wheel")
    print("   → Table should scroll smoothly")
    print()
    print("5. Click a row, then click '0-9' button")
    print("   → Should set character set to 0123456789")
    print()
    print("=" * 60)
    print()

    # Show the dialog
    result = dialog.exec()

    if result:
        print("\n✅ Dialog closed with OK")
        print(f"Total rows configured: {dialog.table.rowCount()}")
        print("\nRow configurations:")
        for row in range(dialog.table.rowCount()):
            charset_item = dialog.table.item(row, 1)
            if charset_item:
                charset = charset_item.text()
                print(f"  Row {row}: {charset} ({len(charset)} chars)")
    else:
        print("\n❌ Dialog cancelled")

if __name__ == "__main__":
    test_roll_grid()
