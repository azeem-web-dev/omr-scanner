"""Convert OMR DOCX to PDF for visualization"""
from docx2pdf import convert
import sys

print("Converting 160 BITS OMR.docx to PDF...")
try:
    convert("160 BITS OMR (3).docx", "160_BITS_OMR_reference.pdf")
    print("Success! Created: 160_BITS_OMR_reference.pdf")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
