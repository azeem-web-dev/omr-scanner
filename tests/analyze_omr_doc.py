"""Analyze the 160 BITS OMR Word document structure"""
from docx import Document
from docx.shared import Inches, Pt
import json

# Load document
doc = Document('160 BITS OMR (3).docx')

print("=" * 80)
print("OMR DOCUMENT ANALYSIS")
print("=" * 80)

# Basic info
print(f"\nTotal Paragraphs: {len(doc.paragraphs)}")
print(f"Total Tables: {len(doc.tables)}")
print(f"Total Sections: {len(doc.sections)}")

# Page setup
if doc.sections:
    section = doc.sections[0]
    print(f"\nPage Setup:")
    print(f"  Page Width: {section.page_width.inches:.2f} inches")
    print(f"  Page Height: {section.page_height.inches:.2f} inches")
    print(f"  Top Margin: {section.top_margin.inches:.2f} inches")
    print(f"  Bottom Margin: {section.bottom_margin.inches:.2f} inches")
    print(f"  Left Margin: {section.left_margin.inches:.2f} inches")
    print(f"  Right Margin: {section.right_margin.inches:.2f} inches")

# Text content
print("\n" + "=" * 80)
print("TEXT CONTENT (First 30 paragraphs)")
print("=" * 80)
for i, para in enumerate(doc.paragraphs[:30]):
    if para.text.strip():
        print(f"\n[{i}] {para.text[:150]}")
        if para.runs:
            run = para.runs[0]
            print(f"    Font: {run.font.name}, Size: {run.font.size}, Bold: {run.font.bold}")

# Tables analysis
print("\n" + "=" * 80)
print("TABLES ANALYSIS")
print("=" * 80)
for i, table in enumerate(doc.tables):
    print(f"\nTable {i+1}:")
    print(f"  Rows: {len(table.rows)}")
    print(f"  Columns: {len(table.columns)}")
    print(f"  First row cells: {len(table.rows[0].cells) if table.rows else 0}")

    # Show first few cells content
    if table.rows:
        print(f"  Sample content:")
        for row_idx, row in enumerate(table.rows[:3]):
            cell_texts = [cell.text.strip()[:30] for cell in row.cells]
            print(f"    Row {row_idx}: {cell_texts}")

# Look for images/shapes
print("\n" + "=" * 80)
print("DOCUMENT STRUCTURE")
print("=" * 80)

# Check for specific patterns
patterns = {
    'roll_number': [],
    'name': [],
    'question': [],
    'bubble': [],
    'instructions': [],
    'header': []
}

for i, para in enumerate(doc.paragraphs):
    text = para.text.lower()
    if 'roll' in text or 'number' in text:
        patterns['roll_number'].append((i, para.text[:100]))
    if 'name' in text:
        patterns['name'].append((i, para.text[:100]))
    if 'question' in text or 'q.' in text or 'q ' in text:
        patterns['question'].append((i, para.text[:100]))
    if 'bubble' in text or 'circle' in text or 'mark' in text:
        patterns['bubble'].append((i, para.text[:100]))
    if 'instruction' in text:
        patterns['instructions'].append((i, para.text[:100]))
    if i < 10:  # First 10 paragraphs likely header
        patterns['header'].append((i, para.text[:100]))

print("\nPattern Detection:")
for pattern_name, matches in patterns.items():
    print(f"\n{pattern_name.upper()}: {len(matches)} matches")
    for idx, text in matches[:3]:
        print(f"  [{idx}] {text}")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
