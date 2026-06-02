"""
ULTRA-ENHANCED Professional OMR Designer
With MAXIMUM customization options
All tools and features for complete control
"""
import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from reportlab.lib.pagesizes import A4, LETTER, LEGAL, A3
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
import json
from pathlib import Path
from PIL import Image
from app_settings import get_app_settings
from region_selector import RegionSelectorDialog
from config import RollNumberRowConfig, BubbleLabelStyle, QuestionBlockType, QuestionBlock
import tempfile


class EnhancedOMRConfig:
    """Ultra-enhanced configuration with all customization options"""

    def __init__(self):
        # ===== PAGE SETUP =====
        self.paper_size_name = "A4"
        self.paper_sizes = {
            "A4": A4,
            "Letter": LETTER,
            "Legal": LEGAL,
            "A3": A3
        }
        self.page_size = A4
        self.orientation = "portrait"

        # Margins
        self.margin_left = 5.0
        self.margin_right = 3.0
        self.margin_top = 25.0
        self.margin_bottom = 8.0

        # ===== HEADER =====
        self.institution_name = "ENTER YOUR INSTITUTE NAME"
        self.exam_title = ""  # Optional exam title
        self.exam_code = ""   # Optional exam code
        self.show_logo = False
        self.logo_path = ""

        # Header fields
        self.show_name_field = True
        self.show_section_field = True
        self.show_date_field = True
        self.show_roll_field = True
        self.show_invigilator_field = True
        self.show_subject_field = False
        self.show_time_field = False

        # ===== ROLL NUMBER GRID =====
        self.roll_grid_rows = 6
        self.roll_grid_cols = 10
        self.roll_bubble_size = 2.5
        self.roll_bubble_spacing_h = 4.0  # Horizontal spacing between roll bubbles
        self.roll_bubble_spacing_v = 5.0  # Vertical spacing between roll bubble rows
        self.roll_grid_label = "Roll Number"
        self.roll_grid_position_x = 5.0  # X position from left margin (mm)
        self.roll_grid_position_y = 25.0  # Y position from header top (mm)

        # ===== ADVANCED ROLL NUMBER CONFIGURATION (Industrial Grade) =====
        self.enable_custom_roll_grid = False  # Use custom row configs
        self.roll_row_configs = []  # List of RollNumberRowConfig objects
        from config import BubbleLabelStyle
        self.roll_label_style = BubbleLabelStyle()  # Roll number label styling
        self.answer_label_style = BubbleLabelStyle()  # Answer label styling

        # ===== OCR BOXES (for handwriting) =====
        self.enable_ocr_boxes = False  # Enable OCR name and roll boxes

        # Name box
        self.name_box_label = "Name:"
        self.name_box_x = 70.0  # X position from left margin (mm)
        self.name_box_y = 25.0  # Y position from header top (mm)
        self.name_box_width = 90.0  # Width in mm
        self.name_box_height = 8.0  # Height in mm

        # Roll number OCR box (handwritten, separate from bubble grid)
        self.roll_ocr_box_label = "Roll No:"
        self.roll_ocr_box_x = 70.0  # X position from left margin (mm)
        self.roll_ocr_box_y = 35.0  # Y position from header top (mm)
        self.roll_ocr_box_width = 40.0  # Width in mm
        self.roll_ocr_box_height = 8.0  # Height in mm

        # ===== QUESTIONS =====
        self.total_questions = 160
        self.questions_per_column = 40
        self.num_columns = 4
        self.options_per_question = 4

        # Question numbering
        self.question_number_style = "numeric"  # numeric, alpha, roman
        self.start_question_number = 1

        # Question positioning and layout
        self.questions_start_y = 55.0  # mm from top after header
        self.column_spacing = 0.0  # Additional spacing between columns (mm)
        self.question_row_gap = 0.0  # Additional gap between question rows (mm)
        self.question_number_to_bubble_gap = 6.0  # Distance from question number to first bubble (mm)
        self.questions_area_left_margin = 0.0  # Additional left margin for questions area (mm)
        self.questions_area_right_margin = 0.0  # Additional right margin for questions area (mm)
        self.questions_area_top_offset = 0.0  # Additional top offset for questions (mm)
        self.questions_area_bottom_margin = 0.0  # Bottom margin for questions area (mm)

        # Section divisions
        self.show_sections = False
        self.section_names = []  # e.g. ["Physics", "Chemistry", "Maths"]
        self.section_questions = []  # e.g. [40, 40, 80]
        self.section_colors = []  # e.g. ["#FF8C00", "#00C853", "#0096FF"]

        # ===== ADVANCED QUESTION BLOCKS (Phase 2) =====
        self.enable_advanced_blocks = False  # Enable advanced question types
        self.question_blocks = []  # List of QuestionBlock objects

        # ===== BUBBLE SETTINGS =====
        self.answer_bubble_radius = 2.5
        self.bubble_spacing_h = 6.0
        self.bubble_spacing_v = 5.5
        self.bubble_line_width = 0.8
        self.bubble_style = "circled"  # circled, plain, square, diamond

        # Bubble fill options
        self.show_sample_filled = False  # Show one filled bubble as example

        # ===== FONTS =====
        self.font_family = "Helvetica"  # Helvetica, Times, Courier
        self.font_bold = True
        self.font_title = 16
        self.font_header = 14
        self.font_normal = 10
        self.font_small = 8
        self.font_tiny = 7

        # ===== COLORS =====
        self.border_color = "#000000"  # Black
        self.text_color = "#000000"    # Black
        self.bubble_color = "#000000"  # Black
        self.section_color_enabled = False

        # ===== VISUAL STYLE =====
        self.border_width = 2.0
        self.header_border_width = 1.5
        self.show_grid_lines = False
        self.grid_line_width = 0.3
        self.grid_line_color = "#CCCCCC"

        # ===== INSTRUCTIONS =====
        self.show_instructions = False
        self.instructions_text = "Use HB pencil only. Fill bubbles completely. No marks outside bubbles."
        self.instructions_position = "top"  # top, bottom, side

        # ===== FOOTER =====
        self.show_footer = True
        self.footer_text = ""  # Custom footer
        self.show_sheet_number = True
        self.show_barcode = False
        self.barcode_prefix = "OMR"

        # ===== ADVANCED =====
        self.show_timing_marks = False  # For automatic sheet detection
        self.show_alignment_marks = False  # Corner marks for alignment
        self.watermark_text = ""  # Optional watermark
        self.duplicate_protection = False  # Add unique sheet ID

        # Answer key support
        self.is_answer_key = False  # Generate answer key mode
        self.answer_key_values = []  # Filled bubbles for answer key

        # Visual Region Configurator coordinates
        self.detection_coordinates = {}  # Stores {roll_grid: {x, y, width, height, ...}, name_ocr: {...}, roll_ocr: {...}}

    def to_dict(self):
        """Convert to dictionary for saving"""
        return {
            # Page
            'paper_size_name': self.paper_size_name,
            'orientation': self.orientation,
            'margin_left': self.margin_left,
            'margin_right': self.margin_right,
            'margin_top': self.margin_top,
            'margin_bottom': self.margin_bottom,

            # Header
            'institution_name': self.institution_name,
            'exam_title': self.exam_title,
            'exam_code': self.exam_code,
            'show_logo': self.show_logo,
            'logo_path': self.logo_path,
            'show_name_field': self.show_name_field,
            'show_section_field': self.show_section_field,
            'show_date_field': self.show_date_field,
            'show_roll_field': self.show_roll_field,
            'show_invigilator_field': self.show_invigilator_field,
            'show_subject_field': self.show_subject_field,
            'show_time_field': self.show_time_field,

            # Roll grid
            'roll_grid_rows': self.roll_grid_rows,
            'roll_grid_cols': self.roll_grid_cols,
            'roll_bubble_size': self.roll_bubble_size,
            'roll_bubble_spacing_h': self.roll_bubble_spacing_h,
            'roll_bubble_spacing_v': self.roll_bubble_spacing_v,
            'roll_grid_label': self.roll_grid_label,
            'roll_grid_position_x': self.roll_grid_position_x,
            'roll_grid_position_y': self.roll_grid_position_y,

            # Advanced Roll Configuration (NEW)
            'enable_custom_roll_grid': self.enable_custom_roll_grid,
            'roll_row_configs': [cfg.to_dict() for cfg in self.roll_row_configs] if self.roll_row_configs else [],
            'roll_label_style': self.roll_label_style.to_dict(),
            'answer_label_style': self.answer_label_style.to_dict(),

            # OCR Boxes
            'enable_ocr_boxes': self.enable_ocr_boxes,
            'name_box_label': self.name_box_label,
            'name_box_x': self.name_box_x,
            'name_box_y': self.name_box_y,
            'name_box_width': self.name_box_width,
            'name_box_height': self.name_box_height,
            'roll_ocr_box_label': self.roll_ocr_box_label,
            'roll_ocr_box_x': self.roll_ocr_box_x,
            'roll_ocr_box_y': self.roll_ocr_box_y,
            'roll_ocr_box_width': self.roll_ocr_box_width,
            'roll_ocr_box_height': self.roll_ocr_box_height,

            # Questions
            'total_questions': self.total_questions,
            'questions_per_column': self.questions_per_column,
            'num_columns': self.num_columns,
            'options_per_question': self.options_per_question,
            'question_number_style': self.question_number_style,
            'start_question_number': self.start_question_number,
            'questions_start_y': self.questions_start_y,
            'column_spacing': self.column_spacing,
            'question_row_gap': self.question_row_gap,
            'question_number_to_bubble_gap': self.question_number_to_bubble_gap,
            'questions_area_left_margin': self.questions_area_left_margin,
            'questions_area_right_margin': self.questions_area_right_margin,
            'questions_area_top_offset': self.questions_area_top_offset,
            'questions_area_bottom_margin': self.questions_area_bottom_margin,

            # Sections
            'show_sections': self.show_sections,
            'section_names': self.section_names,
            'section_questions': self.section_questions,
            'section_colors': self.section_colors,

            # Bubbles
            'answer_bubble_radius': self.answer_bubble_radius,
            'bubble_spacing_h': self.bubble_spacing_h,
            'bubble_spacing_v': self.bubble_spacing_v,
            'bubble_line_width': self.bubble_line_width,
            'bubble_style': self.bubble_style,
            'show_sample_filled': self.show_sample_filled,

            # Fonts
            'font_family': self.font_family,
            'font_bold': self.font_bold,
            'font_title': self.font_title,
            'font_header': self.font_header,
            'font_normal': self.font_normal,
            'font_small': self.font_small,
            'font_tiny': self.font_tiny,

            # Colors
            'border_color': self.border_color,
            'text_color': self.text_color,
            'bubble_color': self.bubble_color,
            'section_color_enabled': self.section_color_enabled,

            # Visual
            'border_width': self.border_width,
            'header_border_width': self.header_border_width,
            'show_grid_lines': self.show_grid_lines,
            'grid_line_width': self.grid_line_width,
            'grid_line_color': self.grid_line_color,

            # Instructions
            'show_instructions': self.show_instructions,
            'instructions_text': self.instructions_text,
            'instructions_position': self.instructions_position,

            # Footer
            'show_footer': self.show_footer,
            'footer_text': self.footer_text,
            'show_sheet_number': self.show_sheet_number,
            'show_barcode': self.show_barcode,
            'barcode_prefix': self.barcode_prefix,

            # Advanced
            'show_timing_marks': self.show_timing_marks,
            'show_alignment_marks': self.show_alignment_marks,
            'watermark_text': self.watermark_text,
            'duplicate_protection': self.duplicate_protection,
            'is_answer_key': self.is_answer_key,
            'answer_key_values': self.answer_key_values,

            # Detection coordinates (for scanner)
            'detection_coordinates': getattr(self, 'detection_coordinates', {})
        }

    @classmethod
    def from_dict(cls, data):
        """Load from dictionary"""
        from config import RollNumberRowConfig, BubbleLabelStyle
        config = cls()

        # Handle special fields that need object reconstruction
        special_fields = {'roll_row_configs', 'roll_label_style', 'answer_label_style'}

        for key, value in data.items():
            if hasattr(config, key):
                if key == 'roll_row_configs':
                    # Reconstruct RollNumberRowConfig objects
                    config.roll_row_configs = [
                        RollNumberRowConfig.from_dict(cfg) for cfg in (value or [])
                    ]
                elif key == 'roll_label_style':
                    # Reconstruct BubbleLabelStyle object
                    config.roll_label_style = BubbleLabelStyle.from_dict(value or {})
                elif key == 'answer_label_style':
                    # Reconstruct BubbleLabelStyle object
                    config.answer_label_style = BubbleLabelStyle.from_dict(value or {})
                else:
                    setattr(config, key, value)

        # Restore page size object
        if 'paper_size_name' in data:
            config.page_size = config.paper_sizes.get(data['paper_size_name'], A4)

        return config

    def save(self, filename):
        """Save to file"""
        with open(filename, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, filename):
        """Load from file"""
        with open(filename, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)


