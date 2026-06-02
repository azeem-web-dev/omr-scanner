"""
OMR Template Schema and Data Structures
Defines the structure of OMR templates without QR codes
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any
from enum import Enum
import json
import uuid
from datetime import datetime


class BubbleStyle(Enum):
    """Supported bubble styles"""
    CIRCLE = "circle"
    SQUARE = "square"
    OVAL = "oval"
    RECTANGLE = "rectangle"


class FieldType(Enum):
    """Types of fields in OMR template"""
    BUBBLE_GRID = "bubble_grid"
    TEXT_BOX = "text_box"
    IMAGE = "image"
    BARCODE = "barcode"
    ANCHOR_MARK = "anchor_mark"
    DIVIDER = "divider"


class PaperSize(Enum):
    """Standard paper sizes"""
    A4 = (210, 297)  # mm
    LETTER = (215.9, 279.4)  # mm
    LEGAL = (215.9, 355.6)  # mm
    A3 = (297, 420)  # mm


@dataclass
class Point:
    """2D point in mm"""
    x: float
    y: float

    def to_pixels(self, dpi: int = 300) -> Tuple[int, int]:
        """Convert mm to pixels at given DPI"""
        px = int(self.x * dpi / 25.4)
        py = int(self.y * dpi / 25.4)
        return (px, py)


@dataclass
class Rectangle:
    """Rectangle area in mm"""
    x: float
    y: float
    width: float
    height: float

    def to_pixels(self, dpi: int = 300) -> Tuple[int, int, int, int]:
        """Convert to pixels (x, y, width, height)"""
        px = int(self.x * dpi / 25.4)
        py = int(self.y * dpi / 25.4)
        pw = int(self.width * dpi / 25.4)
        ph = int(self.height * dpi / 25.4)
        return (px, py, pw, ph)


@dataclass
class BubbleConfig:
    """Configuration for answer bubbles"""
    style: BubbleStyle = BubbleStyle.CIRCLE
    diameter: float = 4.0  # mm
    spacing_horizontal: float = 8.0  # mm between bubble centers
    spacing_vertical: float = 8.0  # mm between rows
    fill_threshold: float = 0.3  # 30% filled to be marked
    line_thickness: float = 0.3  # mm
    options: List[str] = field(default_factory=lambda: ['A', 'B', 'C', 'D'])


@dataclass
class TemplateField:
    """A field in the OMR template"""
    field_id: str
    field_type: FieldType
    position: Rectangle
    label: str = ""
    required: bool = True
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnchorMark:
    """Anchor marks for alignment and orientation detection"""
    position: Point
    size: float = 10.0  # mm
    style: str = "square"  # square, circle, cross


@dataclass
class AnswerSection:
    """Configuration for answer section"""
    section_id: str
    section_name: str
    start_question: int
    end_question: int
    position: Rectangle
    columns: int = 1
    bubble_config: BubbleConfig = field(default_factory=BubbleConfig)
    show_question_numbers: bool = True


@dataclass
class StudentInfoSection:
    """Configuration for student information section"""
    position: Rectangle
    roll_number_digits: int = 6
    roll_number_style: str = "bubble_grid"  # bubble_grid or text_box
    name_field: bool = True
    name_field_type: str = "text_box"  # text_box or bubble_grid
    class_field: bool = False
    section_field: bool = False
    additional_fields: List[TemplateField] = field(default_factory=list)


@dataclass
class HeaderSection:
    """Configuration for header section"""
    position: Rectangle
    institution_name: str = ""
    exam_title: str = ""
    exam_date: str = ""
    instructions: str = ""
    logo_path: Optional[str] = None
    show_template_id: bool = True
    template_id_position: Optional[Point] = None


@dataclass
class OMRTemplate:
    """Complete OMR template definition"""
    template_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    template_name: str = "Standard OMR Template"
    version: str = "1.0"
    created_date: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_date: str = field(default_factory=lambda: datetime.now().isoformat())
    author: str = ""

    # Paper settings
    paper_size: PaperSize = PaperSize.A4
    orientation: str = "portrait"  # portrait or landscape
    margins: Dict[str, float] = field(default_factory=lambda: {
        "top": 10.0, "bottom": 10.0, "left": 10.0, "right": 10.0  # mm
    })

    # Template sections
    header: Optional[HeaderSection] = None
    student_info: Optional[StudentInfoSection] = None
    answer_sections: List[AnswerSection] = field(default_factory=list)

    # Anchor marks for alignment
    anchor_marks: List[AnchorMark] = field(default_factory=list)

    # Additional fields
    custom_fields: List[TemplateField] = field(default_factory=list)

    # Processing settings
    processing_config: Dict[str, Any] = field(default_factory=lambda: {
        "dpi": 300,
        "color_mode": "grayscale",
        "threshold_method": "otsu",
        "denoise": True,
        "deskew": True,
        "perspective_correction": True
    })

    # Marking scheme
    marking_scheme: Dict[str, float] = field(default_factory=lambda: {
        "correct": 1.0,
        "incorrect": 0.0,
        "unanswered": 0.0,
        "multiple": 0.0  # multiple bubbles marked
    })

    def to_json(self) -> str:
        """Convert template to JSON string"""
        return json.dumps(self._to_dict(), indent=2)

    def _to_dict(self) -> dict:
        """Convert template to dictionary"""
        return {
            "template_id": self.template_id,
            "template_name": self.template_name,
            "version": self.version,
            "created_date": self.created_date,
            "modified_date": self.modified_date,
            "author": self.author,
            "paper_size": [self.paper_size.value[0], self.paper_size.value[1]],
            "orientation": self.orientation,
            "margins": self.margins,
            "header": self._header_to_dict() if self.header else None,
            "student_info": self._student_info_to_dict() if self.student_info else None,
            "answer_sections": [self._answer_section_to_dict(s) for s in self.answer_sections],
            "anchor_marks": [self._anchor_to_dict(a) for a in self.anchor_marks],
            "custom_fields": [self._field_to_dict(f) for f in self.custom_fields],
            "processing_config": self.processing_config,
            "marking_scheme": self.marking_scheme
        }

    def _header_to_dict(self) -> dict:
        """Convert header section to dictionary"""
        return {
            "position": {
                "x": self.header.position.x,
                "y": self.header.position.y,
                "width": self.header.position.width,
                "height": self.header.position.height
            },
            "institution_name": self.header.institution_name,
            "exam_title": self.header.exam_title,
            "exam_date": self.header.exam_date,
            "instructions": self.header.instructions,
            "logo_path": self.header.logo_path,
            "show_template_id": self.header.show_template_id
        }

    def _student_info_to_dict(self) -> dict:
        """Convert student info section to dictionary"""
        return {
            "position": {
                "x": self.student_info.position.x,
                "y": self.student_info.position.y,
                "width": self.student_info.position.width,
                "height": self.student_info.position.height
            },
            "roll_number_digits": self.student_info.roll_number_digits,
            "roll_number_style": self.student_info.roll_number_style,
            "name_field": self.student_info.name_field,
            "name_field_type": self.student_info.name_field_type,
            "class_field": self.student_info.class_field,
            "section_field": self.student_info.section_field
        }

    def _answer_section_to_dict(self, section: AnswerSection) -> dict:
        """Convert answer section to dictionary"""
        return {
            "section_id": section.section_id,
            "section_name": section.section_name,
            "start_question": section.start_question,
            "end_question": section.end_question,
            "position": {
                "x": section.position.x,
                "y": section.position.y,
                "width": section.position.width,
                "height": section.position.height
            },
            "columns": section.columns,
            "bubble_config": {
                "style": section.bubble_config.style.value,
                "diameter": section.bubble_config.diameter,
                "spacing_horizontal": section.bubble_config.spacing_horizontal,
                "spacing_vertical": section.bubble_config.spacing_vertical,
                "fill_threshold": section.bubble_config.fill_threshold,
                "options": section.bubble_config.options
            },
            "show_question_numbers": section.show_question_numbers
        }

    def _anchor_to_dict(self, anchor: AnchorMark) -> dict:
        """Convert anchor mark to dictionary"""
        return {
            "position": {"x": anchor.position.x, "y": anchor.position.y},
            "size": anchor.size,
            "style": anchor.style
        }

    def _field_to_dict(self, field: TemplateField) -> dict:
        """Convert template field to dictionary"""
        return {
            "field_id": field.field_id,
            "field_type": field.field_type.value,
            "position": {
                "x": field.position.x,
                "y": field.position.y,
                "width": field.position.width,
                "height": field.position.height
            },
            "label": field.label,
            "required": field.required,
            "properties": field.properties
        }

    @classmethod
    def from_json(cls, json_str: str) -> 'OMRTemplate':
        """Create template from JSON string"""
        data = json.loads(json_str)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict) -> 'OMRTemplate':
        """Create template from dictionary"""
        template = cls()
        template.template_id = data.get("template_id", str(uuid.uuid4()))
        template.template_name = data.get("template_name", "")
        template.version = data.get("version", "1.0")
        template.created_date = data.get("created_date", datetime.now().isoformat())
        template.modified_date = data.get("modified_date", datetime.now().isoformat())
        template.author = data.get("author", "")

        # Parse paper size
        if "paper_size" in data:
            ps = data["paper_size"]
            for size in PaperSize:
                if size.value == tuple(ps):
                    template.paper_size = size
                    break

        template.orientation = data.get("orientation", "portrait")
        template.margins = data.get("margins", template.margins)
        template.processing_config = data.get("processing_config", template.processing_config)
        template.marking_scheme = data.get("marking_scheme", template.marking_scheme)

        # Parse sections
        if "header" in data and data["header"]:
            template.header = cls._parse_header(data["header"])

        if "student_info" in data and data["student_info"]:
            template.student_info = cls._parse_student_info(data["student_info"])

        if "answer_sections" in data:
            template.answer_sections = [
                cls._parse_answer_section(s) for s in data["answer_sections"]
            ]

        if "anchor_marks" in data:
            template.anchor_marks = [
                cls._parse_anchor(a) for a in data["anchor_marks"]
            ]

        return template

    @classmethod
    def _parse_header(cls, data: dict) -> HeaderSection:
        """Parse header section from dictionary"""
        pos = data["position"]
        return HeaderSection(
            position=Rectangle(pos["x"], pos["y"], pos["width"], pos["height"]),
            institution_name=data.get("institution_name", ""),
            exam_title=data.get("exam_title", ""),
            exam_date=data.get("exam_date", ""),
            instructions=data.get("instructions", ""),
            logo_path=data.get("logo_path"),
            show_template_id=data.get("show_template_id", True)
        )

    @classmethod
    def _parse_student_info(cls, data: dict) -> StudentInfoSection:
        """Parse student info section from dictionary"""
        pos = data["position"]
        return StudentInfoSection(
            position=Rectangle(pos["x"], pos["y"], pos["width"], pos["height"]),
            roll_number_digits=data.get("roll_number_digits", 6),
            roll_number_style=data.get("roll_number_style", "bubble_grid"),
            name_field=data.get("name_field", True),
            name_field_type=data.get("name_field_type", "text_box"),
            class_field=data.get("class_field", False),
            section_field=data.get("section_field", False)
        )

    @classmethod
    def _parse_answer_section(cls, data: dict) -> AnswerSection:
        """Parse answer section from dictionary"""
        pos = data["position"]
        bc = data.get("bubble_config", {})

        bubble_config = BubbleConfig(
            style=BubbleStyle(bc.get("style", "circle")),
            diameter=bc.get("diameter", 4.0),
            spacing_horizontal=bc.get("spacing_horizontal", 8.0),
            spacing_vertical=bc.get("spacing_vertical", 8.0),
            fill_threshold=bc.get("fill_threshold", 0.3),
            options=bc.get("options", ['A', 'B', 'C', 'D'])
        )

        return AnswerSection(
            section_id=data["section_id"],
            section_name=data["section_name"],
            start_question=data["start_question"],
            end_question=data["end_question"],
            position=Rectangle(pos["x"], pos["y"], pos["width"], pos["height"]),
            columns=data.get("columns", 1),
            bubble_config=bubble_config,
            show_question_numbers=data.get("show_question_numbers", True)
        )

    @classmethod
    def _parse_anchor(cls, data: dict) -> AnchorMark:
        """Parse anchor mark from dictionary"""
        pos = data["position"]
        return AnchorMark(
            position=Point(pos["x"], pos["y"]),
            size=data.get("size", 10.0),
            style=data.get("style", "square")
        )


def create_default_template() -> OMRTemplate:
    """Create a default OMR template for 100 questions"""
    template = OMRTemplate(
        template_name="Standard 100 Question OMR",
        author="System"
    )

    # Add header
    template.header = HeaderSection(
        position=Rectangle(10, 10, 190, 30),
        institution_name="Rise Krishna Sai Polytechnic",
        exam_title="Mid-Term Examination",
        exam_date="",
        instructions="Fill the bubbles completely with dark pencil/pen"
    )

    # Add student info section
    template.student_info = StudentInfoSection(
        position=Rectangle(10, 45, 190, 25),
        roll_number_digits=6,
        roll_number_style="bubble_grid",
        name_field=True,
        name_field_type="text_box"
    )

    # Add answer sections (25 questions per column, 4 columns)
    x_positions = [10, 60, 110, 160]
    for i, x in enumerate(x_positions):
        section = AnswerSection(
            section_id=f"col_{i+1}",
            section_name=f"Questions {i*25+1}-{(i+1)*25}",
            start_question=i*25+1,
            end_question=(i+1)*25,
            position=Rectangle(x, 75, 45, 200),
            columns=1
        )
        template.answer_sections.append(section)

    # Add anchor marks in corners
    template.anchor_marks = [
        AnchorMark(Point(5, 5), 5, "square"),
        AnchorMark(Point(205, 5), 5, "square"),
        AnchorMark(Point(5, 292), 5, "square"),
        AnchorMark(Point(205, 292), 5, "square")
    ]

    return template