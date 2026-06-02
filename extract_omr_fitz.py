"""Extract OMR sheet using PyMuPDF"""
import fitz  # PyMuPDF
from PIL import Image

print("Opening PDF with PyMuPDF...")
try:
    # Open PDF with context manager
    with fitz.open("160_BITS_OMR_reference.pdf") as pdf_document:
        print(f"Total pages: {len(pdf_document)}")

        if len(pdf_document) == 0:
            print("Error: PDF file is empty!")
            exit(1)

        # Get first page
        page = pdf_document[0]

        # Get page dimensions
        rect = page.rect
        print(f"Page size: {rect.width} x {rect.height} points")

        # Render page to pixmap at high resolution
        mat = fitz.Matrix(3.0, 3.0)  # 3x zoom = ~216 DPI
        pix = page.get_pixmap(matrix=mat)

        print(f"Image size: {pix.width} x {pix.height} pixels")

        # Save as PNG
        pix.save("omr_reference_layout.png")
        print("Saved: omr_reference_layout.png")

    print("\nNow analyzing the layout...")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