class UltraOMRGenerator:
    """Ultra-enhanced OMR generator with all features"""

    def __init__(self, config: EnhancedOMRConfig):
        self.config = config
        self.page_width, self.page_height = config.page_size

    def draw_bubble(self, c, x, y, label="", filled=False, bubble_size=None, style=None, label_style=None):
        """Draw bubble with specified style and optional custom label styling"""
        if bubble_size is None:
            bubble_size = self.config.answer_bubble_radius
        if style is None:
            style = self.config.bubble_style

        # Set colors
        c.setStrokeColor(HexColor(self.config.bubble_color))
        c.setLineWidth(self.config.bubble_line_width)

        # Draw based on style
        if style == "circled":
            c.circle(x, y, bubble_size * mm, stroke=1, fill=1 if filled else 0)
        elif style == "square":
            size = bubble_size * mm * 1.5
            c.rect(x - size/2, y - size/2, size, size, stroke=1, fill=1 if filled else 0)
        elif style == "diamond":
            size = bubble_size * mm * 1.5
            points = [
                (x, y + size/2),
                (x + size/2, y),
                (x, y - size/2),
                (x - size/2, y)
            ]
            path = c.beginPath()
            path.moveTo(*points[0])
            for pt in points[1:]:
                path.lineTo(*pt)
            path.close()
            c.drawPath(path, stroke=1, fill=1 if filled else 0)
        else:  # plain
            c.circle(x, y, bubble_size * mm, stroke=1, fill=1 if filled else 0)

        # Draw label if provided
        if label:
            # Use custom label style if provided, otherwise use defaults
            if label_style:
                # Get font weight suffix
                weight_suffix = ''
                if label_style.font_weight.lower() == 'bold':
                    weight_suffix = '-Bold'
                elif label_style.font_weight.lower() == 'light':
                    weight_suffix = '-Light' if self.config.font_family != 'Helvetica' else ''

                font_name = f"{self.config.font_family}{weight_suffix}"
                font_size = label_style.font_size

                # Set color with opacity (convert to RGB with alpha)
                try:
                    color = HexColor(label_style.color)
                    # ReportLab doesn't directly support alpha in setFillColor, so we approximate
                    # by blending with white background based on opacity
                    if label_style.opacity < 1.0:
                        # Blend with white
                        r = color.red + (1 - color.red) * (1 - label_style.opacity)
                        g = color.green + (1 - color.green) * (1 - label_style.opacity)
                        b = color.blue + (1 - color.blue) * (1 - label_style.opacity)
                        c.setFillColorRGB(r, g, b)
                    else:
                        c.setFillColor(color)
                except:
                    c.setFillColor(HexColor(self.config.text_color))

                c.setFont(font_name, font_size)
                text_width = c.stringWidth(label, font_name, font_size)

                # Position label based on style
                if label_style.position == "center":
                    label_y = y - font_size / 3  # Center vertically
                elif label_style.position == "above":
                    label_y = y + bubble_size * mm + 1
                else:  # "below" (default)
                    label_y = y - 2.5
            else:
                # Default label styling
                font_name = f"{self.config.font_family}{'-Bold' if self.config.font_bold else ''}"
                c.setFont(font_name, self.config.font_small)
                c.setFillColor(HexColor(self.config.text_color))
                text_width = c.stringWidth(label, font_name, self.config.font_small)
                label_y = y - 2.5

            c.drawString(x - text_width/2, label_y, label)

    def draw_logo(self, c, x, y, width, height):
        """Draw logo if configured"""
        if self.config.show_logo and self.config.logo_path and Path(self.config.logo_path).exists():
            try:
                img = Image.open(self.config.logo_path)
                img_reader = ImageReader(img)
                c.drawImage(img_reader, x, y, width=width*mm, height=height*mm, preserveAspectRatio=True)
            except:
                pass

    def draw_header(self, c):
        """Draw ultra-enhanced header"""
        header_height = 45 * mm
        header_y = self.page_height - self.config.margin_top * mm

        # Main header border
        c.setStrokeColor(HexColor(self.config.border_color))
        c.setLineWidth(self.config.header_border_width)
        c.rect(self.config.margin_left * mm, header_y - header_height,
               self.page_width - (self.config.margin_left + self.config.margin_right) * mm,
               header_height, stroke=1, fill=0)

        # Logo (if enabled)
        if self.config.show_logo:
            self.draw_logo(c, self.config.margin_left * mm + 5 * mm, header_y - 20 * mm, 15, 15)

        # Institution name
        font_name = f"{self.config.font_family}{'-Bold' if self.config.font_bold else ''}"
        c.setFont(font_name, self.config.font_title)
        c.setFillColor(HexColor(self.config.text_color))
        inst_width = c.stringWidth(self.config.institution_name, font_name, self.config.font_title)
        c.drawString((self.page_width - inst_width) / 2, header_y - 10 * mm, self.config.institution_name)

        # Exam title (if provided)
        if self.config.exam_title:
            c.setFont(font_name, self.config.font_header)
            title_width = c.stringWidth(self.config.exam_title, font_name, self.config.font_header)
            c.drawString((self.page_width - title_width) / 2, header_y - 16 * mm, self.config.exam_title)

        # Exam code (if provided)
        if self.config.exam_code:
            c.setFont(font_name, self.config.font_normal)
            c.drawString(self.page_width - 50 * mm, header_y - 5 * mm, f"Code: {self.config.exam_code}")

        # Roll number grid (with custom row configs support)
        roll_x = self.config.margin_left * mm + self.config.roll_grid_position_x * mm
        roll_y = header_y - self.config.roll_grid_position_y * mm

        # Roll grid label
        c.setFont(font_name, self.config.font_small)
        c.drawString(roll_x, roll_y + 5 * mm, self.config.roll_grid_label)

        # Use custom row configs if enabled, otherwise use legacy grid
        if self.config.enable_custom_roll_grid and self.config.roll_row_configs:
            # Advanced custom roll number grid with per-row character sets
            for row_config in self.config.roll_row_configs:
                row_idx = row_config.row_index
                character_set = row_config.character_set
                num_cols = row_config.num_columns

                # Note: Row labels (Prefix, Digit 1, etc.) are NOT drawn on the sheet
                # They are only for designer reference, not for printing
                # if row_config.label:
                #     c.setFont(font_name, self.config.font_tiny)
                #     c.drawString(roll_x - 12 * mm, roll_y - row_idx * self.config.roll_bubble_spacing_v * mm + 1 * mm, row_config.label)

                # Draw bubbles for this row with custom character set
                for col_idx in range(num_cols):
                    if col_idx < len(character_set):
                        char = character_set[col_idx]
                        x = roll_x + col_idx * self.config.roll_bubble_spacing_h * mm
                        y = roll_y - row_idx * self.config.roll_bubble_spacing_v * mm
                        self.draw_bubble(c, x, y, char,
                                       bubble_size=self.config.roll_bubble_size,
                                       label_style=self.config.roll_label_style)
        else:
            # Legacy mode: Standard numeric grid (0-9)
            for row in range(self.config.roll_grid_rows):
                for col in range(self.config.roll_grid_cols):
                    x = roll_x + col * self.config.roll_bubble_spacing_h * mm
                    y = roll_y - row * self.config.roll_bubble_spacing_v * mm
                    self.draw_bubble(c, x, y, str(col),
                                   bubble_size=self.config.roll_bubble_size,
                                   label_style=self.config.roll_label_style)

        # OCR Boxes (for handwriting)
        if self.config.enable_ocr_boxes:
            c.setStrokeColor(colors.black)
            c.setLineWidth(0.5)
            c.setFont(font_name, self.config.font_small)

            # Name box
            name_box_x = self.config.margin_left * mm + self.config.name_box_x * mm
            name_box_y = header_y - self.config.name_box_y * mm
            name_box_width = self.config.name_box_width * mm
            name_box_height = self.config.name_box_height * mm

            c.drawString(name_box_x - 12 * mm, name_box_y + 2 * mm, self.config.name_box_label)
            c.rect(name_box_x, name_box_y, name_box_width, name_box_height)

            # Roll OCR box (for handwritten roll number)
            roll_ocr_x = self.config.margin_left * mm + self.config.roll_ocr_box_x * mm
            roll_ocr_y = header_y - self.config.roll_ocr_box_y * mm
            roll_ocr_width = self.config.roll_ocr_box_width * mm
            roll_ocr_height = self.config.roll_ocr_box_height * mm

            c.drawString(roll_ocr_x - 14 * mm, roll_ocr_y + 2 * mm, self.config.roll_ocr_box_label)
            c.rect(roll_ocr_x, roll_ocr_y, roll_ocr_width, roll_ocr_height)

        # Info fields
        field_y = header_y - 22 * mm
        field_x = self.config.margin_left * mm + 70 * mm

        c.setFont(font_name, self.config.font_normal)

        current_y = field_y

        # First row: Name, Section
        if self.config.show_name_field:
            c.drawString(field_x, current_y, "Name:")
            c.line(field_x + 15 * mm, current_y - 1, field_x + 70 * mm, current_y - 1)

        if self.config.show_section_field:
            c.drawString(field_x + 75 * mm, current_y, "Section:")
            c.line(field_x + 95 * mm, current_y - 1, field_x + 115 * mm, current_y - 1)

        current_y -= 7 * mm

        # Second row: Roll No, Subject
        if self.config.show_roll_field:
            c.drawString(field_x, current_y, "Roll No:")
            c.line(field_x + 18 * mm, current_y - 1, field_x + 55 * mm, current_y - 1)

        if self.config.show_subject_field:
            c.drawString(field_x + 60 * mm, current_y, "Subject:")
            c.line(field_x + 78 * mm, current_y - 1, field_x + 115 * mm, current_y - 1)

        current_y -= 7 * mm

        # Third row: Date, Time
        if self.config.show_date_field:
            c.drawString(field_x, current_y, "Date: ___/___/____")

        if self.config.show_time_field:
            c.drawString(field_x + 55 * mm, current_y, "Time: ___:___ to ___:___")

        current_y -= 7 * mm

        # Fourth row: Invigilator
        if self.config.show_invigilator_field:
            c.drawString(field_x, current_y, "Invigilator Signature:")
            c.line(field_x + 42 * mm, current_y - 1, field_x + 95 * mm, current_y - 1)

    def draw_instructions(self, c):
        """Draw instructions if enabled"""
        if not self.config.show_instructions:
            return

        font_name = f"{self.config.font_family}{'-Bold' if self.config.font_bold else ''}"
        c.setFont(font_name, self.config.font_tiny)
        c.setFillColor(HexColor(self.config.text_color))

        if self.config.instructions_position == "top":
            y = self.page_height - self.config.margin_top * mm - 47 * mm
            x = self.config.margin_left * mm + 5 * mm
            c.drawString(x, y, f"Instructions: {self.config.instructions_text}")
        elif self.config.instructions_position == "bottom":
            y = self.config.margin_bottom * mm + 5 * mm
            x = self.config.margin_left * mm + 5 * mm
            c.drawString(x, y, f"Instructions: {self.config.instructions_text}")

    def draw_questions(self, c, start_q, end_q, col_index):
        """Draw questions column with all enhancements"""
        # Calculate content width with additional margins
        content_width = self.page_width - (self.config.margin_left + self.config.margin_right +
                                           self.config.questions_area_left_margin + self.config.questions_area_right_margin) * mm

        # Calculate column width with additional spacing
        base_col_width = content_width / self.config.num_columns

        # Add spacing between columns (but not after the last column)
        col_x = (self.config.margin_left + self.config.questions_area_left_margin) * mm + \
                (col_index * (base_col_width + self.config.column_spacing * mm))
        col_width = base_col_width

        # Use customizable start position with additional offsets
        start_y = self.page_height - self.config.margin_top * mm - \
                  (self.config.questions_start_y + self.config.questions_area_top_offset) * mm

        # Section header if enabled
        if self.config.show_sections and len(self.config.section_names) > col_index:
            font_name = f"{self.config.font_family}{'-Bold' if self.config.font_bold else ''}"
            c.setFont(font_name, self.config.font_normal)
            if self.config.section_color_enabled and len(self.config.section_colors) > col_index:
                c.setFillColor(HexColor(self.config.section_colors[col_index]))
            c.drawString(col_x + 2 * mm, start_y + 3 * mm, self.config.section_names[col_index])
            c.setFillColor(HexColor(self.config.text_color))

        current_y = start_y
        options = ['a', 'b', 'c', 'd', 'e', 'f'][:self.config.options_per_question]

        font_name = f"{self.config.font_family}{'-Bold' if self.config.font_bold else ''}"

        for q_num in range(start_q, min(end_q + 1, self.config.total_questions + 1)):
            # Question number
            c.setFont(font_name, self.config.font_small)
            c.setFillColor(HexColor(self.config.text_color))
            c.drawString(col_x + 2 * mm, current_y, f"{q_num}.")

            # Bubbles - use customizable gap between number and bubbles
            bubble_x_start = col_x + 2 * mm + self.config.question_number_to_bubble_gap * mm
            for i, option in enumerate(options):
                bubble_x = bubble_x_start + (i * self.config.bubble_spacing_h * mm)

                # Check if this is answer key mode
                filled = False
                if self.config.is_answer_key and len(self.config.answer_key_values) >= q_num:
                    filled = (self.config.answer_key_values[q_num - 1] == i)
                elif self.config.show_sample_filled and i == 0 and q_num == start_q:
                    filled = True

                # Use custom answer label style
                self.draw_bubble(c, bubble_x, current_y + 1.5, option, filled=filled,
                               label_style=self.config.answer_label_style)

            # Move to next row with additional gap if configured
            current_y -= (self.config.bubble_spacing_v + self.config.question_row_gap) * mm

            # Draw grid line if enabled
            if self.config.show_grid_lines:
                c.setStrokeColor(HexColor(self.config.grid_line_color))
                c.setLineWidth(self.config.grid_line_width)
                c.line(col_x, current_y + (self.config.bubble_spacing_v + self.config.question_row_gap) * mm / 2,
                      col_x + col_width, current_y + (self.config.bubble_spacing_v + self.config.question_row_gap) * mm / 2)

    def draw_footer(self, c, sheet_num):
        """Draw footer with enhancements"""
        if not self.config.show_footer:
            return

        font_name = f"{self.config.font_family}{'-Bold' if self.config.font_bold else ''}"
        c.setFont(font_name, self.config.font_tiny)
        c.setFillColor(HexColor(self.config.text_color))

        footer_y = self.config.margin_bottom * mm - 3 * mm

        # Custom footer text
        if self.config.footer_text:
            c.drawString(self.config.margin_left * mm, footer_y, self.config.footer_text)

        # Sheet number
        if self.config.show_sheet_number:
            text = f"Sheet #{sheet_num + 1}"
            c.drawString(self.page_width / 2 - 10 * mm, footer_y, text)

        # Barcode placeholder
        if self.config.show_barcode:
            barcode_text = f"{self.config.barcode_prefix}{sheet_num + 1:04d}"
            c.drawString(self.page_width - 40 * mm, footer_y, barcode_text)

    def draw_alignment_marks(self, c):
        """Draw corner alignment marks"""
        if not self.config.show_alignment_marks:
            return

        mark_size = 5 * mm
        c.setStrokeColor(HexColor(self.config.border_color))
        c.setLineWidth(1)

        # Top-left
        c.line(0, self.page_height - mark_size, mark_size, self.page_height - mark_size)
        c.line(mark_size, self.page_height, mark_size, self.page_height - mark_size)

        # Top-right
        c.line(self.page_width - mark_size, self.page_height - mark_size, self.page_width, self.page_height - mark_size)
        c.line(self.page_width - mark_size, self.page_height, self.page_width - mark_size, self.page_height - mark_size)

        # Bottom-left
        c.line(0, mark_size, mark_size, mark_size)
        c.line(mark_size, 0, mark_size, mark_size)

        # Bottom-right
        c.line(self.page_width - mark_size, mark_size, self.page_width, mark_size)
        c.line(self.page_width - mark_size, 0, self.page_width - mark_size, mark_size)

    def generate_pdf(self, filename, num_sheets=1):
        """Generate ultra-enhanced PDF"""
        c = canvas.Canvas(filename, pagesize=self.config.page_size)

        for sheet_num in range(num_sheets):
            # Alignment marks
            self.draw_alignment_marks(c)

            # Main border
            c.setStrokeColor(HexColor(self.config.border_color))
            c.setLineWidth(self.config.border_width)
            c.rect(self.config.margin_left * mm,
                  self.config.margin_bottom * mm,
                  self.page_width - (self.config.margin_left + self.config.margin_right) * mm,
                  self.page_height - (self.config.margin_top + self.config.margin_bottom) * mm,
                  stroke=1, fill=0)

            # Watermark
            if self.config.watermark_text:
                c.saveState()
                c.setFont(f"{self.config.font_family}", 40)
                c.setFillColorRGB(0.9, 0.9, 0.9)
                c.translate(self.page_width / 2, self.page_height / 2)
                c.rotate(45)
                c.drawCentredString(0, 0, self.config.watermark_text)
                c.restoreState()

            # Header
            self.draw_header(c)

            # Instructions
            self.draw_instructions(c)

            # Questions
            q_per_col = self.config.questions_per_column
            for col in range(self.config.num_columns):
                start_q = col * q_per_col + 1
                end_q = (col + 1) * q_per_col
                self.draw_questions(c, start_q, end_q, col)

            # Footer
            self.draw_footer(c, sheet_num)

            # Unique sheet ID (if enabled)
            if self.config.duplicate_protection:
                import hashlib
                sheet_id = hashlib.md5(f"{filename}{sheet_num}".encode()).hexdigest()[:8]
                c.setFont(f"{self.config.font_family}", 6)
                c.setFillColorRGB(0.8, 0.8, 0.8)
                c.drawString(self.page_width - 25 * mm, 2 * mm, sheet_id.upper())

            if sheet_num < num_sheets - 1:
                c.showPage()

        c.save()
        print(f"Generated: {filename} ({num_sheets} sheet{'s' if num_sheets > 1 else ''})")


