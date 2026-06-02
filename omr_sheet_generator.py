"""
OMR Sheet Generator
Generates printable OMR sheets from templates
"""
import os
from typing import List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from reportlab.lib.pagesizes import A4, letter, legal, A3
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
from template_schema import OMRTemplate, PaperSize, BubbleStyle, AnchorMark, Point
import io


class OMRSheetGenerator:
    """Generate printable OMR sheets from templates"""

    def __init__(self, template: OMRTemplate):
        self.template = template
        self.dpi = template.processing_config.get("dpi", 300)
        self._setup_paper_size()
        self._load_fonts()

    def _setup_paper_size(self):
        """Setup paper dimensions based on template"""
        paper_map = {
            PaperSize.A4: A4,
            PaperSize.LETTER: letter,
            PaperSize.LEGAL: legal,
            PaperSize.A3: A3
        }
        self.paper_size = paper_map.get(self.template.paper_size, A4)

        # Handle orientation
        if self.template.orientation == "landscape":
            self.paper_size = (self.paper_size[1], self.paper_size[0])

        # Convert to pixels for PIL
        self.width_px = int(self.paper_size[0] * self.dpi / 72)
        self.height_px = int(self.paper_size[1] * self.dpi / 72)

    def _load_fonts(self):
        """Load fonts for text rendering"""
        try:
            # Try to load system fonts
            self.font_title = ImageFont.truetype("arial.ttf", size=int(16 * self.dpi / 72))
            self.font_normal = ImageFont.truetype("arial.ttf", size=int(10 * self.dpi / 72))
            self.font_small = ImageFont.truetype("arial.ttf", size=int(8 * self.dpi / 72))
            self.font_large = ImageFont.truetype("arial.ttf", size=int(14 * self.dpi / 72))
        except:
            # Fallback to default font
            self.font_title = ImageFont.load_default()
            self.font_normal = ImageFont.load_default()
            self.font_small = ImageFont.load_default()
            self.font_large = ImageFont.load_default()

    def generate_sheet(self,
                      sheet_number: int = 1,
                      student_name: Optional[str] = None,
                      roll_number: Optional[str] = None) -> Image.Image:
        """
        Generate a single OMR sheet

        Args:
            sheet_number: Unique sheet number
            student_name: Pre-fill student name (optional)
            roll_number: Pre-fill roll number (optional)

        Returns:
            PIL Image of the OMR sheet
        """
        # Create blank white image
        img = Image.new('RGB', (self.width_px, self.height_px), 'white')
        draw = ImageDraw.Draw(img)

        # Draw anchor marks
        self._draw_anchor_marks(draw)

        # Draw header section
        if self.template.header:
            self._draw_header(draw, sheet_number)

        # Draw student info section
        if self.template.student_info:
            self._draw_student_info(draw, student_name, roll_number)

        # Draw answer sections
        for section in self.template.answer_sections:
            self._draw_answer_section(draw, section)

        # Draw cutting marks
        self._draw_cutting_marks(draw)

        return img

    def _draw_anchor_marks(self, draw: ImageDraw.Draw):
        """Draw anchor marks for alignment"""
        for anchor in self.template.anchor_marks:
            x, y = anchor.position.to_pixels(self.dpi)
            size = int(anchor.size * self.dpi / 25.4)

            if anchor.style == "square":
                draw.rectangle([x, y, x + size, y + size], fill='black')
            elif anchor.style == "circle":
                draw.ellipse([x, y, x + size, y + size], fill='black')
            elif anchor.style == "cross":
                draw.line([x, y + size//2, x + size, y + size//2], fill='black', width=2)
                draw.line([x + size//2, y, x + size//2, y + size], fill='black', width=2)

    def _draw_header(self, draw: ImageDraw.Draw, sheet_number: int):
        """Draw header section"""
        header = self.template.header
        x, y, w, h = header.position.to_pixels(self.dpi)

        # Draw border
        draw.rectangle([x, y, x + w, y + h], outline='black', width=2)

        # Institution name
        if header.institution_name:
            text_y = y + 10
            draw.text((x + w//2, text_y), header.institution_name,
                     font=self.font_large, fill='black', anchor='mt')
            text_y += 30

        # Exam title
        if header.exam_title:
            draw.text((x + w//2, text_y), header.exam_title,
                     font=self.font_title, fill='black', anchor='mt')
            text_y += 30

        # Date and sheet number
        if header.exam_date:
            draw.text((x + 10, text_y), f"Date: {header.exam_date}",
                     font=self.font_normal, fill='black')

        draw.text((x + w - 100, text_y), f"Sheet No: {sheet_number:04d}",
                 font=self.font_normal, fill='black')

        # Instructions
        if header.instructions:
            text_y += 25
            draw.text((x + 10, text_y), f"Instructions: {header.instructions}",
                     font=self.font_small, fill='black')

        # Template ID for automatic detection
        if header.show_template_id:
            template_text = f"TID:{self.template.template_id[:8]}"
            draw.text((x + w - 10, y + h - 10), template_text,
                     font=self.font_small, fill='gray', anchor='rb')

    def _draw_student_info(self, draw: ImageDraw.Draw,
                          student_name: Optional[str] = None,
                          roll_number: Optional[str] = None):
        """Draw student information section"""
        info = self.template.student_info
        x, y, w, h = info.position.to_pixels(self.dpi)

        # Draw border
        draw.rectangle([x, y, x + w, y + h], outline='black', width=2)

        current_x = x + 10
        current_y = y + 10

        # Name field
        if info.name_field:
            draw.text((current_x, current_y), "Name:", font=self.font_normal, fill='black')
            if info.name_field_type == "text_box":
                # Draw text box
                box_x = current_x + 50
                box_w = 200
                draw.rectangle([box_x, current_y, box_x + box_w, current_y + 25],
                              outline='black', width=1)
                if student_name:
                    draw.text((box_x + 5, current_y + 5), student_name,
                             font=self.font_normal, fill='black')
            current_x += 280

        # Roll number field
        draw.text((current_x, current_y), "Roll No:", font=self.font_normal, fill='black')
        if info.roll_number_style == "bubble_grid":
            # Draw bubble grid for roll number
            self._draw_roll_number_grid(draw, current_x + 60, current_y, info.roll_number_digits)
        else:
            # Draw text box
            box_x = current_x + 60
            box_w = 100
            draw.rectangle([box_x, current_y, box_x + box_w, current_y + 25],
                          outline='black', width=1)
            if roll_number:
                draw.text((box_x + 5, current_y + 5), roll_number,
                         font=self.font_normal, fill='black')

    def _draw_roll_number_grid(self, draw: ImageDraw.Draw, x: int, y: int, digits: int):
        """Draw bubble grid for roll number"""
        bubble_size = int(3 * self.dpi / 25.4)  # 3mm bubbles
        spacing = int(5 * self.dpi / 25.4)  # 5mm spacing

        for col in range(digits):
            # Draw column header (digit position)
            draw.text((x + col * spacing * 2, y - 15), str(col + 1),
                     font=self.font_small, fill='black', anchor='mt')

            for row in range(10):
                bubble_x = x + col * spacing * 2
                bubble_y = y + row * spacing

                # Draw bubble
                draw.ellipse([bubble_x, bubble_y, bubble_x + bubble_size, bubble_y + bubble_size],
                            outline='black', width=1)

                # Draw digit label
                draw.text((bubble_x - 10, bubble_y), str(row),
                         font=self.font_small, fill='black')

    def _draw_answer_section(self, draw: ImageDraw.Draw, section):
        """Draw answer section with bubbles"""
        x, y, w, h = section.position.to_pixels(self.dpi)

        # Section title
        if section.section_name:
            draw.text((x + w//2, y - 10), section.section_name,
                     font=self.font_normal, fill='black', anchor='mt')

        # Draw border
        draw.rectangle([x, y, x + w, y + h], outline='black', width=1)

        # Calculate questions per column
        total_questions = section.end_question - section.start_question + 1
        questions_per_col = total_questions // section.columns
        if total_questions % section.columns:
            questions_per_col += 1

        # Draw bubbles for each question
        bubble_config = section.bubble_config
        bubble_size = int(bubble_config.diameter * self.dpi / 25.4)
        h_spacing = int(bubble_config.spacing_horizontal * self.dpi / 25.4)
        v_spacing = int(bubble_config.spacing_vertical * self.dpi / 25.4)

        for col in range(section.columns):
            col_x = x + 10 + col * (w // section.columns)

            for row in range(questions_per_col):
                q_num = section.start_question + col * questions_per_col + row

                if q_num > section.end_question:
                    break

                row_y = y + 10 + row * v_spacing

                # Draw question number
                if section.show_question_numbers:
                    draw.text((col_x, row_y), f"{q_num}.",
                             font=self.font_small, fill='black')

                # Draw option bubbles
                for opt_idx, option in enumerate(bubble_config.options):
                    bubble_x = col_x + 25 + opt_idx * h_spacing
                    bubble_y = row_y

                    # Draw bubble based on style
                    if bubble_config.style == BubbleStyle.CIRCLE:
                        draw.ellipse([bubble_x, bubble_y,
                                    bubble_x + bubble_size, bubble_y + bubble_size],
                                   outline='black', width=1)
                    elif bubble_config.style == BubbleStyle.SQUARE:
                        draw.rectangle([bubble_x, bubble_y,
                                      bubble_x + bubble_size, bubble_y + bubble_size],
                                     outline='black', width=1)

                    # Draw option label
                    draw.text((bubble_x + bubble_size//2, bubble_y - 8), option,
                             font=self.font_small, fill='black', anchor='mt')

    def _draw_cutting_marks(self, draw: ImageDraw.Draw):
        """Draw cutting marks at corners"""
        mark_length = int(10 * self.dpi / 25.4)  # 10mm marks
        margin = int(5 * self.dpi / 25.4)  # 5mm from edge

        corners = [
            (margin, margin),  # Top-left
            (self.width_px - margin, margin),  # Top-right
            (margin, self.height_px - margin),  # Bottom-left
            (self.width_px - margin, self.height_px - margin)  # Bottom-right
        ]

        for x, y in corners:
            # Horizontal line
            if x < self.width_px // 2:
                draw.line([x, y, x + mark_length, y], fill='gray', width=1)
            else:
                draw.line([x - mark_length, y, x, y], fill='gray', width=1)

            # Vertical line
            if y < self.height_px // 2:
                draw.line([x, y, x, y + mark_length], fill='gray', width=1)
            else:
                draw.line([x, y - mark_length, x, y], fill='gray', width=1)

    def generate_pdf(self,
                     output_path: str,
                     num_sheets: int = 1,
                     student_list: Optional[List[Tuple[str, str]]] = None):
        """
        Generate PDF with multiple OMR sheets

        Args:
            output_path: Output PDF file path
            num_sheets: Number of sheets to generate
            student_list: Optional list of (name, roll_number) tuples
        """
        c = canvas.Canvas(output_path, pagesize=self.paper_size)

        for i in range(num_sheets):
            # Get student info if provided
            student_name = None
            roll_number = None
            if student_list and i < len(student_list):
                student_name, roll_number = student_list[i]

            # Generate sheet image
            img = self.generate_sheet(i + 1, student_name, roll_number)

            # Convert PIL Image to ReportLab ImageReader
            from reportlab.lib.utils import ImageReader
            img_reader = ImageReader(img)

            # Add to PDF
            c.drawImage(img_reader, 0, 0, width=self.paper_size[0], height=self.paper_size[1])

            # Add new page if not last sheet
            if i < num_sheets - 1:
                c.showPage()

        c.save()

    def generate_sample_filled(self, answers: List[str]) -> Image.Image:
        """
        Generate a sample filled OMR sheet for testing

        Args:
            answers: List of answers (A, B, C, D, or NULL)

        Returns:
            PIL Image with filled bubbles
        """
        img = self.generate_sheet()
        draw = ImageDraw.Draw(img)

        # Fill bubbles based on answers
        answer_idx = 0
        for section in self.template.answer_sections:
            x, y, w, h = section.position.to_pixels(self.dpi)

            bubble_config = section.bubble_config
            bubble_size = int(bubble_config.diameter * self.dpi / 25.4)
            h_spacing = int(bubble_config.spacing_horizontal * self.dpi / 25.4)
            v_spacing = int(bubble_config.spacing_vertical * self.dpi / 25.4)

            total_questions = section.end_question - section.start_question + 1
            questions_per_col = total_questions // section.columns
            if total_questions % section.columns:
                questions_per_col += 1

            for col in range(section.columns):
                col_x = x + 10 + col * (w // section.columns)

                for row in range(questions_per_col):
                    q_num = section.start_question + col * questions_per_col + row

                    if q_num > section.end_question:
                        break

                    if answer_idx < len(answers) and answers[answer_idx] != "NULL":
                        row_y = y + 10 + row * v_spacing
                        answer = answers[answer_idx]

                        # Find option index
                        if answer in bubble_config.options:
                            opt_idx = bubble_config.options.index(answer)
                            bubble_x = col_x + 25 + opt_idx * h_spacing
                            bubble_y = row_y

                            # Fill bubble
                            if bubble_config.style == BubbleStyle.CIRCLE:
                                draw.ellipse([bubble_x, bubble_y,
                                            bubble_x + bubble_size, bubble_y + bubble_size],
                                           fill='black')
                            elif bubble_config.style == BubbleStyle.SQUARE:
                                draw.rectangle([bubble_x, bubble_y,
                                              bubble_x + bubble_size, bubble_y + bubble_size],
                                             fill='black')

                    answer_idx += 1

        return img


def test_generator():
    """Test the OMR sheet generator"""
    from template_schema import create_default_template

    # Create a default template
    template = create_default_template()

    # Create generator
    generator = OMRSheetGenerator(template)

    # Generate a single sheet
    img = generator.generate_sheet(sheet_number=1)
    img.save("test_omr_sheet.png")
    print("Generated test_omr_sheet.png")

    # Generate PDF with 5 sheets
    generator.generate_pdf("test_omr_sheets.pdf", num_sheets=5)
    print("Generated test_omr_sheets.pdf with 5 sheets")

    # Generate filled sample
    test_answers = ['A', 'B', 'C', 'D'] * 25  # 100 answers
    filled_img = generator.generate_sample_filled(test_answers)
    filled_img.save("test_omr_filled.png")
    print("Generated test_omr_filled.png with sample answers")


if __name__ == "__main__":
    test_generator()