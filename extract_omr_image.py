"""Extract OMR sheet as image for analysis"""
from pdf2image import convert_from_path
import cv2
import numpy as np

print("Converting PDF to image...")
try:
    # Convert first page of PDF to image
    images = convert_from_path("160_BITS_OMR_reference.pdf", dpi=300, first_page=1, last_page=1)

    if images:
        # Save as PNG
        img = images[0]
        img.save("omr_reference_layout.png", "PNG")
        print(f"Saved: omr_reference_layout.png ({img.size[0]}x{img.size[1]} pixels)")

        # Also save as OpenCV-readable format
        img_array = np.array(img)
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        cv2.imwrite("omr_reference_layout_cv.png", img_bgr)
        print("Saved: omr_reference_layout_cv.png (for OpenCV analysis)")

        print("\nImage ready for analysis!")
    else:
        print("No pages found in PDF")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