class LabelStyleDialog(QDialog):
    """Dialog to customize bubble label styling (intensity, color, font, position)"""

    def __init__(self, label_style: BubbleLabelStyle, title="Customize Label Style", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(500, 400)
        self.label_style = label_style

        layout = QVBoxLayout()

        # Color selection
        color_group = QGroupBox("Label Color")
        color_layout = QHBoxLayout()
        self.color_button = QPushButton("Choose Color")
        self.color_button.setStyleSheet(f"background-color: {self.label_style.color}; color: white;")
        self.color_button.clicked.connect(self._choose_color)
        self.color_label = QLabel(f"Current: {self.label_style.color}")
        color_layout.addWidget(self.color_button)
        color_layout.addWidget(self.color_label)
        color_layout.addStretch()
        color_group.setLayout(color_layout)
        layout.addWidget(color_group)

        # Opacity slider
        opacity_group = QGroupBox("Label Opacity / Intensity")
        opacity_layout = QVBoxLayout()
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setMinimum(0)
        self.opacity_slider.setMaximum(100)
        self.opacity_slider.setValue(int(self.label_style.opacity * 100))
        self.opacity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.opacity_slider.setTickInterval(10)
        self.opacity_slider.valueChanged.connect(self._update_opacity_label)
        self.opacity_label = QLabel(f"Opacity: {int(self.label_style.opacity * 100)}%")
        opacity_layout.addWidget(self.opacity_label)
        opacity_layout.addWidget(self.opacity_slider)
        opacity_group.setLayout(opacity_layout)
        layout.addWidget(opacity_group)

        # Font size
        font_size_group = QGroupBox("Font Size")
        font_size_layout = QHBoxLayout()
        self.font_size_spin = QDoubleSpinBox()
        self.font_size_spin.setMinimum(4.0)
        self.font_size_spin.setMaximum(20.0)
        self.font_size_spin.setValue(self.label_style.font_size)
        self.font_size_spin.setSuffix(" pt")
        font_size_layout.addWidget(QLabel("Size:"))
        font_size_layout.addWidget(self.font_size_spin)
        font_size_layout.addStretch()
        font_size_group.setLayout(font_size_layout)
        layout.addWidget(font_size_group)

        # Font weight
        weight_group = QGroupBox("Font Weight")
        weight_layout = QHBoxLayout()
        self.weight_combo = QComboBox()
        self.weight_combo.addItems(["normal", "bold", "light"])
        self.weight_combo.setCurrentText(self.label_style.font_weight)
        weight_layout.addWidget(QLabel("Weight:"))
        weight_layout.addWidget(self.weight_combo)
        weight_layout.addStretch()
        weight_group.setLayout(weight_layout)
        layout.addWidget(weight_group)

        # Label position
        position_group = QGroupBox("Label Position")
        position_layout = QHBoxLayout()
        self.position_combo = QComboBox()
        self.position_combo.addItems(["below", "center", "above"])
        self.position_combo.setCurrentText(self.label_style.position)
        position_layout.addWidget(QLabel("Position:"))
        position_layout.addWidget(self.position_combo)
        position_layout.addStretch()
        position_group.setLayout(position_layout)
        layout.addWidget(position_group)

        # Preview
        preview_group = QGroupBox("Preview")
        preview_layout = QVBoxLayout()
        self.preview_label = QLabel("Preview: A B C D / 0 1 2 3")
        self.preview_label.setFont(QFont("Arial", 12))
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._update_preview()
        preview_layout.addWidget(self.preview_label)
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        reset_btn = QPushButton("Reset to Default")
        reset_btn.clicked.connect(self._reset_to_default)
        button_layout.addWidget(reset_btn)
        button_layout.addStretch()
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Connect signals for live preview
        self.opacity_slider.valueChanged.connect(self._update_preview)
        self.font_size_spin.valueChanged.connect(self._update_preview)
        self.weight_combo.currentTextChanged.connect(self._update_preview)
        self.position_combo.currentTextChanged.connect(self._update_preview)

    def _choose_color(self):
        color = QColorDialog.getColor(QColor(self.label_style.color), self, "Choose Label Color")
        if color.isValid():
            self.label_style.color = color.name()
            self.color_button.setStyleSheet(f"background-color: {color.name()}; color: white;")
            self.color_label.setText(f"Current: {color.name()}")
            self._update_preview()

    def _update_opacity_label(self):
        opacity = self.opacity_slider.value()
        self.opacity_label.setText(f"Opacity: {opacity}%")

    def _update_preview(self):
        opacity = self.opacity_slider.value()
        font_size = int(self.font_size_spin.value())
        color = QColor(self.label_style.color)

        # Apply opacity to color
        color.setAlpha(int(opacity * 2.55))

        # Update preview label
        font = QFont("Arial", font_size)
        if self.weight_combo.currentText() == "bold":
            font.setBold(True)
        elif self.weight_combo.currentText() == "light":
            font.setWeight(QFont.Weight.Light)

        self.preview_label.setFont(font)
        palette = self.preview_label.palette()
        palette.setColor(self.preview_label.foregroundRole(), color)
        self.preview_label.setPalette(palette)

    def _reset_to_default(self):
        self.label_style.color = "#000000"
        self.label_style.opacity = 1.0
        self.label_style.font_size = 8.0
        self.label_style.font_weight = "normal"
        self.label_style.position = "below"

        # Update UI
        self.color_button.setStyleSheet(f"background-color: {self.label_style.color}; color: white;")
        self.color_label.setText(f"Current: {self.label_style.color}")
        self.opacity_slider.setValue(100)
        self.font_size_spin.setValue(8.0)
        self.weight_combo.setCurrentText("normal")
        self.position_combo.setCurrentText("below")
        self._update_preview()

    def get_style(self) -> BubbleLabelStyle:
        """Return the configured style"""
        self.label_style.opacity = self.opacity_slider.value() / 100.0
        self.label_style.font_size = self.font_size_spin.value()
        self.label_style.font_weight = self.weight_combo.currentText()
        self.label_style.position = self.position_combo.currentText()
        return self.label_style


class RollNumberGridDialog(QDialog):
    """Advanced dialog to configure custom roll number grid with per-row character sets"""

    def __init__(self, config: EnhancedOMRConfig, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Advanced Roll Number Grid Configuration")
        self.setMinimumSize(1200, 700)
        self.config = config

        main_layout = QHBoxLayout()

        # Left panel - Configuration
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Enable custom grid checkbox - MADE MORE VISIBLE
        self.enable_custom_check = QCheckBox("✓ Enable Custom Roll Number Grid")
        self.enable_custom_check.setChecked(self.config.enable_custom_roll_grid)
        self.enable_custom_check.setStyleSheet("""
            QCheckBox {
                font-size: 12pt;
                font-weight: bold;
                color: #0D6EFD;
                padding: 8px;
                background: #E7F3FF;
                border: 2px solid #0D6EFD;
                border-radius: 5px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
            }
        """)
        self.enable_custom_check.stateChanged.connect(self._toggle_custom_grid)
        left_layout.addWidget(self.enable_custom_check)

        # Table for row configurations
        table_group = QGroupBox("Row Configurations - Click cells to edit directly")
        table_layout = QVBoxLayout()

        # Create scrollable table - SIMPLIFIED
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Row #", "Character Set (Click to edit)", "Count", "Description (Optional - NOT printed)"])

        # Fixed size for scrolling
        self.table.setFixedHeight(400)

        # Enable scrolling
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)

        # Set column widths
        self.table.setColumnWidth(0, 60)
        self.table.setColumnWidth(1, 250)
        self.table.setColumnWidth(2, 60)
        self.table.setColumnWidth(3, 200)

        # IMPORTANT: Set edit triggers for ALL methods
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.DoubleClicked |
            QTableWidget.EditTrigger.SelectedClicked |
            QTableWidget.EditTrigger.EditKeyPressed |
            QTableWidget.EditTrigger.AnyKeyPressed
        )

        # Allow cell selection (not row selection)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectItems)

        # Connect cell changed event
        self.table.cellChanged.connect(self._on_cell_changed)

        table_layout.addWidget(self.table)

        # Quick Set Buttons (for easy character set selection)
        quick_set_layout = QHBoxLayout()
        quick_set_label = QLabel("Quick Set for selected row:")
        quick_set_layout.addWidget(quick_set_label)

        digits_btn = QPushButton("0-9")
        digits_btn.setToolTip("Set character set to 0123456789")
        digits_btn.clicked.connect(lambda: self._quick_set_charset("0123456789"))

        uppercase_btn = QPushButton("A-Z")
        uppercase_btn.setToolTip("Set character set to ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        uppercase_btn.clicked.connect(lambda: self._quick_set_charset("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))

        lowercase_btn = QPushButton("a-z")
        lowercase_btn.setToolTip("Set character set to abcdefghijklmnopqrstuvwxyz")
        lowercase_btn.clicked.connect(lambda: self._quick_set_charset("abcdefghijklmnopqrstuvwxyz"))

        alphanum_btn = QPushButton("A-Z + 0-9")
        alphanum_btn.setToolTip("Set character set to ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
        alphanum_btn.clicked.connect(lambda: self._quick_set_charset("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"))

        quick_set_layout.addWidget(digits_btn)
        quick_set_layout.addWidget(uppercase_btn)
        quick_set_layout.addWidget(lowercase_btn)
        quick_set_layout.addWidget(alphanum_btn)
        quick_set_layout.addStretch()
        table_layout.addLayout(quick_set_layout)

        # Table control buttons
        table_btn_layout = QHBoxLayout()
        add_btn = QPushButton("+ Add Row")
        add_btn.setToolTip("Add a new row at the end")
        add_btn.clicked.connect(self._add_row)

        remove_btn = QPushButton("- Remove Row")
        remove_btn.setToolTip("Remove selected row")
        remove_btn.clicked.connect(self._remove_selected_row)

        duplicate_btn = QPushButton("Duplicate Row")
        duplicate_btn.setToolTip("Duplicate the selected row")
        duplicate_btn.clicked.connect(self._duplicate_row)

        move_up_btn = QPushButton("↑ Move Up")
        move_up_btn.setToolTip("Move selected row up")
        move_up_btn.clicked.connect(self._move_row_up)

        move_down_btn = QPushButton("↓ Move Down")
        move_down_btn.setToolTip("Move selected row down")
        move_down_btn.clicked.connect(self._move_row_down)

        table_btn_layout.addWidget(add_btn)
        table_btn_layout.addWidget(remove_btn)
        table_btn_layout.addWidget(duplicate_btn)
        table_btn_layout.addWidget(move_up_btn)
        table_btn_layout.addWidget(move_down_btn)
        table_btn_layout.addStretch()
        table_layout.addLayout(table_btn_layout)

        table_group.setLayout(table_layout)
        left_layout.addWidget(table_group)

        # Quick Presets with more options
        preset_group = QGroupBox("Quick Templates")
        preset_layout = QVBoxLayout()

        preset_row1 = QHBoxLayout()
        preset_6digit_btn = QPushButton("6-Digit")
        preset_6digit_btn.clicked.connect(lambda: self._apply_preset("6digit"))
        preset_8digit_btn = QPushButton("8-Digit")
        preset_8digit_btn.clicked.connect(lambda: self._apply_preset("8digit"))
        preset_10digit_btn = QPushButton("10-Digit")
        preset_10digit_btn.clicked.connect(lambda: self._apply_preset("10digit"))
        preset_row1.addWidget(preset_6digit_btn)
        preset_row1.addWidget(preset_8digit_btn)
        preset_row1.addWidget(preset_10digit_btn)
        preset_layout.addLayout(preset_row1)

        preset_row2 = QHBoxLayout()
        preset_2letter6digit_btn = QPushButton("2-Letter + 6-Digit")
        preset_2letter6digit_btn.clicked.connect(lambda: self._apply_preset("2letter6digit"))
        preset_email_btn = QPushButton("Email Pattern")
        preset_email_btn.clicked.connect(lambda: self._apply_preset("email"))
        preset_row2.addWidget(preset_2letter6digit_btn)
        preset_row2.addWidget(preset_email_btn)
        preset_layout.addLayout(preset_row2)

        preset_row3 = QHBoxLayout()
        preset_custom_btn = QPushButton("Custom Mixed")
        preset_custom_btn.clicked.connect(lambda: self._apply_preset("custom"))
        preset_phone_btn = QPushButton("Phone Pattern")
        preset_phone_btn.clicked.connect(lambda: self._apply_preset("phone"))
        preset_row3.addWidget(preset_custom_btn)
        preset_row3.addWidget(preset_phone_btn)
        preset_layout.addLayout(preset_row3)

        preset_group.setLayout(preset_layout)
        left_layout.addWidget(preset_group)

        # Import/Export
        io_layout = QHBoxLayout()
        import_btn = QPushButton("Import Template")
        import_btn.clicked.connect(self._import_template)
        export_btn = QPushButton("Export Template")
        export_btn.clicked.connect(self._export_template)
        io_layout.addWidget(import_btn)
        io_layout.addWidget(export_btn)
        io_layout.addStretch()
        left_layout.addLayout(io_layout)

        # Buttons
        button_layout = QHBoxLayout()
        validate_btn = QPushButton("Validate")
        validate_btn.clicked.connect(self._validate_configuration)
        save_btn = QPushButton("Save & Close")
        save_btn.clicked.connect(self._save_and_close)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(validate_btn)
        button_layout.addStretch()
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        left_layout.addLayout(button_layout)

        main_layout.addWidget(left_panel, stretch=1)

        # Right panel - Preview
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        preview_group = QGroupBox("Live Preview")
        preview_layout = QVBoxLayout()

        # Example roll number
        self.preview_label = QLabel("Enable custom grid to see preview")
        self.preview_label.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("background: #f0f0f0; padding: 15px; border-radius: 5px;")
        preview_layout.addWidget(self.preview_label)

        # Grid visualization
        grid_viz_label = QLabel("Grid Layout:")
        grid_viz_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        preview_layout.addWidget(grid_viz_label)

        self.grid_preview = QLabel()
        self.grid_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.grid_preview.setStyleSheet("background: white; border: 1px solid #ccc; padding: 10px;")
        self.grid_preview.setMinimumHeight(300)
        preview_layout.addWidget(self.grid_preview)

        # Statistics
        stats_label = QLabel("Configuration Stats:")
        stats_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        preview_layout.addWidget(stats_label)

        self.stats_label = QLabel()
        self.stats_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.stats_label.setStyleSheet("background: #f9f9f9; padding: 10px; border-radius: 5px;")
        self.stats_label.setWordWrap(True)
        preview_layout.addWidget(self.stats_label)

        # Validation warnings
        warnings_label = QLabel("Validation:")
        warnings_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        preview_layout.addWidget(warnings_label)

        self.warnings_label = QLabel("No issues detected")
        self.warnings_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.warnings_label.setStyleSheet("background: #e8f5e9; color: #2e7d32; padding: 10px; border-radius: 5px;")
        self.warnings_label.setWordWrap(True)
        preview_layout.addWidget(self.warnings_label)

        preview_group.setLayout(preview_layout)
        right_layout.addWidget(preview_group)

        main_layout.addWidget(right_panel, stretch=1)

        self.setLayout(main_layout)

        # Load existing config
        self._load_config()
        self._toggle_custom_grid()

    def _load_config(self):
        """Load existing roll row configs into table"""
        if self.config.roll_row_configs:
            for row_config in self.config.roll_row_configs:
                self._add_row_with_data(row_config)
        else:
            # Default: 6 numeric rows
            for i in range(6):
                self._add_row_with_data(RollNumberRowConfig.create_default_numeric(i))

    def _add_row(self):
        """Add new empty row"""
        row_index = self.table.rowCount()
        self._add_row_with_data(RollNumberRowConfig.create_default_numeric(row_index))

    def _add_row_with_data(self, row_config: RollNumberRowConfig):
        """Add row with specific data"""
        row = self.table.rowCount()
        self.table.insertRow(row)

        # Temporarily block signals to prevent triggering during setup
        self.table.blockSignals(True)

        # Row index (read-only)
        row_item = QTableWidgetItem(str(row))
        row_item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)  # NOT editable
        row_item.setBackground(QColor("#f0f0f0"))
        row_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table.setItem(row, 0, row_item)

        # Character set (EDITABLE)
        charset_item = QTableWidgetItem(row_config.character_set)
        # Make sure it's editable
        charset_item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsEditable)
        self.table.setItem(row, 1, charset_item)

        # Count (read-only)
        count_item = QTableWidgetItem(str(len(row_config.character_set)))
        count_item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)  # NOT editable
        count_item.setBackground(QColor("#f0f0f0"))
        count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table.setItem(row, 2, count_item)

        # Description (EDITABLE)
        desc_item = QTableWidgetItem(row_config.label or "")
        # Make sure it's editable
        desc_item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsEditable)
        self.table.setItem(row, 3, desc_item)

        # Unblock signals
        self.table.blockSignals(False)

        # Update preview after adding row
        self._update_preview()
        self._update_stats()
        self._update_grid_visualization()

    def _on_cell_changed(self, row, col):
        """Handle cell content changes"""
        # If character set column changed, update the count
        if col == 1:  # Character Set column
            charset_item = self.table.item(row, 1)
            if charset_item:
                charset = charset_item.text()
                count_item = self.table.item(row, 2)
                if count_item:
                    # Block signals to avoid recursion
                    self.table.blockSignals(True)
                    count_item.setText(str(len(charset)))
                    self.table.blockSignals(False)

                # Update preview
                self._update_preview()
                self._update_stats()
                self._update_grid_visualization()

    def _quick_set_charset(self, charset):
        """Quick set character set for selected row"""
        current_row = self.table.currentRow()
        if current_row >= 0:
            # Block signals
            self.table.blockSignals(True)

            # Update character set
            charset_item = self.table.item(current_row, 1)
            if charset_item:
                charset_item.setText(charset)

            # Update count
            count_item = self.table.item(current_row, 2)
            if count_item:
                count_item.setText(str(len(charset)))

            # Unblock signals and update
            self.table.blockSignals(False)
            self._update_preview()
            self._update_stats()
            self._update_grid_visualization()
        else:
            QMessageBox.warning(self, "No Row Selected", "Please select a row first before using Quick Set.")

    def _duplicate_row(self):
        """Duplicate the selected row"""
        current_row = self.table.currentRow()
        if current_row >= 0:
            # Get data from current row
            charset_item = self.table.item(current_row, 1)
            desc_item = self.table.item(current_row, 3)

            if charset_item:
                charset = charset_item.text()
                desc = desc_item.text() if desc_item else ""

                # Create new row with same data
                row_config = RollNumberRowConfig(
                    row_index=self.table.rowCount(),
                    character_set=charset,
                    num_columns=len(charset),
                    label=desc
                )
                self._add_row_with_data(row_config)
                self._reindex_rows()
        else:
            QMessageBox.warning(self, "No Row Selected", "Please select a row to duplicate.")

    def _remove_selected_row(self):
        """Remove selected row"""
        current_row = self.table.currentRow()
        if current_row >= 0:
            self.table.removeRow(current_row)
            self._reindex_rows()
            self._update_preview()
            self._update_stats()
            self._update_grid_visualization()
        else:
            QMessageBox.warning(self, "No Row Selected", "Please select a row to remove.")

    def _move_row_up(self):
        """Move selected row up"""
        current_row = self.table.currentRow()
        if current_row > 0:
            self._swap_rows(current_row, current_row - 1)
            self.table.setCurrentCell(current_row - 1, 0)
            self._reindex_rows()

    def _move_row_down(self):
        """Move selected row down"""
        current_row = self.table.currentRow()
        if current_row < self.table.rowCount() - 1:
            self._swap_rows(current_row, current_row + 1)
            self.table.setCurrentCell(current_row + 1, 0)
            self._reindex_rows()

    def _swap_rows(self, row1, row2):
        """Swap two rows in the table"""
        # Temporarily disconnect signal
        self.table.cellChanged.disconnect(self._on_cell_changed)

        # Swap only editable columns (1 = charset, 3 = description)
        for col in [1, 3]:
            item1 = self.table.takeItem(row1, col)
            item2 = self.table.takeItem(row2, col)
            self.table.setItem(row1, col, item2)
            self.table.setItem(row2, col, item1)

        # Update count column for both rows
        for row in [row1, row2]:
            charset_item = self.table.item(row, 1)
            if charset_item:
                count_item = self.table.item(row, 2)
                if count_item:
                    count_item.setText(str(len(charset_item.text())))

        # Reconnect signal
        self.table.cellChanged.connect(self._on_cell_changed)
        self._update_preview()
        self._update_stats()
        self._update_grid_visualization()

    def _reindex_rows(self):
        """Reindex all rows after changes"""
        # Temporarily disconnect signal
        try:
            self.table.cellChanged.disconnect(self._on_cell_changed)
        except:
            pass

        for row in range(self.table.rowCount()):
            row_item = self.table.item(row, 0)
            if row_item:
                row_item.setText(str(row))

        # Reconnect signal
        self.table.cellChanged.connect(self._on_cell_changed)
        self._update_preview()
        self._update_stats()
        self._update_grid_visualization()

    def _apply_preset(self, preset_type):
        """Apply a preset configuration"""
        self.table.setRowCount(0)  # Clear table

        if preset_type == "6digit":
            for i in range(6):
                self._add_row_with_data(RollNumberRowConfig.create_default_numeric(i))
        elif preset_type == "8digit":
            for i in range(8):
                self._add_row_with_data(RollNumberRowConfig.create_default_numeric(i))
        elif preset_type == "10digit":
            for i in range(10):
                self._add_row_with_data(RollNumberRowConfig.create_default_numeric(i))
        elif preset_type == "4digit":
            for i in range(4):
                self._add_row_with_data(RollNumberRowConfig.create_default_numeric(i))
        elif preset_type == "2letter6digit":
            for i in range(2):
                self._add_row_with_data(RollNumberRowConfig.create_alpha(i, uppercase=True))
            for i in range(2, 8):
                self._add_row_with_data(RollNumberRowConfig.create_default_numeric(i))
        elif preset_type == "email":
            # Pattern for email-like identifiers
            presets = [
                RollNumberRowConfig(0, "abcdefghijklmnopqrstuvwxyz", 26, "First Char"),
                RollNumberRowConfig(1, "abcdefghijklmnopqrstuvwxyz0123456789", 36, "Second Char"),
                RollNumberRowConfig(2, "abcdefghijklmnopqrstuvwxyz0123456789", 36, "Third Char"),
                RollNumberRowConfig(3, "abcdefghijklmnopqrstuvwxyz0123456789", 36, "Fourth Char"),
                RollNumberRowConfig(4, "0123456789", 10, "Number 1"),
                RollNumberRowConfig(5, "0123456789", 10, "Number 2"),
            ]
            for preset in presets:
                self._add_row_with_data(preset)
        elif preset_type == "phone":
            # Phone number pattern
            for i in range(10):
                self._add_row_with_data(RollNumberRowConfig(i, "0123456789", 10, f"Digit {i+1}"))
        elif preset_type == "custom":
            # Example: 238a1a0565
            presets = [
                RollNumberRowConfig(0, "238", 3, "Custom Set 1"),
                RollNumberRowConfig(1, "abcdefghij", 10, "Letter 1"),
                RollNumberRowConfig(2, "0123456789", 10, "Digit 2"),
                RollNumberRowConfig(3, "abcdefghij", 10, "Letter 2"),
                RollNumberRowConfig(4, "0123456789", 10, "Digit 3"),
                RollNumberRowConfig(5, "0123456789", 10, "Digit 4"),
            ]
            for preset in presets:
                self._add_row_with_data(preset)

        self._update_preview()
        self._update_stats()
        self._update_grid_visualization()

    def _toggle_custom_grid(self):
        """Enable/disable custom grid controls"""
        enabled = self.enable_custom_check.isChecked()
        self.table.setEnabled(enabled)
        self._update_preview()
        self._update_stats()
        self._update_grid_visualization()

    def _update_preview(self):
        """Update the example roll number preview"""
        if not self.enable_custom_check.isChecked():
            self.preview_label.setText("Custom grid disabled - using standard numeric grid")
            return

        example = ""
        for row in range(self.table.rowCount()):
            charset_item = self.table.item(row, 1)
            if charset_item and charset_item.text():
                charset = charset_item.text()
                # Pick first character as example
                example += charset[0] if charset else "?"

        if example:
            self.preview_label.setText(f"Example: {example}")
        else:
            self.preview_label.setText("Add rows to see example")

    def _duplicate_row(self):
        """Duplicate the selected row"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.information(self, "No Selection", "Please select a row to duplicate")
            return

        # Get all data from current row
        charset_item = self.table.item(current_row, 1)
        num_cols_item = self.table.item(current_row, 2)
        label_item = self.table.item(current_row, 3)
        size_item = self.table.item(current_row, 4)
        spacing_item = self.table.item(current_row, 5)

        if not charset_item:
            return

        # Create duplicate config
        new_index = self.table.rowCount()
        new_config = RollNumberRowConfig(
            row_index=new_index,
            character_set=charset_item.text() if charset_item else "0123456789",
            num_columns=int(num_cols_item.text()) if num_cols_item and num_cols_item.text().isdigit() else 10,
            label=label_item.text() if label_item else f"Row {new_index + 1}"
        )

        self._add_row_with_data(new_config)
        self._update_preview()
        self._update_stats()
        self._update_grid_visualization()

    def _open_charset_builder(self):
        """Open character set builder dialog"""
        from PyQt6.QtWidgets import QDialogButtonBox

        builder = QDialog(self)
        builder.setWindowTitle("Character Set Builder")
        builder.setMinimumSize(500, 400)

        layout = QVBoxLayout()

        # Quick preset buttons
        preset_group = QGroupBox("Quick Character Sets")
        preset_layout = QVBoxLayout()

        presets = [
            ("Digits (0-9)", "0123456789"),
            ("Uppercase (A-Z)", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
            ("Lowercase (a-z)", "abcdefghijklmnopqrstuvwxyz"),
            ("Alphanumeric", "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"),
            ("Hex (0-9, A-F)", "0123456789ABCDEF"),
            ("Binary (0-1)", "01"),
        ]

        charset_editor = QTextEdit()
        charset_editor.setPlaceholderText("Enter your custom character set here...")

        for name, chars in presets:
            btn = QPushButton(name)
            btn.clicked.connect(lambda checked, c=chars: charset_editor.setPlainText(c))
            preset_layout.addWidget(btn)

        preset_group.setLayout(preset_layout)
        layout.addWidget(preset_group)

        # Character set editor
        editor_group = QGroupBox("Custom Character Set")
        editor_layout = QVBoxLayout()
        editor_layout.addWidget(QLabel("Characters:"))
        editor_layout.addWidget(charset_editor)

        # Character count
        char_count_label = QLabel("0 characters")
        charset_editor.textChanged.connect(lambda: char_count_label.setText(f"{len(charset_editor.toPlainText())} characters"))
        editor_layout.addWidget(char_count_label)

        editor_group.setLayout(editor_layout)
        layout.addWidget(editor_group)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(builder.accept)
        buttons.rejected.connect(builder.reject)
        layout.addWidget(buttons)

        builder.setLayout(layout)

        if builder.exec() == QDialog.DialogCode.Accepted:
            charset = charset_editor.toPlainText()
            current_row = self.table.currentRow()
            if current_row >= 0 and charset:
                # Check if items exist, create if they don't
                charset_item = self.table.item(current_row, 1)
                if charset_item is None:
                    charset_item = QTableWidgetItem(charset)
                    self.table.setItem(current_row, 1, charset_item)
                else:
                    charset_item.setText(charset)

                count_item = self.table.item(current_row, 2)
                if count_item is None:
                    count_item = QTableWidgetItem(str(len(charset)))
                    self.table.setItem(current_row, 2, count_item)
                else:
                    count_item.setText(str(len(charset)))

                self._update_preview()
                self._update_stats()
                self._update_grid_visualization()
            elif current_row < 0:
                QMessageBox.warning(self, "No Row Selected", "Please select a row in the table first before building character set.")

    def _import_template(self):
        """Import roll number grid template"""
        from PyQt6.QtWidgets import QFileDialog
        import json

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Import Roll Number Template",
            "",
            "JSON Files (*.json);;All Files (*)"
        )

        if not filename:
            return

        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.table.setRowCount(0)

            for row_data in data.get('rows', []):
                config = RollNumberRowConfig(
                    row_index=row_data['row_index'],
                    character_set=row_data['character_set'],
                    num_columns=row_data['num_columns'],
                    label=row_data.get('label', f"Row {row_data['row_index'] + 1}")
                )
                self._add_row_with_data(config)

            self._update_preview()
            self._update_stats()
            self._update_grid_visualization()

            QMessageBox.information(self, "Success", f"Template imported successfully!\n{len(data.get('rows', []))} rows loaded.")

        except Exception as e:
            QMessageBox.warning(self, "Import Error", f"Failed to import template:\n{str(e)}")

    def _export_template(self):
        """Export roll number grid template"""
        from PyQt6.QtWidgets import QFileDialog
        import json

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Roll Number Template",
            "roll_number_template.json",
            "JSON Files (*.json);;All Files (*)"
        )

        if not filename:
            return

        try:
            rows = []
            for row in range(self.table.rowCount()):
                row_index_item = self.table.item(row, 0)
                charset_item = self.table.item(row, 1)
                num_cols_item = self.table.item(row, 2)
                label_item = self.table.item(row, 3)

                if row_index_item and charset_item:
                    rows.append({
                        'row_index': int(row_index_item.text()),
                        'character_set': charset_item.text(),
                        'num_columns': int(num_cols_item.text()) if num_cols_item and num_cols_item.text().isdigit() else len(charset_item.text()),
                        'label': label_item.text() if label_item else f"Row {row + 1}"
                    })

            data = {
                'version': '1.0',
                'type': 'roll_number_grid_template',
                'rows': rows
            }

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            QMessageBox.information(self, "Success", f"Template exported successfully!\n{len(rows)} rows saved to:\n{filename}")

        except Exception as e:
            QMessageBox.warning(self, "Export Error", f"Failed to export template:\n{str(e)}")

    def _validate_configuration(self):
        """Validate the current configuration and show issues"""
        issues = []
        warnings = []

        # Check each row
        for row in range(self.table.rowCount()):
            charset_item = self.table.item(row, 1)
            num_cols_item = self.table.item(row, 2)
            label_item = self.table.item(row, 3)

            if not charset_item or not charset_item.text():
                issues.append(f"Row {row}: Character set is empty")
                continue

            charset = charset_item.text()

            # Check for duplicate characters
            if len(charset) != len(set(charset)):
                duplicates = [c for c in set(charset) if charset.count(c) > 1]
                warnings.append(f"Row {row}: Duplicate characters found: {', '.join(duplicates)}")

            # Check num_columns
            if num_cols_item and num_cols_item.text().isdigit():
                num_cols = int(num_cols_item.text())
                if num_cols != len(charset):
                    warnings.append(f"Row {row}: # Columns ({num_cols}) doesn't match character set length ({len(charset)})")

            # Check for special characters that might cause issues
            problematic_chars = [c for c in charset if ord(c) > 127]
            if problematic_chars:
                warnings.append(f"Row {row}: Contains non-ASCII characters: {', '.join(problematic_chars)}")

        # Update validation display
        if issues:
            message = "ERRORS:\n" + "\n".join(f"- {issue}" for issue in issues)
            if warnings:
                message += "\n\nWARNINGS:\n" + "\n".join(f"- {warning}" for warning in warnings)
            self.warnings_label.setStyleSheet("background: #ffebee; color: #c62828; padding: 10px; border-radius: 5px;")
            self.warnings_label.setText(message)
            QMessageBox.warning(self, "Validation Failed", f"Found {len(issues)} errors and {len(warnings)} warnings.\nPlease fix the errors before saving.")
        elif warnings:
            message = "WARNINGS:\n" + "\n".join(f"- {warning}" for warning in warnings)
            self.warnings_label.setStyleSheet("background: #fff3e0; color: #e65100; padding: 10px; border-radius: 5px;")
            self.warnings_label.setText(message)
            QMessageBox.information(self, "Validation Warnings", f"Found {len(warnings)} warnings.\nYou can still save, but review the warnings.")
        else:
            self.warnings_label.setStyleSheet("background: #e8f5e9; color: #2e7d32; padding: 10px; border-radius: 5px;")
            self.warnings_label.setText("All checks passed! Configuration is valid.")
            QMessageBox.information(self, "Validation Success", "No issues found. Configuration is valid!")

    def _update_stats(self):
        """Update configuration statistics"""
        total_rows = self.table.rowCount()
        total_bubbles = 0
        total_chars = set()

        for row in range(total_rows):
            charset_item = self.table.item(row, 1)
            if charset_item and charset_item.text():
                charset = charset_item.text()
                total_bubbles += len(charset)
                total_chars.update(charset)

        # Calculate combinations
        combinations = 1
        for row in range(total_rows):
            charset_item = self.table.item(row, 1)
            if charset_item and charset_item.text():
                combinations *= len(charset_item.text())

        stats_text = f"""
