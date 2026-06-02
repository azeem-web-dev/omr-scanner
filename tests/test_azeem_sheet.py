"""
Quick test with the AZEEM sheet
"""
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 80)
print("TESTING WITH YOUR AZEEM SHEET")
print("=" * 80)
print()
print("SAVE THE OMR SHEET IMAGE (the one with 'AZEEM' written)")
print("as: azeem_sheet.jpg")
print()
print("Then run:")
print("  py test_with_your_sheet.py")
print("  Enter: azeem_sheet.jpg")
print()
print("Current coordinates (just updated):")
print("  name_box_x: 90.0 mm")
print("  name_box_y: 23.0 mm  <- NOW POINTS AT HEADER WHERE 'AZEEM' IS!")
print()
print("This should now extract 'AZEEM' correctly!")
print()
