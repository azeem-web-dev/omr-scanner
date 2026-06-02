"""Compare generated OMR with reference"""
import fitz

print("Converting generated PDF to image...")
with fitz.open("professional_omr_test.pdf") as pdf:
    if len(pdf) == 0:
        print("Error: PDF file is empty!")
        exit(1)

    page = pdf[0]
    mat = fitz.Matrix(3.0, 3.0)
    pix = page.get_pixmap(matrix=mat)
    pix.save("generated_omr_layout.png")

    print(f"Generated: generated_omr_layout.png ({pix.width}x{pix.height})")

print(f"\nCompare with reference: omr_reference_layout.png")
print("\nOpen both images to verify quality!")