<b>Total Rows:</b> {total_rows}<br>
<b>Total Bubbles:</b> {total_bubbles}<br>
<b>Unique Characters:</b> {len(total_chars)}<br>
<b>Possible Combinations:</b> {combinations:,}<br>
<b>Character Types:</b> {self._get_char_types(total_chars)}
        """

        self.stats_label.setText(stats_text.strip())

    def _get_char_types(self, chars):
        """Get types of characters used"""
        types = []
        if any(c.isdigit() for c in chars):
            types.append("Digits")
        if any(c.isupper() for c in chars):
            types.append("Uppercase")
        if any(c.islower() for c in chars):
            types.append("Lowercase")
        if any(not c.isalnum() for c in chars):
            types.append("Special")
        return ", ".join(types) if types else "None"

    def _update_grid_visualization(self):
        """Update grid visualization"""
        if not self.enable_custom_check.isChecked():
            self.grid_preview.setText("Custom grid disabled")
            return

        # Create text representation of the grid
        grid_text = ""
        for row in range(min(self.table.rowCount(), 10)):  # Show max 10 rows
            charset_item = self.table.item(row, 1)
            label_item = self.table.item(row, 3)

            if charset_item and charset_item.text():
                label = label_item.text() if label_item else f"Row {row}"
                charset = charset_item.text()
                # Show first 15 chars
                display_charset = charset[:15] + "..." if len(charset) > 15 else charset
                grid_text += f"<b>Row {row}:</b> [{display_charset}]<br>"

        if grid_text:
            self.grid_preview.setText(grid_text)
        else:
            self.grid_preview.setText("No rows configured")

    def _save_and_close(self):
        """Save configuration and close"""
        # Update config
        self.config.enable_custom_roll_grid = self.enable_custom_check.isChecked()
        self.config.roll_row_configs = []

        for row in range(self.table.rowCount()):
            # Check if all required cells have items
            row_index_item = self.table.item(row, 0)
            charset_item = self.table.item(row, 1)
            num_cols_item = self.table.item(row, 2)
            label_item = self.table.item(row, 3)

            if not row_index_item or not charset_item:
                continue  # Skip rows with missing required data

            row_index = int(row_index_item.text())
            charset = charset_item.text()

            # Get num_cols, default to length of charset if missing or invalid
            if num_cols_item and num_cols_item.text().isdigit():
                num_cols = int(num_cols_item.text())
            else:
                num_cols = len(charset)

            # Get label, default to empty if missing
            label = label_item.text() if label_item else f"Row {row_index + 1}"

            row_config = RollNumberRowConfig(
                row_index=row_index,
                character_set=charset,
                num_columns=num_cols,
                label=label
            )
            self.config.roll_row_configs.append(row_config)

        self.accept()


class AnswerKeyEditorDialog(QDialog):
    """Dialog to set answer key"""

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Answer Key Editor")
        self.setMinimumSize(800, 600)

        self.config = config
        self.answers = list(config.answer_key_values) if config.answer_key_values else []
        self.answer_key_enabled = config.is_answer_key

        # Ensure we have enough slots for all questions
        while len(self.answers) < config.total_questions:
            self.answers.append(-1)  # -1 means no answer set

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("Set Correct Answers for Answer Key")
        title.setStyleSheet("font-size: 14pt; font-weight: bold; color: #0D6EFD; padding: 10px;")
        layout.addWidget(title)

        # Enable checkbox
        self.check_enable = QCheckBox("Enable Answer Key Mode (fill correct bubbles)")
        self.check_enable.setChecked(self.answer_key_enabled)
        self.check_enable.setStyleSheet("font-size: 11pt; font-weight: bold; padding: 5px;")
        layout.addWidget(self.check_enable)

        # Instructions
        info = QLabel("Enter correct answers (A=0, B=1, C=2, D=3, E=4, F=5) or leave blank for no answer")
        info.setStyleSheet("color: #666; padding: 5px;")
        layout.addWidget(info)

        # Quick fill options
        quick_layout = QHBoxLayout()
        quick_layout.addWidget(QLabel("Quick Fill:"))

        btn_all_a = QPushButton("All A")
        btn_all_a.clicked.connect(lambda: self._quick_fill(0))
        quick_layout.addWidget(btn_all_a)

        btn_all_b = QPushButton("All B")
        btn_all_b.clicked.connect(lambda: self._quick_fill(1))
        quick_layout.addWidget(btn_all_b)

        btn_clear = QPushButton("Clear All")
        btn_clear.clicked.connect(lambda: self._quick_fill(-1))
        quick_layout.addWidget(btn_clear)

        quick_layout.addStretch()
        layout.addLayout(quick_layout)

        # Scroll area for answers
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        scroll_widget = QWidget()
        scroll_layout = QGridLayout(scroll_widget)

        self.answer_combos = []
        options = ["--", "A", "B", "C", "D", "E", "F"]

        # Create answer selectors
        for q in range(self.config.total_questions):
            # Question number label
            label = QLabel(f"Q{q+1}:")
            label.setStyleSheet("font-weight: bold;")

            # Answer combo box
            combo = QComboBox()
            combo.addItems(options[:self.config.options_per_question + 1])

            # Set current value
            if q < len(self.answers) and self.answers[q] >= 0:
                combo.setCurrentIndex(self.answers[q] + 1)
            else:
                combo.setCurrentIndex(0)  # "--"

            self.answer_combos.append(combo)

            # Add to grid (5 questions per row)
            row = q // 5
            col = (q % 5) * 2
            scroll_layout.addWidget(label, row, col)
            scroll_layout.addWidget(combo, row, col + 1)

        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        # Buttons
        btn_layout = QGridLayout()

        btn_generate_pdf = QPushButton("Generate Answer Key PDF")
        btn_generate_pdf.clicked.connect(self._generate_answer_key_pdf)
        btn_generate_pdf.setStyleSheet("background: #0D6EFD; color: white; font-weight: bold; padding: 12px; font-size: 12pt;")

        btn_ok = QPushButton("Save & Close")
        btn_ok.clicked.connect(self._save_answers)
        btn_ok.setStyleSheet("background: #28a745; color: white; font-weight: bold; padding: 10px; font-size: 11pt;")

        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setStyleSheet("padding: 10px;")

        btn_layout.addWidget(btn_generate_pdf, 0, 0, 1, 2)
        btn_layout.addWidget(btn_cancel, 1, 0)
        btn_layout.addWidget(btn_ok, 1, 1)

        layout.addLayout(btn_layout)

    def _quick_fill(self, value):
        """Quick fill all answers"""
        for combo in self.answer_combos:
            if value == -1:
                combo.setCurrentIndex(0)  # "--"
            else:
                combo.setCurrentIndex(value + 1)

    def _collect_answers(self):
        """Collect answers from UI"""
        answers = []
        for combo in self.answer_combos:
            idx = combo.currentIndex()
            if idx == 0:  # "--"
                answers.append(-1)
            else:
                answers.append(idx - 1)
        return answers

    def _generate_answer_key_pdf(self):
        """Generate answer key PDF directly"""
        if not self.check_enable.isChecked():
            QMessageBox.warning(
                self, "Answer Key Disabled",
                "Please check 'Enable Answer Key Mode' to generate answer key PDF!"
            )
            return

        # Collect current answers
        answers = self._collect_answers()
        filled_count = sum(1 for a in answers if a >= 0)

        if filled_count == 0:
            reply = QMessageBox.question(
                self, "No Answers Set",
                "You haven't set any answers yet. Generate blank answer key?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

        # Ask for filename
        from PyQt6.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Answer Key PDF",
            "answer_key.pdf",
            "PDF Files (*.pdf)"
        )

        if not filename:
            return

        # Ask for number of copies
        from PyQt6.QtWidgets import QInputDialog
        num_sheets, ok = QInputDialog.getInt(
            self, "Number of Copies",
            "How many answer key sheets to generate?",
            1, 1, 100
        )

        if not ok:
            return

        try:
            # Create temporary config with answer key
            temp_config = EnhancedOMRConfig()
            temp_config.__dict__.update(self.config.__dict__)
            temp_config.is_answer_key = True
            temp_config.answer_key_values = answers

            # Generate PDF
            generator = UltraOMRGenerator(temp_config)
            generator.generate_pdf(filename, num_sheets)

            QMessageBox.information(
                self, "Success",
                f"Answer Key PDF Generated!\n\n{filled_count} answers filled\n{num_sheets} sheet(s) created\n\nSaved to: {filename}"
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"Failed to generate PDF:\n{str(e)}"
            )

    def _save_answers(self):
        """Save answers and close"""
        self.answer_key_enabled = self.check_enable.isChecked()
        self.answers = self._collect_answers()
        self.accept()


class QuestionBlockEditorDialog(QDialog):
    """Dialog to edit question block configuration (Phase 2)"""

    def __init__(self, total_questions, block=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Question Block" if block else "Add Question Block")
        self.setMinimumSize(600, 500)
        self.total_questions = total_questions
        self.block = block

        layout = QVBoxLayout()

        # Block Type
        type_group = QGroupBox("Block Type")
        type_layout = QFormLayout()
        self.type_combo = QComboBox()
        self.type_combo.addItems(["GENERAL", "NUMERICAL", "ALPHANUMERIC", "Y-MATRIX", "X-MATRIX"])
        self.type_combo.currentTextChanged.connect(self._on_type_changed)
        type_layout.addRow("Type:", self.type_combo)
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)

        # Question Range
        range_group = QGroupBox("Question Range")
        range_layout = QFormLayout()
        self.spin_start = QSpinBox()
        self.spin_start.setMinimum(1)
        self.spin_start.setMaximum(total_questions)
        self.spin_start.setValue(1)
        range_layout.addRow("Start Question:", self.spin_start)

        self.spin_end = QSpinBox()
        self.spin_end.setMinimum(1)
        self.spin_end.setMaximum(total_questions)
        self.spin_end.setValue(total_questions)
        range_layout.addRow("End Question:", self.spin_end)

        self.label_count = QLabel(f"{total_questions} questions")
        range_layout.addRow("Count:", self.label_count)
        self.spin_start.valueChanged.connect(self._update_count)
        self.spin_end.valueChanged.connect(self._update_count)
        range_group.setLayout(range_layout)
        layout.addWidget(range_group)

        # Position
        position_group = QGroupBox("Position on Sheet (mm)")
        position_layout = QFormLayout()
        self.spin_x = QDoubleSpinBox()
        self.spin_x.setRange(0.0, 210.0)
        self.spin_x.setValue(10.0)
        self.spin_x.setSuffix(" mm")
        position_layout.addRow("X (from left):", self.spin_x)

        self.spin_y = QDoubleSpinBox()
        self.spin_y.setRange(0.0, 297.0)
        self.spin_y.setValue(60.0)
        self.spin_y.setSuffix(" mm")
        position_layout.addRow("Y (from top):", self.spin_y)

        self.spin_width = QDoubleSpinBox()
        self.spin_width.setRange(10.0, 200.0)
        self.spin_width.setValue(190.0)
        self.spin_width.setSuffix(" mm")
        position_layout.addRow("Width:", self.spin_width)

        self.spin_height = QDoubleSpinBox()
        self.spin_height.setRange(10.0, 280.0)
        self.spin_height.setValue(230.0)
        self.spin_height.setSuffix(" mm")
        position_layout.addRow("Height:", self.spin_height)
        position_group.setLayout(position_layout)
        layout.addWidget(position_group)

        # Type-specific configuration (stacked widget)
        self.config_stack = QStackedWidget()

        # GENERAL config
        general_widget = QWidget()
        general_layout = QFormLayout()
        self.spin_options = QSpinBox()
        self.spin_options.setRange(2, 6)
        self.spin_options.setValue(4)
        general_layout.addRow("Options per Question:", self.spin_options)
        general_widget.setLayout(general_layout)
        self.config_stack.addWidget(general_widget)

        # NUMERICAL config
        numerical_widget = QWidget()
        numerical_layout = QFormLayout()
        self.spin_num_digits = QSpinBox()
        self.spin_num_digits.setRange(1, 10)
        self.spin_num_digits.setValue(4)
        numerical_layout.addRow("Number of Digits:", self.spin_num_digits)
        self.check_decimal = QCheckBox("Allow Decimal")
        numerical_layout.addRow(self.check_decimal)
        self.spin_tolerance = QDoubleSpinBox()
        self.spin_tolerance.setRange(0.0, 100.0)
        self.spin_tolerance.setValue(0.0)
        numerical_layout.addRow("Tolerance:", self.spin_tolerance)
        numerical_widget.setLayout(numerical_layout)
        self.config_stack.addWidget(numerical_widget)

        # ALPHANUMERIC config
        alphanumeric_widget = QWidget()
        alphanumeric_layout = QFormLayout()
        self.spin_positions = QSpinBox()
        self.spin_positions.setRange(1, 10)
        self.spin_positions.setValue(4)
        alphanumeric_layout.addRow("Number of Positions:", self.spin_positions)
        self.edit_charset = QLineEdit("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
        alphanumeric_layout.addRow("Character Set:", self.edit_charset)
        alphanumeric_widget.setLayout(alphanumeric_layout)
        self.config_stack.addWidget(alphanumeric_widget)

        # Y-MATRIX config
        ymatrix_widget = QWidget()
        ymatrix_layout = QFormLayout()
        self.spin_statements = QSpinBox()
        self.spin_statements.setRange(1, 20)
        self.spin_statements.setValue(4)
        ymatrix_layout.addRow("Number of Statements:", self.spin_statements)
        self.edit_labels = QLineEdit("True,False")
        ymatrix_layout.addRow("Labels (comma-separated):", self.edit_labels)
        ymatrix_widget.setLayout(ymatrix_layout)
        self.config_stack.addWidget(ymatrix_widget)

        # X-MATRIX config
        xmatrix_widget = QWidget()
        xmatrix_layout = QFormLayout()
        self.spin_rows = QSpinBox()
        self.spin_rows.setRange(1, 10)
        self.spin_rows.setValue(4)
        xmatrix_layout.addRow("Number of Rows:", self.spin_rows)
        self.spin_matrix_options = QSpinBox()
        self.spin_matrix_options.setRange(1, 10)
        self.spin_matrix_options.setValue(4)
        xmatrix_layout.addRow("Number of Options:", self.spin_matrix_options)
        self.combo_scoring = QComboBox()
        self.combo_scoring.addItems(["all", "each"])
        xmatrix_layout.addRow("Scoring Mode:", self.combo_scoring)
        xmatrix_widget.setLayout(xmatrix_layout)
        self.config_stack.addWidget(xmatrix_widget)

        config_group = QGroupBox("Configuration")
        config_group_layout = QVBoxLayout()
        config_group_layout.addWidget(self.config_stack)
        config_group.setLayout(config_group_layout)
        layout.addWidget(config_group)

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addStretch()
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Load existing block data if editing
        if block:
            self._load_block(block)
        else:
            self._on_type_changed("GENERAL")

    def _on_type_changed(self, type_name):
        """Update config panel when block type changes"""
        type_map = {
            "GENERAL": 0,
            "NUMERICAL": 1,
            "ALPHANUMERIC": 2,
            "Y-MATRIX": 3,
            "X-MATRIX": 4
        }
        self.config_stack.setCurrentIndex(type_map.get(type_name, 0))

    def _update_count(self):
        """Update question count label"""
        count = max(0, self.spin_end.value() - self.spin_start.value() + 1)
        self.label_count.setText(f"{count} questions")

    def _load_block(self, block):
        """Load block data into form"""
        # Set block type
        type_map = {
            QuestionBlockType.GENERAL: "GENERAL",
            QuestionBlockType.NUMERICAL: "NUMERICAL",
            QuestionBlockType.ALPHANUMERIC: "ALPHANUMERIC",
            QuestionBlockType.Y_MATRIX: "Y-MATRIX",
            QuestionBlockType.X_MATRIX: "X-MATRIX"
        }
        self.type_combo.setCurrentText(type_map.get(block.block_type, "GENERAL"))

        # Set range
        self.spin_start.setValue(block.start_question)
        self.spin_end.setValue(block.end_question)

        # Set position
        self.spin_x.setValue(block.x)
        self.spin_y.setValue(block.y)
        self.spin_width.setValue(block.width)
        self.spin_height.setValue(block.height)

        # Set type-specific config
        if block.block_type == QuestionBlockType.GENERAL:
            self.spin_options.setValue(block.config.get('options_per_question', 4))
        elif block.block_type == QuestionBlockType.NUMERICAL:
            self.spin_num_digits.setValue(block.config.get('num_digits', 4))
            self.check_decimal.setChecked(block.config.get('allow_decimal', False))
            self.spin_tolerance.setValue(block.config.get('tolerance', 0))
        elif block.block_type == QuestionBlockType.ALPHANUMERIC:
            self.spin_positions.setValue(block.config.get('num_positions', 4))
            self.edit_charset.setText(block.config.get('character_set', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'))
        elif block.block_type == QuestionBlockType.Y_MATRIX:
            self.spin_statements.setValue(block.config.get('num_statements', 4))
            labels = block.config.get('labels', ['True', 'False'])
            self.edit_labels.setText(','.join(labels))
        elif block.block_type == QuestionBlockType.X_MATRIX:
            self.spin_rows.setValue(block.config.get('num_rows', 4))
            self.spin_matrix_options.setValue(block.config.get('num_options', 4))
            self.combo_scoring.setCurrentText(block.config.get('scoring_mode', 'all'))

    def _save(self):
        """Validate and save block"""
        # Validate range
        if self.spin_start.value() > self.spin_end.value():
            QMessageBox.warning(self, "Invalid Range", "Start question must be <= end question")
            return

        self.accept()

    def get_block(self):
        """Get configured block"""
        # Map UI type to enum
        type_map = {
            "GENERAL": QuestionBlockType.GENERAL,
            "NUMERICAL": QuestionBlockType.NUMERICAL,
            "ALPHANUMERIC": QuestionBlockType.ALPHANUMERIC,
            "Y-MATRIX": QuestionBlockType.Y_MATRIX,
            "X-MATRIX": QuestionBlockType.X_MATRIX
        }
        block_type = type_map[self.type_combo.currentText()]

        # Build type-specific config
        config = {}
        if block_type == QuestionBlockType.GENERAL:
            config = {'options_per_question': self.spin_options.value()}
        elif block_type == QuestionBlockType.NUMERICAL:
            config = {
                'num_digits': self.spin_num_digits.value(),
                'allow_decimal': self.check_decimal.isChecked(),
                'tolerance': self.spin_tolerance.value()
            }
        elif block_type == QuestionBlockType.ALPHANUMERIC:
            config = {
                'num_positions': self.spin_positions.value(),
                'character_set': self.edit_charset.text()
            }
        elif block_type == QuestionBlockType.Y_MATRIX:
            labels = [label.strip() for label in self.edit_labels.text().split(',')]
            config = {
                'num_statements': self.spin_statements.value(),
                'labels': labels
            }
        elif block_type == QuestionBlockType.X_MATRIX:
            config = {
                'num_rows': self.spin_rows.value(),
                'num_options': self.spin_matrix_options.value(),
                'scoring_mode': self.combo_scoring.currentText()
            }

        return QuestionBlock(
            block_type=block_type,
            start_question=self.spin_start.value(),
            end_question=self.spin_end.value(),
            x=self.spin_x.value(),
            y=self.spin_y.value(),
            width=self.spin_width.value(),
            height=self.spin_height.value(),
            config=config
        )


class UltraOMRDesignerDialog(QDialog):
    """Ultra-enhanced OMR designer with MAXIMUM customization"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ULTRA OMR Designer - INSTANT Live Preview Edition with ZOOM")
        self.setMinimumSize(1600, 1000)

        self.config = EnhancedOMRConfig()
        self.preview_pending = False
        self.is_generating_preview = False
        self.zoom_level = 100  # Zoom percentage
        self.original_pixmap = None  # Store original for zooming
        self.pan_start_pos = None  # For panning support
        self.is_panning = False
        self.last_design_path = None  # Track current design file

        # Setup instant preview timer
        self.preview_timer = QTimer()
        self.preview_timer.setSingleShot(True)
        self.preview_timer.timeout.connect(self._do_instant_preview)

        # Auto-load last design BEFORE setup UI
        design_was_loaded = self._auto_load_last_design()

        self._setup_ui()

        # If a design was auto-loaded, update UI from the loaded config
        if design_was_loaded:
            print("[AUTO-LOAD DESIGN] Updating UI from loaded config...")
            self._update_ui_from_config()
            print("[AUTO-LOAD DESIGN] UI updated successfully")

        # Connect ALL widgets to instant preview
        self._connect_instant_preview()

        # Generate initial preview after 1 second
        QTimer.singleShot(1000, self._do_instant_preview)

    def _setup_ui(self):
        """Setup ultra-enhanced UI"""
        layout = QHBoxLayout(self)

        # Left panel - Ultra controls
        left_panel = self._create_controls_panel()
        layout.addWidget(left_panel, stretch=1)

        # Right panel - Preview
        right_panel = self._create_preview_panel()
        layout.addWidget(right_panel, stretch=2)

    def _create_controls_panel(self):
        """Create ultra-enhanced controls"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Title
        title = QLabel("ULTRA OMR Design Controls")
        title.setStyleSheet("font-size: 16pt; font-weight: bold; color: #0D6EFD; padding: 10px;")
        layout.addWidget(title)

        # Tabs - EXPANDED
        tabs = QTabWidget()
        tabs.addTab(self._create_page_tab(), "Page")
        tabs.addTab(self._create_header_tab(), "Header")
        tabs.addTab(self._create_roll_tab(), "Roll Number")
        tabs.addTab(self._create_ocr_tab(), "OCR Boxes")
        tabs.addTab(self._create_questions_tab(), "Questions")
        tabs.addTab(self._create_sections_tab(), "Sections")
        tabs.addTab(self._create_question_blocks_tab(), "Question Blocks")
        tabs.addTab(self._create_bubbles_tab(), "Bubbles")
        tabs.addTab(self._create_fonts_tab(), "Fonts")
        tabs.addTab(self._create_colors_tab(), "Colors")
        tabs.addTab(self._create_layout_tab(), "Layout")
        tabs.addTab(self._create_extras_tab(), "Extras")
        tabs.addTab(self._create_advanced_tab(), "Advanced")

        layout.addWidget(tabs)

        # Action buttons
        btn_layout = QGridLayout()

        btn_preview = QPushButton("Manual Refresh (Auto-updates as you type!)")
        btn_preview.clicked.connect(self._do_instant_preview)
        btn_preview.setStyleSheet("background: #77DD77; color: white; font-weight: bold; padding: 12px; font-size: 10pt;")

        btn_generate = QPushButton("Generate PDF")
        btn_generate.clicked.connect(self._generate_pdf)
        btn_generate.setStyleSheet("background: #7CB9E8; color: white; font-weight: bold; padding: 12px; font-size: 11pt;")

        btn_save = QPushButton("Save Design")
        btn_save.clicked.connect(self._save_design)
        btn_save.setStyleSheet("background: #6495ED; color: white; font-weight: bold; padding: 12px;")

        btn_load = QPushButton("Load Design")
        btn_load.clicked.connect(self._load_design)
        btn_load.setStyleSheet("background: #9370DB; color: white; font-weight: bold; padding: 12px;")

        btn_answer_key = QPushButton("Answer Key Mode")
        btn_answer_key.clicked.connect(self._toggle_answer_key)
        btn_answer_key.setStyleSheet("background: #FF6B6B; color: white; font-weight: bold; padding: 12px;")

        btn_visual_config = QPushButton("Visual Region Configurator")
        btn_visual_config.clicked.connect(self._launch_visual_configurator)
        btn_visual_config.setStyleSheet("background: #1E8A3E; color: white; font-weight: bold; padding: 12px; font-size: 11pt;")

        btn_reset = QPushButton("Reset to Defaults")
        btn_reset.clicked.connect(self._reset_to_defaults)
        btn_reset.setStyleSheet("padding: 12px;")

        btn_layout.addWidget(btn_preview, 0, 0, 1, 2)
        btn_layout.addWidget(btn_generate, 1, 0, 1, 2)
        btn_layout.addWidget(btn_visual_config, 2, 0, 1, 2)
        btn_layout.addWidget(btn_save, 3, 0)
        btn_layout.addWidget(btn_load, 3, 1)
        btn_layout.addWidget(btn_answer_key, 4, 0)
        btn_layout.addWidget(btn_reset, 4, 1)

        layout.addLayout(btn_layout)

        return panel

    def _create_page_tab(self):
        """Page setup tab"""
        widget = QWidget()
        layout = QFormLayout(widget)

        self.cb_paper_size = QComboBox()
        self.cb_paper_size.addItems(["A4", "Letter", "Legal", "A3"])
        layout.addRow("Paper Size:", self.cb_paper_size)

        self.cb_orientation = QComboBox()
        self.cb_orientation.addItems(["Portrait", "Landscape"])
        layout.addRow("Orientation:", self.cb_orientation)

        layout.addRow(QLabel("<b>Margins:</b>"))

        self.spin_margin_left = QDoubleSpinBox()
        self.spin_margin_left.setRange(0, 50)
        self.spin_margin_left.setValue(5.0)
        self.spin_margin_left.setSuffix(" mm")
        layout.addRow("  Left:", self.spin_margin_left)

        self.spin_margin_right = QDoubleSpinBox()
        self.spin_margin_right.setRange(0, 50)
        self.spin_margin_right.setValue(3.0)
        self.spin_margin_right.setSuffix(" mm")
        layout.addRow("  Right:", self.spin_margin_right)

        self.spin_margin_top = QDoubleSpinBox()
        self.spin_margin_top.setRange(0, 50)
        self.spin_margin_top.setValue(25.0)
        self.spin_margin_top.setSuffix(" mm")
        layout.addRow("  Top:", self.spin_margin_top)

        self.spin_margin_bottom = QDoubleSpinBox()
        self.spin_margin_bottom.setRange(0, 50)
        self.spin_margin_bottom.setValue(8.0)
        self.spin_margin_bottom.setSuffix(" mm")
        layout.addRow("  Bottom:", self.spin_margin_bottom)

        layout.addRow(QLabel("<i>Tip: Tight margins = more questions</i>"))

        return widget

    def _create_header_tab(self):
        """Header tab with all options"""
        widget = QWidget()
        layout = QFormLayout(widget)

        self.edit_institution = QLineEdit("ENTER YOUR INSTITUTE NAME")
        layout.addRow("Institution Name:", self.edit_institution)

        self.edit_exam_title = QLineEdit()
        layout.addRow("Exam Title (optional):", self.edit_exam_title)

        self.edit_exam_code = QLineEdit()
        layout.addRow("Exam Code (optional):", self.edit_exam_code)

        layout.addRow(QLabel("<b>Logo:</b>"))

        self.check_show_logo = QCheckBox("Show Logo")
        layout.addRow(self.check_show_logo)

        logo_layout = QHBoxLayout()
        self.edit_logo_path = QLineEdit()
        btn_browse_logo = QPushButton("Browse...")
        btn_browse_logo.clicked.connect(self._browse_logo)
        logo_layout.addWidget(self.edit_logo_path)
        logo_layout.addWidget(btn_browse_logo)
        layout.addRow("Logo File:", logo_layout)

        layout.addRow(QLabel("<b>Header Fields:</b>"))

        self.check_name = QCheckBox("Show Name Field")
        self.check_name.setChecked(True)
        layout.addRow(self.check_name)

        self.check_section = QCheckBox("Show Section Field")
        self.check_section.setChecked(True)
        layout.addRow(self.check_section)

        self.check_date = QCheckBox("Show Date Field")
        self.check_date.setChecked(True)
        layout.addRow(self.check_date)

        self.check_roll = QCheckBox("Show Roll Number Field")
        self.check_roll.setChecked(True)
        layout.addRow(self.check_roll)

        self.check_subject = QCheckBox("Show Subject Field")
        layout.addRow(self.check_subject)

        self.check_time = QCheckBox("Show Time Field")
        layout.addRow(self.check_time)

        self.check_invigilator = QCheckBox("Show Invigilator Signature")
        self.check_invigilator.setChecked(True)
        layout.addRow(self.check_invigilator)

        return widget

    def _create_roll_tab(self):
        """Roll number grid tab"""
        widget = QWidget()
        layout = QFormLayout(widget)

        self.edit_roll_label = QLineEdit("Roll Number")
        layout.addRow("Grid Label:", self.edit_roll_label)

        layout.addRow(QLabel("<b>Grid Size:</b>"))

        self.spin_roll_rows = QSpinBox()
        self.spin_roll_rows.setRange(1, 12)
        self.spin_roll_rows.setValue(6)
        layout.addRow("  Grid Rows (digits):", self.spin_roll_rows)

        self.spin_roll_cols = QSpinBox()
        self.spin_roll_cols.setRange(1, 20)
        self.spin_roll_cols.setValue(10)
        layout.addRow("  Grid Columns:", self.spin_roll_cols)

        layout.addRow(QLabel("<b>Bubble Settings:</b>"))

        self.spin_roll_bubble_size = QDoubleSpinBox()
        self.spin_roll_bubble_size.setRange(1.0, 10.0)
        self.spin_roll_bubble_size.setValue(2.5)
        self.spin_roll_bubble_size.setSuffix(" mm")
        layout.addRow("  Bubble Size:", self.spin_roll_bubble_size)

        self.spin_roll_spacing_h = QDoubleSpinBox()
        self.spin_roll_spacing_h.setRange(2.0, 20.0)
        self.spin_roll_spacing_h.setValue(4.0)
        self.spin_roll_spacing_h.setSuffix(" mm")
        self.spin_roll_spacing_h.setToolTip("Horizontal spacing between bubbles in a row")
        layout.addRow("  Horizontal Spacing:", self.spin_roll_spacing_h)

        self.spin_roll_spacing_v = QDoubleSpinBox()
        self.spin_roll_spacing_v.setRange(2.0, 20.0)
        self.spin_roll_spacing_v.setValue(5.0)
        self.spin_roll_spacing_v.setSuffix(" mm")
        self.spin_roll_spacing_v.setToolTip("Vertical spacing between bubble rows")
        layout.addRow("  Vertical Spacing:", self.spin_roll_spacing_v)

        layout.addRow(QLabel("<b>Position:</b>"))

        self.spin_roll_pos_x = QDoubleSpinBox()
        self.spin_roll_pos_x.setRange(0.0, 100.0)
        self.spin_roll_pos_x.setValue(5.0)
        self.spin_roll_pos_x.setSuffix(" mm")
        self.spin_roll_pos_x.setToolTip("Horizontal position from left margin")
        layout.addRow("  Position from Left:", self.spin_roll_pos_x)

        self.spin_roll_pos_y = QDoubleSpinBox()
        self.spin_roll_pos_y.setRange(10.0, 50.0)
        self.spin_roll_pos_y.setValue(25.0)
        self.spin_roll_pos_y.setSuffix(" mm")
        self.spin_roll_pos_y.setToolTip("Vertical position from header top")
        layout.addRow("  Position from Top:", self.spin_roll_pos_y)

        layout.addRow(QLabel("<i>Example: 6 rows = 6-digit roll numbers</i>"))

        # ADVANCED FEATURES (Industrial Grade)
        layout.addRow(QLabel(""))
        layout.addRow(QLabel("<b>Advanced Roll Number Configuration:</b>"))

        # Custom Roll Grid Button
        custom_grid_btn = QPushButton("Configure Custom Roll Grid")
        custom_grid_btn.setToolTip("Set up custom character sets per row (e.g., alphanumeric roll numbers like 238a1a0565)")
        custom_grid_btn.clicked.connect(self._open_roll_grid_dialog)
        layout.addRow("", custom_grid_btn)

        # Label Style Button
        label_style_btn = QPushButton("Customize Label Style (Roll)")
        label_style_btn.setToolTip("Adjust color, opacity, font size, and position of roll number labels")
        label_style_btn.clicked.connect(self._open_roll_label_style_dialog)
        layout.addRow("", label_style_btn)

        return widget

    def _create_ocr_tab(self):
        """OCR boxes tab for handwriting recognition"""
        widget = QWidget()
        layout = QFormLayout(widget)

        # Enable OCR
        self.check_enable_ocr = QCheckBox("Enable OCR Boxes for Handwriting")
        self.check_enable_ocr.setChecked(False)
        self.check_enable_ocr.toggled.connect(self._request_instant_preview)
        layout.addRow(self.check_enable_ocr)

        layout.addRow(QLabel("<b>--- Name Box ---</b>"))

        self.edit_name_box_label = QLineEdit()
        self.edit_name_box_label.textChanged.connect(self._request_instant_preview)
        layout.addRow("Name Label:", self.edit_name_box_label)

        self.spin_name_box_x = QDoubleSpinBox()
        self.spin_name_box_x.setRange(0, 200)
        self.spin_name_box_x.setSuffix(" mm")
        self.spin_name_box_x.valueChanged.connect(self._request_instant_preview)
        layout.addRow("X Position:", self.spin_name_box_x)

        self.spin_name_box_y = QDoubleSpinBox()
        self.spin_name_box_y.setRange(0, 200)
        self.spin_name_box_y.setSuffix(" mm")
        self.spin_name_box_y.valueChanged.connect(self._request_instant_preview)
        layout.addRow("Y Position:", self.spin_name_box_y)

        self.spin_name_box_width = QDoubleSpinBox()
        self.spin_name_box_width.setRange(10, 200)
        self.spin_name_box_width.setSuffix(" mm")
        self.spin_name_box_width.valueChanged.connect(self._request_instant_preview)
        layout.addRow("Width:", self.spin_name_box_width)

        self.spin_name_box_height = QDoubleSpinBox()
        self.spin_name_box_height.setRange(5, 50)
        self.spin_name_box_height.setSuffix(" mm")
        self.spin_name_box_height.valueChanged.connect(self._request_instant_preview)
        layout.addRow("Height:", self.spin_name_box_height)

        layout.addRow(QLabel("<b>--- Roll Number OCR Box ---</b>"))

        self.edit_roll_ocr_label = QLineEdit()
        self.edit_roll_ocr_label.textChanged.connect(self._request_instant_preview)
        layout.addRow("Roll OCR Label:", self.edit_roll_ocr_label)

        self.spin_roll_ocr_x = QDoubleSpinBox()
        self.spin_roll_ocr_x.setRange(0, 200)
        self.spin_roll_ocr_x.setSuffix(" mm")
        self.spin_roll_ocr_x.valueChanged.connect(self._request_instant_preview)
        layout.addRow("X Position:", self.spin_roll_ocr_x)

        self.spin_roll_ocr_y = QDoubleSpinBox()
        self.spin_roll_ocr_y.setRange(0, 200)
        self.spin_roll_ocr_y.setSuffix(" mm")
        self.spin_roll_ocr_y.valueChanged.connect(self._request_instant_preview)
        layout.addRow("Y Position:", self.spin_roll_ocr_y)

        self.spin_roll_ocr_width = QDoubleSpinBox()
        self.spin_roll_ocr_width.setRange(10, 200)
        self.spin_roll_ocr_width.setSuffix(" mm")
        self.spin_roll_ocr_width.valueChanged.connect(self._request_instant_preview)
        layout.addRow("Width:", self.spin_roll_ocr_width)

        self.spin_roll_ocr_height = QDoubleSpinBox()
        self.spin_roll_ocr_height.setRange(5, 50)
        self.spin_roll_ocr_height.setSuffix(" mm")
        self.spin_roll_ocr_height.valueChanged.connect(self._request_instant_preview)
        layout.addRow("Height:", self.spin_roll_ocr_height)

        layout.addRow(QLabel("<i>OCR boxes for handwritten name & roll number.<br>Requires EasyOCR installation.</i>"))

        return widget

    def _create_questions_tab(self):
        """Questions configuration tab"""
        widget = QWidget()
        layout = QFormLayout(widget)

        self.spin_total_questions = QSpinBox()
        self.spin_total_questions.setRange(1, 500)
        self.spin_total_questions.setValue(160)
        layout.addRow("Total Questions:", self.spin_total_questions)

        self.spin_num_columns = QSpinBox()
        self.spin_num_columns.setRange(1, 8)
        self.spin_num_columns.setValue(4)
        layout.addRow("Number of Columns:", self.spin_num_columns)

        self.spin_options = QSpinBox()
        self.spin_options.setRange(2, 6)
        self.spin_options.setValue(4)
        layout.addRow("Options per Question:", self.spin_options)

        layout.addRow(QLabel("<b>Question Numbering:</b>"))

        self.cb_number_style = QComboBox()
        self.cb_number_style.addItems(["Numeric (1,2,3...)", "Alpha (A,B,C...)", "Roman (I,II,III...)"])
        layout.addRow("Number Style:", self.cb_number_style)

        self.spin_start_number = QSpinBox()
        self.spin_start_number.setRange(1, 100)
        self.spin_start_number.setValue(1)
        layout.addRow("Start Number:", self.spin_start_number)

        # Auto-calculated info
        self.label_questions_info = QLabel()
        layout.addRow("Questions/Column:", self.label_questions_info)

        self.spin_total_questions.valueChanged.connect(self._update_question_info)
        self.spin_num_columns.valueChanged.connect(self._update_question_info)
        self._update_question_info()

        return widget

    def _create_sections_tab(self):
        """Sections tab for dividing questions"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.check_show_sections = QCheckBox("Enable Section Divisions")
        layout.addWidget(self.check_show_sections)

        info = QLabel("<i>Divide questions into named sections (e.g., Physics, Chemistry, Maths)</i>")
        layout.addWidget(info)

        # Section editor
        self.section_list = QListWidget()
        layout.addWidget(QLabel("Sections:"))
        layout.addWidget(self.section_list)

        btn_layout = QHBoxLayout()
        btn_add_section = QPushButton("Add Section")
        btn_add_section.clicked.connect(self._add_section)
        btn_remove_section = QPushButton("Remove Section")
        btn_remove_section.clicked.connect(self._remove_section)
        btn_layout.addWidget(btn_add_section)
        btn_layout.addWidget(btn_remove_section)
        layout.addLayout(btn_layout)

        self.check_section_colors = QCheckBox("Use Section Colors")
        layout.addWidget(self.check_section_colors)

        layout.addStretch()

        return widget

    def _create_question_blocks_tab(self):
        """Question Blocks tab for advanced question types (Phase 2)"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.check_enable_advanced_blocks = QCheckBox("Enable Advanced Question Blocks")
        layout.addWidget(self.check_enable_advanced_blocks)

        info = QLabel("<i>Define different question block types: MCQ, Numerical, Alphanumeric, Matrix Matching</i>")
        layout.addWidget(info)

        warning = QLabel("<b>Note:</b> When enabled, legacy question detection is disabled. "
                        "You must define at least one block covering all questions.")
        warning.setWordWrap(True)
        warning.setStyleSheet("color: #856404; background-color: #fff3cd; padding: 8px; border-radius: 4px;")
        layout.addWidget(warning)

        # Question blocks list
        self.blocks_list = QListWidget()
        layout.addWidget(QLabel("Question Blocks:"))
        layout.addWidget(self.blocks_list)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_add_block = QPushButton("Add Block")
        btn_add_block.clicked.connect(self._add_question_block)
        btn_edit_block = QPushButton("Edit Block")
        btn_edit_block.clicked.connect(self._edit_question_block)
        btn_remove_block = QPushButton("Remove Block")
        btn_remove_block.clicked.connect(self._remove_question_block)
        btn_validate_blocks = QPushButton("Validate Blocks")
        btn_validate_blocks.clicked.connect(self._validate_question_blocks)
        btn_layout.addWidget(btn_add_block)
        btn_layout.addWidget(btn_edit_block)
        btn_layout.addWidget(btn_remove_block)
        btn_layout.addWidget(btn_validate_blocks)
        layout.addLayout(btn_layout)

        # Auto-create button
        btn_auto_create = QPushButton("Auto-Create Default Block")
        btn_auto_create.setToolTip("Create a default GENERAL block covering all questions")
        btn_auto_create.clicked.connect(self._auto_create_default_block)
        layout.addWidget(btn_auto_create)

        layout.addStretch()

        return widget

    def _create_bubbles_tab(self):
        """Bubble customization tab - Answer bubble properties only"""
        widget = QWidget()
        layout = QFormLayout(widget)

        layout.addRow(QLabel("<b>Answer Bubble Appearance:</b>"))

        self.spin_answer_bubble = QDoubleSpinBox()
        self.spin_answer_bubble.setRange(1.0, 10.0)
        self.spin_answer_bubble.setValue(2.5)
        self.spin_answer_bubble.setSuffix(" mm")
        self.spin_answer_bubble.setToolTip("Size of answer option bubbles (A, B, C, D)")
        layout.addRow("  Bubble Size:", self.spin_answer_bubble)

        self.spin_bubble_line = QDoubleSpinBox()
        self.spin_bubble_line.setRange(0.3, 3.0)
        self.spin_bubble_line.setValue(0.8)
        self.spin_bubble_line.setSingleStep(0.1)
        self.spin_bubble_line.setSuffix(" pt")
        self.spin_bubble_line.setToolTip("Thickness of bubble outline")
        layout.addRow("  Line Width:", self.spin_bubble_line)

        self.cb_bubble_style = QComboBox()
        self.cb_bubble_style.addItems(["Circled (with letter)", "Plain Circle", "Square", "Diamond"])
        self.cb_bubble_style.setToolTip("Visual style of bubbles")
        layout.addRow("  Bubble Style:", self.cb_bubble_style)

        self.check_sample_filled = QCheckBox("Show Sample Filled Bubble")
        self.check_sample_filled.setToolTip("Display first bubble filled as example")
        layout.addRow(self.check_sample_filled)

        layout.addRow(QLabel("<b>Answer Bubble Spacing:</b>"))

        self.spin_bubble_h = QDoubleSpinBox()
        self.spin_bubble_h.setRange(2.0, 30.0)
        self.spin_bubble_h.setValue(6.0)
        self.spin_bubble_h.setSuffix(" mm")
        self.spin_bubble_h.setToolTip("Horizontal space between answer options (A to B to C)")
        layout.addRow("  Between Options (H):", self.spin_bubble_h)

        self.spin_bubble_v = QDoubleSpinBox()
        self.spin_bubble_v.setRange(2.0, 30.0)
        self.spin_bubble_v.setValue(5.5)
        self.spin_bubble_v.setSuffix(" mm")
        self.spin_bubble_v.setToolTip("Base vertical spacing between questions")
        layout.addRow("  Between Questions (V):", self.spin_bubble_v)

        layout.addRow(QLabel("<i>Note: For advanced positioning, use Layout tab</i>"))

        # ADVANCED FEATURES (Industrial Grade)
        layout.addRow(QLabel(""))
        layout.addRow(QLabel("<b>Advanced Label Configuration:</b>"))

        # Answer Label Style Button
        answer_label_style_btn = QPushButton("Customize Answer Labels (A,B,C,D)")
        answer_label_style_btn.setToolTip("Adjust color, opacity, font size, and position of answer option labels")
        answer_label_style_btn.clicked.connect(self._open_answer_label_style_dialog)
        layout.addRow("", answer_label_style_btn)

        return widget

    def _create_fonts_tab(self):
        """Font customization tab"""
        widget = QWidget()
        layout = QFormLayout(widget)

        self.cb_font_family = QComboBox()
        self.cb_font_family.addItems(["Helvetica", "Times-Roman", "Courier"])
        layout.addRow("Font Family:", self.cb_font_family)

        self.check_font_bold = QCheckBox("Use Bold Font")
        self.check_font_bold.setChecked(True)
        layout.addRow(self.check_font_bold)

        layout.addRow(QLabel("<b>Font Sizes:</b>"))

        self.spin_font_title = QSpinBox()
        self.spin_font_title.setRange(8, 32)
        self.spin_font_title.setValue(16)
        layout.addRow("  Title:", self.spin_font_title)

        self.spin_font_header = QSpinBox()
        self.spin_font_header.setRange(8, 24)
        self.spin_font_header.setValue(14)
        layout.addRow("  Header:", self.spin_font_header)

        self.spin_font_normal = QSpinBox()
        self.spin_font_normal.setRange(6, 16)
        self.spin_font_normal.setValue(10)
        layout.addRow("  Normal:", self.spin_font_normal)

        self.spin_font_small = QSpinBox()
        self.spin_font_small.setRange(5, 12)
        self.spin_font_small.setValue(8)
        layout.addRow("  Small:", self.spin_font_small)

        self.spin_font_tiny = QSpinBox()
        self.spin_font_tiny.setRange(4, 10)
        self.spin_font_tiny.setValue(7)
        layout.addRow("  Tiny:", self.spin_font_tiny)

        return widget

    def _create_colors_tab(self):
        """Color customization tab"""
        widget = QWidget()
        layout = QFormLayout(widget)

        layout.addRow(QLabel("<b>Main Colors:</b>"))

        # Border color
        border_layout = QHBoxLayout()
        self.edit_border_color = QLineEdit("#000000")
        btn_border_color = QPushButton("Pick...")
        btn_border_color.clicked.connect(lambda: self._pick_color(self.edit_border_color))
        border_layout.addWidget(self.edit_border_color)
        border_layout.addWidget(btn_border_color)
        layout.addRow("Border Color:", border_layout)

        # Text color
        text_layout = QHBoxLayout()
        self.edit_text_color = QLineEdit("#000000")
        btn_text_color = QPushButton("Pick...")
        btn_text_color.clicked.connect(lambda: self._pick_color(self.edit_text_color))
        text_layout.addWidget(self.edit_text_color)
        text_layout.addWidget(btn_text_color)
        layout.addRow("Text Color:", text_layout)

        # Bubble color
        bubble_layout = QHBoxLayout()
        self.edit_bubble_color = QLineEdit("#000000")
        btn_bubble_color = QPushButton("Pick...")
        btn_bubble_color.clicked.connect(lambda: self._pick_color(self.edit_bubble_color))
        bubble_layout.addWidget(self.edit_bubble_color)
        bubble_layout.addWidget(btn_bubble_color)
        layout.addRow("Bubble Color:", bubble_layout)

        layout.addRow(QLabel("<i>Tip: Black is best for scanning</i>"))

        return widget

    def _create_layout_tab(self):
        """Layout and visual style tab - ADVANCED POSITIONING ONLY"""
        widget = QWidget()
        layout = QFormLayout(widget)

        layout.addRow(QLabel("<b>Questions Area Margins (All 4 Sides):</b>"))

        self.spin_questions_area_left = QDoubleSpinBox()
        self.spin_questions_area_left.setRange(0.0, 50.0)
        self.spin_questions_area_left.setValue(0.0)
        self.spin_questions_area_left.setSingleStep(0.5)
        self.spin_questions_area_left.setSuffix(" mm")
        self.spin_questions_area_left.setToolTip("Push entire questions area from left edge")
        layout.addRow("  ← Left:", self.spin_questions_area_left)

        self.spin_questions_area_right = QDoubleSpinBox()
        self.spin_questions_area_right.setRange(0.0, 50.0)
        self.spin_questions_area_right.setValue(0.0)
        self.spin_questions_area_right.setSingleStep(0.5)
        self.spin_questions_area_right.setSuffix(" mm")
        self.spin_questions_area_right.setToolTip("Reduce questions area from right edge")
        layout.addRow("  → Right:", self.spin_questions_area_right)

        self.spin_questions_area_top = QDoubleSpinBox()
        self.spin_questions_area_top.setRange(0.0, 50.0)
        self.spin_questions_area_top.setValue(0.0)
        self.spin_questions_area_top.setSingleStep(0.5)
        self.spin_questions_area_top.setSuffix(" mm")
        self.spin_questions_area_top.setToolTip("Additional space from top")
        layout.addRow("  Top:", self.spin_questions_area_top)

        self.spin_questions_area_bottom = QDoubleSpinBox()
        self.spin_questions_area_bottom.setRange(0.0, 50.0)
        self.spin_questions_area_bottom.setValue(0.0)
        self.spin_questions_area_bottom.setSingleStep(0.5)
        self.spin_questions_area_bottom.setSuffix(" mm")
        self.spin_questions_area_bottom.setToolTip("Reserve space at bottom")
        layout.addRow("  Bottom:", self.spin_questions_area_bottom)

        layout.addRow(QLabel("<b>Fine-Tune Positioning:</b>"))

        self.spin_questions_start_y = QDoubleSpinBox()
        self.spin_questions_start_y.setRange(30.0, 100.0)
        self.spin_questions_start_y.setValue(55.0)
        self.spin_questions_start_y.setSuffix(" mm")
        self.spin_questions_start_y.setToolTip("Vertical position where questions begin (from header)")
        layout.addRow("  Start from Top:", self.spin_questions_start_y)

        self.spin_question_to_bubble = QDoubleSpinBox()
        self.spin_question_to_bubble.setRange(3.0, 20.0)
        self.spin_question_to_bubble.setValue(6.0)
        self.spin_question_to_bubble.setSingleStep(0.5)
        self.spin_question_to_bubble.setSuffix(" mm")
        self.spin_question_to_bubble.setToolTip("Gap: 1.___A (small) vs 1.      A (large)")
        layout.addRow("  Number → Bubble:", self.spin_question_to_bubble)

        self.spin_row_gap = QDoubleSpinBox()
        self.spin_row_gap.setRange(0.0, 10.0)
        self.spin_row_gap.setValue(0.0)
        self.spin_row_gap.setSingleStep(0.5)
        self.spin_row_gap.setSuffix(" mm")
        self.spin_row_gap.setToolTip("Extra vertical space between question rows")
        layout.addRow("  Extra Row Gap:", self.spin_row_gap)

        self.spin_column_spacing = QDoubleSpinBox()
        self.spin_column_spacing.setRange(0.0, 20.0)
        self.spin_column_spacing.setValue(0.0)
        self.spin_column_spacing.setSingleStep(0.5)
        self.spin_column_spacing.setSuffix(" mm")
        self.spin_column_spacing.setToolTip("Extra horizontal space between columns")
        layout.addRow("  Extra Column Gap:", self.spin_column_spacing)

        layout.addRow(QLabel("<i>💡 These are ADVANCED controls. Basic bubble spacing is in Bubbles tab.</i>"))

        layout.addRow(QLabel("<b>Borders:</b>"))

        self.spin_border_width = QDoubleSpinBox()
        self.spin_border_width.setRange(0.5, 10.0)
        self.spin_border_width.setValue(2.0)
        self.spin_border_width.setSuffix(" pt")
        layout.addRow("Main Border:", self.spin_border_width)

        self.spin_header_border = QDoubleSpinBox()
        self.spin_header_border.setRange(0.5, 10.0)
        self.spin_header_border.setValue(1.5)
        self.spin_header_border.setSuffix(" pt")
        layout.addRow("Header Border:", self.spin_header_border)

        layout.addRow(QLabel("<b>Grid Lines:</b>"))

        self.check_grid_lines = QCheckBox("Show Grid Lines between questions")
        layout.addRow(self.check_grid_lines)

        self.spin_grid_width = QDoubleSpinBox()
        self.spin_grid_width.setRange(0.1, 2.0)
        self.spin_grid_width.setValue(0.3)
        self.spin_grid_width.setSuffix(" pt")
        layout.addRow("Grid Line Width:", self.spin_grid_width)

        grid_color_layout = QHBoxLayout()
        self.edit_grid_color = QLineEdit("#CCCCCC")
        btn_grid_color = QPushButton("Pick...")
        btn_grid_color.clicked.connect(lambda: self._pick_color(self.edit_grid_color))
        grid_color_layout.addWidget(self.edit_grid_color)
        grid_color_layout.addWidget(btn_grid_color)
        layout.addRow("Grid Color:", grid_color_layout)

        return widget

    def _create_extras_tab(self):
        """Extra features tab"""
        widget = QWidget()
        layout = QFormLayout(widget)

        layout.addRow(QLabel("<b>Instructions:</b>"))

        self.check_instructions = QCheckBox("Show Instructions")
        layout.addRow(self.check_instructions)

        self.edit_instructions = QTextEdit()
        self.edit_instructions.setMaximumHeight(60)
        self.edit_instructions.setPlainText("Use HB pencil only. Fill bubbles completely. No marks outside bubbles.")
        layout.addRow("Instructions Text:", self.edit_instructions)

        self.cb_instructions_pos = QComboBox()
        self.cb_instructions_pos.addItems(["Top", "Bottom"])
        layout.addRow("Position:", self.cb_instructions_pos)

        layout.addRow(QLabel("<b>Footer:</b>"))

        self.check_footer = QCheckBox("Show Footer")
        self.check_footer.setChecked(True)
        layout.addRow(self.check_footer)

        self.edit_footer = QLineEdit()
        layout.addRow("Custom Footer Text:", self.edit_footer)

        self.check_sheet_number = QCheckBox("Show Sheet Number")
        self.check_sheet_number.setChecked(True)
        layout.addRow(self.check_sheet_number)

        layout.addRow(QLabel("<b>Barcode:</b>"))

        self.check_barcode = QCheckBox("Show Barcode/ID")
        layout.addRow(self.check_barcode)

        self.edit_barcode_prefix = QLineEdit("OMR")
        layout.addRow("Barcode Prefix:", self.edit_barcode_prefix)

        return widget

    def _create_advanced_tab(self):
        """Advanced features tab"""
        widget = QWidget()
        layout = QFormLayout(widget)

        self.check_alignment_marks = QCheckBox("Show Alignment Marks (corner markers)")
        layout.addRow(self.check_alignment_marks)

        self.check_timing_marks = QCheckBox("Show Timing Marks (for auto-detection)")
        layout.addRow(self.check_timing_marks)

        self.edit_watermark = QLineEdit()
        layout.addRow("Watermark Text (optional):", self.edit_watermark)

        self.check_duplicate_protection = QCheckBox("Add Unique Sheet ID")
        layout.addRow(self.check_duplicate_protection)

        layout.addRow(QLabel("<i>These features help with automated scanning</i>"))

        return widget

    def _create_preview_panel(self):
        """Create preview panel with zoom controls"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Title and zoom controls
        header_layout = QHBoxLayout()

        title = QLabel("⚡ INSTANT Live Preview - Updates as you type!")
        title.setStyleSheet("font-size: 16pt; font-weight: bold; color: #0D6EFD; padding: 10px;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Zoom controls
        zoom_layout = QHBoxLayout()

        btn_zoom_out = QPushButton("🔍−")
        btn_zoom_out.setToolTip("Zoom Out (Ctrl+- or Mouse Wheel)")
        btn_zoom_out.clicked.connect(self._zoom_out)
        btn_zoom_out.setFixedSize(40, 40)
        btn_zoom_out.setStyleSheet("font-size: 18pt; font-weight: bold;")

        self.label_zoom = QLabel("100%")
        self.label_zoom.setStyleSheet("font-size: 14pt; font-weight: bold; min-width: 60px;")
        self.label_zoom.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_zoom_in = QPushButton("🔍+")
        btn_zoom_in.setToolTip("Zoom In (Ctrl++ or Mouse Wheel)")
        btn_zoom_in.clicked.connect(self._zoom_in)
        btn_zoom_in.setFixedSize(40, 40)
        btn_zoom_in.setStyleSheet("font-size: 18pt; font-weight: bold;")

        btn_zoom_reset = QPushButton("⊡")
        btn_zoom_reset.setToolTip("Reset Zoom (Ctrl+0)")
        btn_zoom_reset.clicked.connect(self._zoom_reset)
        btn_zoom_reset.setFixedSize(40, 40)
        btn_zoom_reset.setStyleSheet("font-size: 18pt; font-weight: bold;")

        btn_zoom_fit = QPushButton("⇱")
        btn_zoom_fit.setToolTip("Fit to Window")
        btn_zoom_fit.clicked.connect(self._zoom_fit)
        btn_zoom_fit.setFixedSize(40, 40)
        btn_zoom_fit.setStyleSheet("font-size: 18pt; font-weight: bold;")

        zoom_layout.addWidget(btn_zoom_out)
        zoom_layout.addWidget(self.label_zoom)
        zoom_layout.addWidget(btn_zoom_in)
        zoom_layout.addWidget(btn_zoom_reset)
        zoom_layout.addWidget(btn_zoom_fit)

        header_layout.addLayout(zoom_layout)

        layout.addLayout(header_layout)

        # Custom scroll area class for wheel zoom
        class ZoomableScrollArea(QScrollArea):
            def __init__(self, parent_dialog):
                super().__init__()
                self.parent_dialog = parent_dialog
                self.setMouseTracking(True)

            def wheelEvent(self, event):
                # Ctrl+Wheel for zooming
                if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                    # Get cursor position relative to the scroll area
                    cursor_pos = event.position()

                    # Zoom in/out based on wheel direction
                    if event.angleDelta().y() > 0:
                        self.parent_dialog._zoom_at_position(cursor_pos, zoom_in=True)
                    else:
                        self.parent_dialog._zoom_at_position(cursor_pos, zoom_in=False)
                else:
                    # Normal scroll behavior
                    super().wheelEvent(event)

            def mousePressEvent(self, event):
                if event.button() == Qt.MouseButton.MiddleButton:
                    self.parent_dialog.is_panning = True
                    self.parent_dialog.pan_start_pos = event.pos()
                    self.setCursor(Qt.CursorShape.ClosedHandCursor)
                else:
                    super().mousePressEvent(event)

            def mouseMoveEvent(self, event):
                if self.parent_dialog.is_panning and self.parent_dialog.pan_start_pos:
                    delta = event.pos() - self.parent_dialog.pan_start_pos
                    self.parent_dialog.pan_start_pos = event.pos()

                    h_bar = self.horizontalScrollBar()
                    v_bar = self.verticalScrollBar()

                    h_bar.setValue(h_bar.value() - delta.x())
                    v_bar.setValue(v_bar.value() - delta.y())
                else:
                    super().mouseMoveEvent(event)

            def mouseReleaseEvent(self, event):
                if event.button() == Qt.MouseButton.MiddleButton:
                    self.parent_dialog.is_panning = False
                    self.parent_dialog.pan_start_pos = None
                    self.setCursor(Qt.CursorShape.ArrowCursor)
                else:
                    super().mouseReleaseEvent(event)

        # Preview area with scroll
        self.preview_label = QLabel("⏳ Generating initial preview...")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("border: 2px solid #DEE2E6; background: #F8F9FA; min-height: 800px;")
        self.preview_label.setScaledContents(False)

        self.scroll_area = ZoomableScrollArea(self)
        self.scroll_area.setWidget(self.preview_label)
        self.scroll_area.setWidgetResizable(False)  # Don't resize widget, allow scrolling
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.scroll_area)

        info_label = QLabel("💡 Tip: Ctrl+Wheel to zoom at cursor | Middle-click to pan")
        info_label.setStyleSheet("color: #6c757d; font-size: 10pt; padding: 5px;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)

        return panel

    # ===== HELPER METHODS =====

    def _update_question_info(self):
        """Update questions per column info"""
        total = self.spin_total_questions.value()
        cols = self.spin_num_columns.value()
        per_col = (total + cols - 1) // cols
        self.label_questions_info.setText(f"{per_col} questions per column")

    def _request_instant_preview(self):
        """Request instant preview update (with debouncing)"""
        if self.is_generating_preview:
            self.preview_pending = True
            return

        # Restart timer (debounce - wait 800ms after last change)
        self.preview_timer.stop()
        self.preview_timer.start(800)  # 800ms delay

    def _do_instant_preview(self):
        """Actually generate the instant preview"""
        if self.is_generating_preview:
            self.preview_pending = True
            return

        self.is_generating_preview = True
        self.preview_pending = False

        try:
            self._update_config_from_ui()

            # Update status
            self.preview_label.setText("⏳ Generating preview...")
            QApplication.processEvents()  # Force UI update

            # Generate preview PDF
            temp_pdf = "temp_ultra_preview.pdf"
            generator = UltraOMRGenerator(self.config)
            generator.generate_pdf(temp_pdf, num_sheets=1)

            # Convert to image
            import fitz
            pdf = fitz.open(temp_pdf)
            page = pdf[0]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)

            # Convert to QPixmap
            img_data = pix.tobytes("ppm")
            qimg = QImage.fromData(img_data)
            pixmap = QPixmap.fromImage(qimg)

            # Store original for zooming
            self.original_pixmap = pixmap

            # Apply current zoom
            self._apply_zoom()

            pdf.close()

        except Exception as e:
            self.preview_label.setText(f"Preview Error:\n{str(e)}")
            print(f"Preview error: {e}")

        finally:
            self.is_generating_preview = False

            # If another preview was requested while generating, generate it now
            if self.preview_pending:
                self.preview_pending = False
                QTimer.singleShot(100, self._do_instant_preview)

    def _apply_zoom(self):
        """Apply current zoom level to preview"""
        if self.original_pixmap is None:
            return

        # Calculate scaled size
        scale_factor = self.zoom_level / 100.0
        new_width = int(self.original_pixmap.width() * scale_factor)
        new_height = int(self.original_pixmap.height() * scale_factor)

        # Scale pixmap
        scaled = self.original_pixmap.scaled(
            new_width, new_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.preview_label.setPixmap(scaled)
        self.preview_label.adjustSize()

        # Update zoom label
        self.label_zoom.setText(f"{self.zoom_level}%")

    def _zoom_in(self):
        """Zoom in (increase by 25%)"""
        self.zoom_level = min(400, self.zoom_level + 25)
        self._apply_zoom()

    def _zoom_out(self):
        """Zoom out (decrease by 25%)"""
        self.zoom_level = max(25, self.zoom_level - 25)
        self._apply_zoom()

    def _zoom_reset(self):
        """Reset zoom to 100%"""
        self.zoom_level = 100
        self._apply_zoom()

    def _zoom_fit(self):
        """Fit to window"""
        if self.original_pixmap is None:
            return

        # Get available space
        available_width = self.scroll_area.width() - 20
        available_height = self.scroll_area.height() - 20

        # Calculate zoom to fit
        width_ratio = (available_width / self.original_pixmap.width()) * 100
        height_ratio = (available_height / self.original_pixmap.height()) * 100

        self.zoom_level = int(min(width_ratio, height_ratio))
        self.zoom_level = max(25, min(400, self.zoom_level))  # Clamp between 25% and 400%

        self._apply_zoom()

    def _zoom_at_position(self, cursor_pos, zoom_in=True):
        """Zoom at a specific cursor position"""
        if self.original_pixmap is None:
            return

        # Store old zoom level
        old_zoom = self.zoom_level

        # Update zoom level (smaller increments for smoother wheel zoom)
        if zoom_in:
            self.zoom_level = min(400, self.zoom_level + 10)
        else:
            self.zoom_level = max(25, self.zoom_level - 10)

        # Get scroll bar values before zoom
        h_bar = self.scroll_area.horizontalScrollBar()
        v_bar = self.scroll_area.verticalScrollBar()
        old_h_value = h_bar.value()
        old_v_value = v_bar.value()

        # Get cursor position relative to the image
        cursor_x = cursor_pos.x() + old_h_value
        cursor_y = cursor_pos.y() + old_v_value

        # Apply zoom
        self._apply_zoom()

        # Calculate new scroll positions to keep cursor at same image location
        zoom_ratio = self.zoom_level / old_zoom
        new_h_value = int(cursor_x * zoom_ratio - cursor_pos.x())
        new_v_value = int(cursor_y * zoom_ratio - cursor_pos.y())

        # Set new scroll positions
        h_bar.setValue(new_h_value)
        v_bar.setValue(new_v_value)

    def _connect_instant_preview(self):
        """Connect ALL widgets to instant preview"""
        # Page tab
        self.cb_paper_size.currentIndexChanged.connect(self._request_instant_preview)
        self.cb_orientation.currentIndexChanged.connect(self._request_instant_preview)
        self.spin_margin_left.valueChanged.connect(self._request_instant_preview)
        self.spin_margin_right.valueChanged.connect(self._request_instant_preview)
        self.spin_margin_top.valueChanged.connect(self._request_instant_preview)
        self.spin_margin_bottom.valueChanged.connect(self._request_instant_preview)

        # Header tab
        self.edit_institution.textChanged.connect(self._request_instant_preview)
        self.edit_exam_title.textChanged.connect(self._request_instant_preview)
        self.edit_exam_code.textChanged.connect(self._request_instant_preview)
        self.check_show_logo.stateChanged.connect(self._request_instant_preview)
        self.edit_logo_path.textChanged.connect(self._request_instant_preview)
        self.check_name.stateChanged.connect(self._request_instant_preview)
        self.check_section.stateChanged.connect(self._request_instant_preview)
        self.check_date.stateChanged.connect(self._request_instant_preview)
        self.check_roll.stateChanged.connect(self._request_instant_preview)
        self.check_subject.stateChanged.connect(self._request_instant_preview)
        self.check_time.stateChanged.connect(self._request_instant_preview)
        self.check_invigilator.stateChanged.connect(self._request_instant_preview)

        # Roll tab
        self.edit_roll_label.textChanged.connect(self._request_instant_preview)
        self.spin_roll_rows.valueChanged.connect(self._request_instant_preview)
        self.spin_roll_cols.valueChanged.connect(self._request_instant_preview)
        self.spin_roll_bubble_size.valueChanged.connect(self._request_instant_preview)
        self.spin_roll_spacing_h.valueChanged.connect(self._request_instant_preview)
        self.spin_roll_spacing_v.valueChanged.connect(self._request_instant_preview)
        self.spin_roll_pos_x.valueChanged.connect(self._request_instant_preview)
        self.spin_roll_pos_y.valueChanged.connect(self._request_instant_preview)

        # Questions tab
        self.spin_total_questions.valueChanged.connect(self._request_instant_preview)
        self.spin_num_columns.valueChanged.connect(self._request_instant_preview)
        self.spin_options.valueChanged.connect(self._request_instant_preview)
        self.cb_number_style.currentIndexChanged.connect(self._request_instant_preview)
        self.spin_start_number.valueChanged.connect(self._request_instant_preview)

        # Sections tab
        self.check_show_sections.stateChanged.connect(self._request_instant_preview)
        self.check_section_colors.stateChanged.connect(self._request_instant_preview)

        # Bubbles tab
        self.spin_answer_bubble.valueChanged.connect(self._request_instant_preview)
        self.spin_bubble_line.valueChanged.connect(self._request_instant_preview)
        self.cb_bubble_style.currentIndexChanged.connect(self._request_instant_preview)
        self.check_sample_filled.stateChanged.connect(self._request_instant_preview)
        self.spin_bubble_h.valueChanged.connect(self._request_instant_preview)
        self.spin_bubble_v.valueChanged.connect(self._request_instant_preview)

        # Fonts tab
        self.cb_font_family.currentIndexChanged.connect(self._request_instant_preview)
        self.check_font_bold.stateChanged.connect(self._request_instant_preview)
        self.spin_font_title.valueChanged.connect(self._request_instant_preview)
        self.spin_font_header.valueChanged.connect(self._request_instant_preview)
        self.spin_font_normal.valueChanged.connect(self._request_instant_preview)
        self.spin_font_small.valueChanged.connect(self._request_instant_preview)
        self.spin_font_tiny.valueChanged.connect(self._request_instant_preview)

        # Colors tab
        self.edit_border_color.textChanged.connect(self._request_instant_preview)
        self.edit_text_color.textChanged.connect(self._request_instant_preview)
        self.edit_bubble_color.textChanged.connect(self._request_instant_preview)

        # Layout tab
        self.spin_questions_area_left.valueChanged.connect(self._request_instant_preview)
        self.spin_questions_area_right.valueChanged.connect(self._request_instant_preview)
        self.spin_questions_area_top.valueChanged.connect(self._request_instant_preview)
        self.spin_questions_area_bottom.valueChanged.connect(self._request_instant_preview)
        self.spin_questions_start_y.valueChanged.connect(self._request_instant_preview)
        self.spin_question_to_bubble.valueChanged.connect(self._request_instant_preview)
        self.spin_row_gap.valueChanged.connect(self._request_instant_preview)
        self.spin_column_spacing.valueChanged.connect(self._request_instant_preview)
        self.spin_border_width.valueChanged.connect(self._request_instant_preview)
        self.spin_header_border.valueChanged.connect(self._request_instant_preview)
        self.check_grid_lines.stateChanged.connect(self._request_instant_preview)
        self.spin_grid_width.valueChanged.connect(self._request_instant_preview)
        self.edit_grid_color.textChanged.connect(self._request_instant_preview)

        # Extras tab
        self.check_instructions.stateChanged.connect(self._request_instant_preview)
        self.edit_instructions.textChanged.connect(self._request_instant_preview)
        self.cb_instructions_pos.currentIndexChanged.connect(self._request_instant_preview)
        self.check_footer.stateChanged.connect(self._request_instant_preview)
        self.edit_footer.textChanged.connect(self._request_instant_preview)
        self.check_sheet_number.stateChanged.connect(self._request_instant_preview)
        self.check_barcode.stateChanged.connect(self._request_instant_preview)
        self.edit_barcode_prefix.textChanged.connect(self._request_instant_preview)

        # Advanced tab
        self.check_alignment_marks.stateChanged.connect(self._request_instant_preview)
        self.check_timing_marks.stateChanged.connect(self._request_instant_preview)
        self.edit_watermark.textChanged.connect(self._request_instant_preview)
        self.check_duplicate_protection.stateChanged.connect(self._request_instant_preview)

    def _browse_logo(self):
        """Browse for logo file"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Logo Image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if filename:
            self.edit_logo_path.setText(filename)

    def _pick_color(self, line_edit):
        """Pick a color"""
        color = QColorDialog.getColor()
        if color.isValid():
            line_edit.setText(color.name())

    def _add_section(self):
        """Add a section"""
        name, ok = QInputDialog.getText(self, "Add Section", "Section Name:")
        if ok and name:
            questions, ok = QInputDialog.getInt(self, "Add Section", "Number of Questions:", 40, 1, 500)
            if ok:
                self.section_list.addItem(f"{name} ({questions} questions)")

    def _remove_section(self):
        """Remove selected section"""
        current = self.section_list.currentRow()
        if current >= 0:
            self.section_list.takeItem(current)

    def _add_question_block(self):
        """Add a question block"""
        dialog = QuestionBlockEditorDialog(self.config.total_questions, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            block = dialog.get_block()
            self.config.question_blocks.append(block)
            self._refresh_blocks_list()

    def _edit_question_block(self):
        """Edit selected question block"""
        current = self.blocks_list.currentRow()
        if current >= 0 and current < len(self.config.question_blocks):
            block = self.config.question_blocks[current]
            dialog = QuestionBlockEditorDialog(self.config.total_questions, block, parent=self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.config.question_blocks[current] = dialog.get_block()
                self._refresh_blocks_list()

    def _remove_question_block(self):
        """Remove selected question block"""
        current = self.blocks_list.currentRow()
        if current >= 0 and current < len(self.config.question_blocks):
            del self.config.question_blocks[current]
            self._refresh_blocks_list()

    def _validate_question_blocks(self):
        """Validate question blocks for gaps and overlaps"""
        if not self.config.question_blocks:
            QMessageBox.warning(self, "No Blocks", "No question blocks defined. Add at least one block.")
            return

        # Check for gaps and overlaps
        covered = set()
        overlaps = []
        for i, block in enumerate(self.config.question_blocks):
            block_range = set(range(block.start_question, block.end_question + 1))
            overlap = covered & block_range
            if overlap:
                overlaps.append(f"Block {i+1} overlaps with previous blocks at questions: {sorted(overlap)}")
            covered |= block_range

        # Check coverage
        all_questions = set(range(1, self.config.total_questions + 1))
        missing = all_questions - covered

        messages = []
        if overlaps:
            messages.append("<b>Overlaps Found:</b><br>" + "<br>".join(overlaps))
        if missing:
            messages.append(f"<b>Missing Questions:</b> {sorted(missing)}")

        if messages:
            QMessageBox.warning(self, "Validation Issues", "<br><br>".join(messages))
        else:
            QMessageBox.information(self, "Validation Success",
                f"All {self.config.total_questions} questions are covered with no overlaps!")

    def _auto_create_default_block(self):
        """Auto-create a default GENERAL block covering all questions"""
        reply = QMessageBox.question(self, "Auto-Create Block",
            f"Create a default GENERAL (MCQ) block covering questions 1-{self.config.total_questions}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            block = QuestionBlock(
                block_type=QuestionBlockType.GENERAL,
                start_question=1,
                end_question=self.config.total_questions,
                x=10.0,
                y=60.0,
                width=190.0,
                height=230.0,
                config={'options_per_question': self.config.options_per_question}
            )
            self.config.question_blocks.append(block)
            self._refresh_blocks_list()
            QMessageBox.information(self, "Success",
                f"Created default GENERAL block for questions 1-{self.config.total_questions}")

    def _refresh_blocks_list(self):
        """Refresh the question blocks list widget"""
        self.blocks_list.clear()
        for block in self.config.question_blocks:
            label = f"{block.block_type.value.upper()}: Q{block.start_question}-{block.end_question} ({block.num_questions} questions)"
            self.blocks_list.addItem(label)

    def _open_roll_grid_dialog(self):
        """Open dialog to configure custom roll number grid"""
        # Using the SIMPLE version with QLineEdit widgets (no table editing issues!)
        from roll_grid_simple import SimpleRollGridDialog

        # Debug: Check config before dialog
        print(f"[DEBUG] Before dialog - Custom grid enabled: {self.config.enable_custom_roll_grid}")
        print(f"[DEBUG] Before dialog - Row configs: {len(self.config.roll_row_configs) if self.config.roll_row_configs else 0}")

        dialog = SimpleRollGridDialog(self.config, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Config was updated in dialog
            print(f"[DEBUG] After dialog - Custom grid enabled: {self.config.enable_custom_roll_grid}")
            print(f"[DEBUG] After dialog - Row configs: {len(self.config.roll_row_configs) if self.config.roll_row_configs else 0}")

            if self.config.enable_custom_roll_grid and self.config.roll_row_configs:
                print("[DEBUG] Custom roll grid configuration:")
                for row_config in self.config.roll_row_configs:
                    print(f"  Row {row_config.row_index}: {row_config.character_set} ({row_config.num_columns} chars)")

            # Force preview update with the new configuration
            self._update_preview()

            QMessageBox.information(self, "Success",
                f"Custom roll number grid configured successfully!\n"
                f"Enabled: {self.config.enable_custom_roll_grid}\n"
                f"Rows: {len(self.config.roll_row_configs) if self.config.roll_row_configs else 0}\n"
                f"Preview has been updated - check the roll number area!")

    def _open_roll_label_style_dialog(self):
        """Open dialog to customize roll number label style"""
        dialog = LabelStyleDialog(self.config.roll_label_style,
                                  "Customize Roll Number Label Style", self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.config.roll_label_style = dialog.get_style()
            self._update_preview()
            QMessageBox.information(self, "Success",
                "Roll number label style updated!\nGenerate PDF to see the changes.")

    def _open_answer_label_style_dialog(self):
        """Open dialog to customize answer label style"""
        dialog = LabelStyleDialog(self.config.answer_label_style,
                                  "Customize Answer Label Style (A,B,C,D)", self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.config.answer_label_style = dialog.get_style()
            self._update_preview()
            QMessageBox.information(self, "Success",
                "Answer label style updated!\nGenerate PDF to see the changes.")

    def _update_config_from_ui(self):
        """Update config from all UI controls"""
        # Page
        self.config.paper_size_name = self.cb_paper_size.currentText()
        self.config.page_size = self.config.paper_sizes[self.config.paper_size_name]
        self.config.orientation = self.cb_orientation.currentText().lower()
        self.config.margin_left = self.spin_margin_left.value()
        self.config.margin_right = self.spin_margin_right.value()
        self.config.margin_top = self.spin_margin_top.value()
        self.config.margin_bottom = self.spin_margin_bottom.value()

        # Header
        self.config.institution_name = self.edit_institution.text()
        self.config.exam_title = self.edit_exam_title.text()
        self.config.exam_code = self.edit_exam_code.text()
        self.config.show_logo = self.check_show_logo.isChecked()
        self.config.logo_path = self.edit_logo_path.text()
        self.config.show_name_field = self.check_name.isChecked()
        self.config.show_section_field = self.check_section.isChecked()
        self.config.show_date_field = self.check_date.isChecked()
        self.config.show_roll_field = self.check_roll.isChecked()
        self.config.show_subject_field = self.check_subject.isChecked()
        self.config.show_time_field = self.check_time.isChecked()
        self.config.show_invigilator_field = self.check_invigilator.isChecked()

        # Roll grid
        self.config.roll_grid_label = self.edit_roll_label.text()
        self.config.roll_grid_rows = self.spin_roll_rows.value()
        self.config.roll_grid_cols = self.spin_roll_cols.value()
        self.config.roll_bubble_size = self.spin_roll_bubble_size.value()
        self.config.roll_bubble_spacing_h = self.spin_roll_spacing_h.value()
        self.config.roll_bubble_spacing_v = self.spin_roll_spacing_v.value()
        self.config.roll_grid_position_x = self.spin_roll_pos_x.value()
        self.config.roll_grid_position_y = self.spin_roll_pos_y.value()

        # Questions
        self.config.total_questions = self.spin_total_questions.value()
        self.config.num_columns = self.spin_num_columns.value()
        self.config.options_per_question = self.spin_options.value()
        self.config.questions_per_column = (self.config.total_questions + self.config.num_columns - 1) // self.config.num_columns
        self.config.start_question_number = self.spin_start_number.value()

        # Sections
        self.config.show_sections = self.check_show_sections.isChecked()
        self.config.section_color_enabled = self.check_section_colors.isChecked()

        # Question positioning
        self.config.questions_start_y = self.spin_questions_start_y.value()
        self.config.column_spacing = self.spin_column_spacing.value()
        self.config.question_row_gap = self.spin_row_gap.value()
        self.config.question_number_to_bubble_gap = self.spin_question_to_bubble.value()
        self.config.questions_area_left_margin = self.spin_questions_area_left.value()
        self.config.questions_area_right_margin = self.spin_questions_area_right.value()
        self.config.questions_area_top_offset = self.spin_questions_area_top.value()
        self.config.questions_area_bottom_margin = self.spin_questions_area_bottom.value()

        # Bubbles
        self.config.answer_bubble_radius = self.spin_answer_bubble.value()
        self.config.bubble_line_width = self.spin_bubble_line.value()

        bubble_styles = ["circled", "plain", "square", "diamond"]
        self.config.bubble_style = bubble_styles[self.cb_bubble_style.currentIndex()]

        self.config.show_sample_filled = self.check_sample_filled.isChecked()
        self.config.bubble_spacing_h = self.spin_bubble_h.value()
        self.config.bubble_spacing_v = self.spin_bubble_v.value()

        # Fonts
        self.config.font_family = self.cb_font_family.currentText()
        self.config.font_bold = self.check_font_bold.isChecked()
        self.config.font_title = self.spin_font_title.value()
        self.config.font_header = self.spin_font_header.value()
        self.config.font_normal = self.spin_font_normal.value()
        self.config.font_small = self.spin_font_small.value()
        self.config.font_tiny = self.spin_font_tiny.value()

        # Colors
        self.config.border_color = self.edit_border_color.text()
        self.config.text_color = self.edit_text_color.text()
        self.config.bubble_color = self.edit_bubble_color.text()

        # Layout
        self.config.border_width = self.spin_border_width.value()
        self.config.header_border_width = self.spin_header_border.value()
        self.config.show_grid_lines = self.check_grid_lines.isChecked()
        self.config.grid_line_width = self.spin_grid_width.value()
        self.config.grid_line_color = self.edit_grid_color.text()

        # Extras
        self.config.show_instructions = self.check_instructions.isChecked()
        self.config.instructions_text = self.edit_instructions.toPlainText()
        self.config.instructions_position = self.cb_instructions_pos.currentText().lower()
        self.config.show_footer = self.check_footer.isChecked()
        self.config.footer_text = self.edit_footer.text()
        self.config.show_sheet_number = self.check_sheet_number.isChecked()
        self.config.show_barcode = self.check_barcode.isChecked()
        self.config.barcode_prefix = self.edit_barcode_prefix.text()

        # Advanced
        self.config.show_alignment_marks = self.check_alignment_marks.isChecked()
        self.config.show_timing_marks = self.check_timing_marks.isChecked()
        self.config.watermark_text = self.edit_watermark.text()
        self.config.duplicate_protection = self.check_duplicate_protection.isChecked()

    def _update_preview(self):
        """Generate and show preview"""
        try:
            self._update_config_from_ui()

            # Generate preview PDF
            temp_pdf = "temp_ultra_preview.pdf"
            generator = UltraOMRGenerator(self.config)
            generator.generate_pdf(temp_pdf, num_sheets=1)

            # Convert to image
            import fitz
            pdf = fitz.open(temp_pdf)
            page = pdf[0]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)

            # Convert to QPixmap
            img_data = pix.tobytes("ppm")
            qimg = QImage.fromData(img_data)
            pixmap = QPixmap.fromImage(qimg)

            # Scale to fit
            scaled = pixmap.scaled(900, 1200, Qt.AspectRatioMode.KeepAspectRatio,
                                  Qt.TransformationMode.SmoothTransformation)
            self.preview_label.setPixmap(scaled)

            pdf.close()

            QMessageBox.information(self, "Preview Updated",
                                  "Preview refreshed successfully!")

        except Exception as e:
            QMessageBox.warning(self, "Preview Error", f"Failed to update preview:\n{str(e)}")
            import traceback
            traceback.print_exc()

    def _generate_pdf(self):
        """Generate final PDF"""
        self._update_config_from_ui()

        filename, _ = QFileDialog.getSaveFileName(
            self, "Save OMR Sheets PDF",
            "ultra_omr_sheets.pdf",
            "PDF Files (*.pdf)"
        )

        if not filename:
            return

        num_sheets, ok = QInputDialog.getInt(
            self, "Number of Sheets",
            "How many sheets to generate?",
            50, 1, 1000
        )

        if not ok:
            return

        try:
            generator = UltraOMRGenerator(self.config)
            generator.generate_pdf(filename, num_sheets)

            QMessageBox.information(
                self, "Success",
                f"Generated {num_sheets} OMR sheets successfully!\n\nSaved to: {filename}"
            )
        except Exception as e:
            QMessageBox.warning(self, "Generation Error",
                              f"Failed to generate PDF:\n{str(e)}")
            import traceback
            traceback.print_exc()

    def _auto_load_last_design(self):
        """Automatically load the last used design on startup

        Returns:
            bool: True if design was loaded, False otherwise
        """
        print("\n[AUTO-LOAD DESIGN] Starting auto-load of last OMR design...")
        settings = get_app_settings()

        if not settings.should_auto_load_design():
            print("[AUTO-LOAD DESIGN] Auto-load is disabled in settings")
            return False

        last_design = settings.get_last_omr_design()
        print(f"[AUTO-LOAD DESIGN] Last design from settings: {last_design}")

        if not last_design:
            print("[AUTO-LOAD DESIGN] No design saved in settings")
            return False

        design_path = Path(last_design)
        if not design_path.exists():
            print(f"[AUTO-LOAD DESIGN] Design file does not exist: {last_design}")
            return False

        print(f"[AUTO-LOAD DESIGN] Design file exists, loading...")
        try:
            self.config = EnhancedOMRConfig.load(str(design_path))
            self.last_design_path = str(design_path)
            print(f"[AUTO-LOAD DESIGN] Successfully auto-loaded: {last_design}")
            return True
        except Exception as e:
            print(f"[AUTO-LOAD DESIGN] Failed to auto-load design: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _save_design(self):
        """Save design configuration"""
        self._update_config_from_ui()

        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Design",
            "ultra_omr_design.json",
            "JSON Files (*.json)"
        )

        if filename:
            try:
                # Save designer config
                self.config.save(filename)
                self.last_design_path = filename

                # ALSO save ExamSettings template for scanner
                self._export_scanner_template(filename)

                # Save to settings for auto-load
                settings = get_app_settings()
                settings.set_last_omr_design(filename)

                QMessageBox.information(
                    self, "Saved",
                    f"Design saved to:\n{filename}\n\n"
                    f"Scanner template also created:\n{filename.replace('.json', '_scanner.json')}"
                )
            except Exception as e:
                QMessageBox.warning(self, "Save Error", str(e))

    def _export_scanner_template(self, design_filename):
        """Export ExamSettings template for scanner from designer config"""
        from config import ExamSettings

        # Create ExamSettings from designer config
        exam_settings = ExamSettings()
        exam_settings.name = self.config.exam_title or "OMR Exam"
        exam_settings.total_questions = self.config.total_questions

        # CRITICAL: ALWAYS use designer's roll grid configuration (rows/cols)
        # These define how many digits the scanner should look for
        exam_settings.roll_grid_rows = self.config.roll_grid_rows
        exam_settings.roll_grid_cols = self.config.roll_grid_cols
        exam_settings.roll_bubble_size = self.config.roll_bubble_size
        exam_settings.roll_bubble_spacing_h = self.config.roll_bubble_spacing_h
        exam_settings.roll_bubble_spacing_v = self.config.roll_bubble_spacing_v

        # Export advanced roll number configuration (INDUSTRIAL GRADE)
        exam_settings.enable_custom_roll_grid = self.config.enable_custom_roll_grid
        exam_settings.roll_row_configs = self.config.roll_row_configs
        exam_settings.roll_label_style = self.config.roll_label_style
        exam_settings.answer_label_style = self.config.answer_label_style

        if self.config.enable_custom_roll_grid:
            print(f"[EXPORT] Custom roll grid ENABLED with {len(self.config.roll_row_configs)} row configs")
            for row_cfg in self.config.roll_row_configs:
                print(f"[EXPORT]   Row {row_cfg.row_index}: {row_cfg.character_set} ({row_cfg.num_columns} cols)")
        else:
            print(f"[EXPORT] Roll grid config from designer: {exam_settings.roll_grid_rows} rows × {exam_settings.roll_grid_cols} cols")

        # Use visual configurator coordinates if available (for position only)
        if hasattr(self.config, 'detection_coordinates') and self.config.detection_coordinates:
            coords = self.config.detection_coordinates

            # Roll grid position coordinates (from visual configurator)
            if 'roll_grid' in coords:
                roll_grid = coords['roll_grid']
                exam_settings.roll_grid_x = roll_grid.get('x', 5.0)
                exam_settings.roll_grid_y = roll_grid.get('y', 25.0)
                exam_settings.roll_grid_width = roll_grid.get('width', 50.0)
                exam_settings.roll_grid_height = roll_grid.get('height', 30.0)
                print(f"[EXPORT] Using visual coordinates: ({exam_settings.roll_grid_x}, {exam_settings.roll_grid_y}) mm")

            # Name OCR configuration
            if 'name_ocr' in coords:
                name_ocr = coords['name_ocr']
                exam_settings.name_box_x = name_ocr.get('x', 70.0)
                exam_settings.name_box_y = name_ocr.get('y', 25.0)
                exam_settings.name_box_width = name_ocr.get('width', 90.0)
                exam_settings.name_box_height = name_ocr.get('height', 8.0)

            # Roll OCR configuration
            if 'roll_ocr' in coords:
                roll_ocr = coords['roll_ocr']
                exam_settings.roll_ocr_box_x = roll_ocr.get('x', 70.0)
                exam_settings.roll_ocr_box_y = roll_ocr.get('y', 35.0)
                exam_settings.roll_ocr_box_width = roll_ocr.get('width', 40.0)
                exam_settings.roll_ocr_box_height = roll_ocr.get('height', 8.0)

        # Save scanner template
        scanner_filename = design_filename.replace('.json', '_scanner.json')
        exam_settings.save_template(scanner_filename)
        print(f"[EXPORT] Scanner template saved: {scanner_filename}")
        print(f"[EXPORT] Template config: {exam_settings.roll_grid_rows} rows, {exam_settings.total_questions} questions")

    def _load_design(self):
        """Load design configuration"""
        # Get last used design directory from settings
        settings = get_app_settings()
        last_design = settings.get_last_omr_design()

        # If no last design, use current directory
        if last_design and Path(last_design).exists():
            last_dir = str(Path(last_design).parent)
        else:
            last_dir = str(Path.cwd())

        filename, _ = QFileDialog.getOpenFileName(
            self, "Load OMR Design",
            last_dir,
            "JSON Files (*.json)"
        )

        if filename:
            try:
                self.config = EnhancedOMRConfig.load(filename)
                self.last_design_path = filename
                self._update_ui_from_config()

                # Save to settings for auto-load
                settings = get_app_settings()
                settings.set_last_omr_design(filename)

                QMessageBox.information(self, "Loaded", "Design loaded successfully!")
            except Exception as e:
                QMessageBox.warning(self, "Load Error", str(e))

    def closeEvent(self, event):
        """Save current design configuration when closing"""
        print("\n[CLOSE] Designer closing, auto-saving configuration...")
        try:
            self._update_config_from_ui()
            print("[CLOSE] Config updated from UI")

            # Auto-save to last design file (silently)
            if self.last_design_path:
                try:
                    print(f"[CLOSE] Saving to existing file: {self.last_design_path}")
                    self.config.save(self.last_design_path)
                    print(f"[CLOSE] Auto-saved design to: {self.last_design_path}")
                except Exception as e:
                    print(f"[CLOSE] Failed to auto-save design: {e}")
            else:
                # Save to default auto-save file
                auto_save_path = Path(".ultra_omr_autosave.json")
                try:
                    print(f"[CLOSE] Saving to auto-save file: {auto_save_path}")
                    self.config.save(str(auto_save_path))

                    settings = get_app_settings()
                    settings.set_last_omr_design(str(auto_save_path))
                    print(f"[CLOSE] Auto-saved design to: {auto_save_path}")
                    print(f"[CLOSE] Saved to settings for next startup")
                except Exception as e:
                    print(f"[CLOSE] Failed to auto-save design: {e}")
                    import traceback
                    traceback.print_exc()

        except Exception as e:
            print(f"[CLOSE] Error during close event: {e}")
            import traceback
            traceback.print_exc()

        event.accept()

    def _update_ui_from_config(self):
        """Update UI from loaded config"""
        # Page
        self.cb_paper_size.setCurrentText(self.config.paper_size_name)
        self.cb_orientation.setCurrentText(self.config.orientation.title())
        self.spin_margin_left.setValue(self.config.margin_left)
        self.spin_margin_right.setValue(self.config.margin_right)
        self.spin_margin_top.setValue(self.config.margin_top)
        self.spin_margin_bottom.setValue(self.config.margin_bottom)

        # Header
        self.edit_institution.setText(self.config.institution_name)
        self.edit_exam_title.setText(self.config.exam_title)
        self.edit_exam_code.setText(self.config.exam_code)
        self.check_show_logo.setChecked(self.config.show_logo)
        self.edit_logo_path.setText(self.config.logo_path)
        self.check_name.setChecked(self.config.show_name_field)
        self.check_section.setChecked(self.config.show_section_field)
        self.check_date.setChecked(self.config.show_date_field)
        self.check_roll.setChecked(self.config.show_roll_field)
        self.check_subject.setChecked(self.config.show_subject_field)
        self.check_time.setChecked(self.config.show_time_field)
        self.check_invigilator.setChecked(self.config.show_invigilator_field)

        # Roll grid
        self.edit_roll_label.setText(self.config.roll_grid_label)
        self.spin_roll_rows.setValue(self.config.roll_grid_rows)
        self.spin_roll_cols.setValue(self.config.roll_grid_cols)
        self.spin_roll_bubble_size.setValue(self.config.roll_bubble_size)
        self.spin_roll_spacing_h.setValue(self.config.roll_bubble_spacing_h)
        self.spin_roll_spacing_v.setValue(self.config.roll_bubble_spacing_v)
        self.spin_roll_pos_x.setValue(self.config.roll_grid_position_x)
        self.spin_roll_pos_y.setValue(self.config.roll_grid_position_y)

        # Questions
        self.spin_total_questions.setValue(self.config.total_questions)
        self.spin_num_columns.setValue(self.config.num_columns)
        self.spin_options.setValue(self.config.options_per_question)
        self.spin_start_number.setValue(self.config.start_question_number)

        # Sections
        self.check_show_sections.setChecked(self.config.show_sections)
        self.check_section_colors.setChecked(self.config.section_color_enabled)

        # Bubbles
        self.spin_answer_bubble.setValue(self.config.answer_bubble_radius)
        self.spin_bubble_line.setValue(self.config.bubble_line_width)

        bubble_styles = {"circled": 0, "plain": 1, "square": 2, "diamond": 3}
        self.cb_bubble_style.setCurrentIndex(bubble_styles.get(self.config.bubble_style, 0))

        self.check_sample_filled.setChecked(self.config.show_sample_filled)
        self.spin_bubble_h.setValue(self.config.bubble_spacing_h)
        self.spin_bubble_v.setValue(self.config.bubble_spacing_v)

        # Fonts
        self.cb_font_family.setCurrentText(self.config.font_family)
        self.check_font_bold.setChecked(self.config.font_bold)
        self.spin_font_title.setValue(self.config.font_title)
        self.spin_font_header.setValue(self.config.font_header)
        self.spin_font_normal.setValue(self.config.font_normal)
        self.spin_font_small.setValue(self.config.font_small)
        self.spin_font_tiny.setValue(self.config.font_tiny)

        # Colors
        self.edit_border_color.setText(self.config.border_color)
        self.edit_text_color.setText(self.config.text_color)
        self.edit_bubble_color.setText(self.config.bubble_color)

        # Layout
        self.spin_questions_area_left.setValue(self.config.questions_area_left_margin)
        self.spin_questions_area_right.setValue(self.config.questions_area_right_margin)
        self.spin_questions_area_top.setValue(self.config.questions_area_top_offset)
        self.spin_questions_area_bottom.setValue(self.config.questions_area_bottom_margin)
        self.spin_questions_start_y.setValue(self.config.questions_start_y)
        self.spin_question_to_bubble.setValue(self.config.question_number_to_bubble_gap)
        self.spin_column_spacing.setValue(self.config.column_spacing)
        self.spin_row_gap.setValue(self.config.question_row_gap)
        self.spin_border_width.setValue(self.config.border_width)
        self.spin_header_border.setValue(self.config.header_border_width)
        self.check_grid_lines.setChecked(self.config.show_grid_lines)
        self.spin_grid_width.setValue(self.config.grid_line_width)
        self.edit_grid_color.setText(self.config.grid_line_color)

        # Extras
        self.check_instructions.setChecked(self.config.show_instructions)
        self.edit_instructions.setPlainText(self.config.instructions_text)
        self.cb_instructions_pos.setCurrentText(self.config.instructions_position.title())
        self.check_footer.setChecked(self.config.show_footer)
        self.edit_footer.setText(self.config.footer_text)
        self.check_sheet_number.setChecked(self.config.show_sheet_number)
        self.check_barcode.setChecked(self.config.show_barcode)
        self.edit_barcode_prefix.setText(self.config.barcode_prefix)

        # Advanced
        self.check_alignment_marks.setChecked(self.config.show_alignment_marks)
        self.check_timing_marks.setChecked(self.config.show_timing_marks)
        self.edit_watermark.setText(self.config.watermark_text)
        self.check_duplicate_protection.setChecked(self.config.duplicate_protection)

    def _toggle_answer_key(self):
        """Open answer key editor"""
        # Create answer key editor dialog
        dialog = AnswerKeyEditorDialog(self.config, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Update config with answer key
            self.config.is_answer_key = dialog.answer_key_enabled
            self.config.answer_key_values = dialog.answers

            if self.config.is_answer_key:
                filled_count = sum(1 for a in self.config.answer_key_values if a >= 0)
                QMessageBox.information(
                    self, "Answer Key Set",
                    f"Answer Key Configured!\n\n{filled_count} out of {self.config.total_questions} answers set.\n\nNext PDF generation will show filled bubbles for correct answers."
                )
                # Refresh preview to show answer key
                self._do_instant_preview()
            else:
                QMessageBox.information(
                    self, "Answer Key Disabled",
                    "Answer Key Mode DISABLED\n\nNormal blank OMR sheets will be generated."
                )

    def _launch_visual_configurator(self):
        """Launch visual region configurator"""
        try:
            # Update config from UI first
            self._update_config_from_ui()

            # Check if preview is available
            if not self.preview_label.pixmap() or self.preview_label.pixmap().isNull():
                # No preview available - need to generate one first
                reply = QMessageBox.question(
                    self,
                    "Generate Preview First?",
                    "Visual configurator needs a preview image to work.\n\n"
                    "Would you like to generate a preview now?\n\n"
                    "(This will take a few seconds)",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )

                if reply == QMessageBox.StandardButton.Yes:
                    # Generate preview
                    self._do_instant_preview()
                    # Wait a moment for preview to render
                    QApplication.processEvents()
                else:
                    return

            # Generate FULL-RESOLUTION PDF for accurate coordinate detection
            temp_pdf = None
            temp_image = None

            try:
                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
                    temp_pdf = f.name

                # Generate actual PDF at full resolution
                generator = UltraOMRGenerator(self.config)
                generator.generate_pdf(temp_pdf, num_sheets=1)

                # Convert PDF to high-resolution PNG for visual selection
                # Use PyMuPDF (fitz) - no poppler needed!
                import fitz  # PyMuPDF

                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
                    temp_image = f.name

                # Open PDF with PyMuPDF
                pdf_document = fitz.open(temp_pdf)
                page = pdf_document[0]  # First page

                # Render at high resolution (300 DPI = 4.17 zoom factor)
                zoom = 4.17  # 300 DPI / 72 DPI (PDF default)
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)

                # Save as PNG
                pix.save(temp_image)
                pdf_document.close()

                print(f"[VISUAL CONFIG] Generated full-resolution PDF at 300 DPI")
                print(f"[VISUAL CONFIG] Image size: {pix.width}x{pix.height} pixels")

            except ImportError as e:
                QMessageBox.critical(
                    self,
                    "Error",
                    f"PyMuPDF (fitz) library not found.\n\n"
                    f"Please install it:\n"
                    f"pip install PyMuPDF\n\n"
                    f"This library is needed to convert PDF to image for visual configuration."
                )
                if temp_pdf and Path(temp_pdf).exists():
                    Path(temp_pdf).unlink()
                if temp_image and Path(temp_image).exists():
                    Path(temp_image).unlink()
                return
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Error",
                    f"Unable to generate full-resolution PDF for visual configuration.\n\n"
                    f"Error: {str(e)}"
                )
                if temp_pdf and Path(temp_pdf).exists():
                    Path(temp_pdf).unlink()
                if temp_image and Path(temp_image).exists():
                    Path(temp_image).unlink()
                return

            # Launch visual selector
            dialog = RegionSelectorDialog(temp_image, self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                config = dialog.get_configuration()

                # Store coordinates for scanner (detection purposes only)
                # Note: These coordinates tell the SCANNER where to look for bubbles
                # They do NOT change the PDF layout/drawing positions

                detection_coords = {}

                if config.get('roll_grid'):
                    roll_config = config['roll_grid']

                    # USE TEMPLATE'S GRID SIZE (not auto-detected), but use visual coordinates for position
                    # Auto-detection is unreliable, so we trust the designer's configuration
                    actual_rows = self.config.roll_grid_rows if hasattr(self.config, 'roll_grid_rows') else 6
                    actual_cols = self.config.roll_grid_cols if hasattr(self.config, 'roll_grid_cols') else 10

                    detection_coords['roll_grid'] = {
                        'x': roll_config['x'],
                        'y': roll_config['y'],
                        'width': roll_config['width'],
                        'height': roll_config['height'],
                        'rows': actual_rows,  # USE TEMPLATE CONFIG
                        'cols': actual_cols,  # USE TEMPLATE CONFIG
                        'bubble_size_mm': self.config.roll_bubble_size,
                        'spacing_h_mm': self.config.roll_bubble_spacing_h,
                        'spacing_v_mm': self.config.roll_bubble_spacing_v,
                    }
                    print(f"[VISUAL CONFIG] Roll Grid: {roll_config}")
                    print(f"[VISUAL CONFIG] Using template grid size: {actual_rows} rows × {actual_cols} cols")

                if config.get('name_ocr'):
                    name_config = config['name_ocr']
                    detection_coords['name_ocr'] = name_config
                    print(f"[VISUAL CONFIG] Name OCR: {name_config}")

                if config.get('roll_ocr'):
                    roll_ocr_config = config['roll_ocr']
                    detection_coords['roll_ocr'] = roll_ocr_config
                    print(f"[VISUAL CONFIG] Roll OCR: {roll_ocr_config}")

                # Store detection coordinates in config for export
                if not hasattr(self.config, 'detection_coordinates'):
                    self.config.detection_coordinates = {}
                self.config.detection_coordinates = detection_coords

                QMessageBox.information(
                    self,
                    "Detection Coordinates Saved",
                    "[SUCCESS] Visual coordinates have been captured!\n\n"
                    "These coordinates will be saved with your design.\n"
                    "When you scan sheets using this template, the scanner\n"
                    "will look for bubbles at these exact positions.\n\n"
                    "IMPORTANT:\n"
                    "- These coordinates are for DETECTION (scanning)\n"
                    "- They do NOT change the PDF layout\n"
                    "- The PDF layout remains as designed\n\n"
                    "Click 'Save Design' to save these detection coordinates."
                )

            # Clean up temp files
            if temp_image and Path(temp_image).exists():
                try:
                    Path(temp_image).unlink()
                except:
                    pass
            if temp_pdf and Path(temp_pdf).exists():
                try:
                    Path(temp_pdf).unlink()
                except:
                    pass

        except Exception as e:
            QMessageBox.critical(
                self,
                "Visual Configurator Error",
                f"Failed to launch visual configurator:\n\n{e}"
            )
            import traceback
            traceback.print_exc()

    def _reset_to_defaults(self):
        """Reset to default configuration"""
        reply = QMessageBox.question(
            self, "Reset to Defaults",
            "Are you sure you want to reset all settings to defaults?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.config = EnhancedOMRConfig()
            self._update_ui_from_config()
            QMessageBox.information(self, "Reset", "All settings reset to defaults!")


def main():
    """Launch ultra OMR designer"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    designer = UltraOMRDesignerDialog()
    designer.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
