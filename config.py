"""
Configuration Management for Smart Scan OMR System
Handles environment variables, credentials, and application settings
"""
import os
import json
from pathlib import Path
from typing import Optional, List
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict, Any

# Import enhanced Subject Master system
try:
    from subject_master import (
        SubjectMaster,
        TestSubjectConfiguration,
        get_subject_master
    )
    SUBJECT_MASTER_AVAILABLE = True
except ImportError:
    SUBJECT_MASTER_AVAILABLE = False


@dataclass
class BubbleLabelStyle:
    """Styling configuration for bubble labels (A,B,C,D or 0,1,2,3)"""
    color: str = "#000000"          # Hex color
    opacity: float = 1.0            # 0.0 to 1.0
    font_size: float = 8.0          # Points
    font_weight: str = "normal"     # "normal", "bold", "light"
    position: str = "below"         # "center", "below", "above"

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'BubbleLabelStyle':
        """Create from dictionary"""
        return cls(
            color=data.get('color', '#000000'),
            opacity=data.get('opacity', 1.0),
            font_size=data.get('font_size', 8.0),
            font_weight=data.get('font_weight', 'normal'),
            position=data.get('position', 'below')
        )


@dataclass
class RollNumberRowConfig:
    """Configuration for a single row in the roll number grid"""
    row_index: int                  # 0-based row index
    character_set: str              # e.g., "0123456789", "ABCDEF", "238a1a"
    num_columns: int                # Number of columns (usually len(character_set))
    label: str = ""                 # Optional row label (e.g., "Digit 1", "Letter")

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'RollNumberRowConfig':
        """Create from dictionary"""
        return cls(
            row_index=data.get('row_index', 0),
            character_set=data.get('character_set', '0123456789'),
            num_columns=data.get('num_columns', 10),
            label=data.get('label', '')
        )

    @classmethod
    def create_default_numeric(cls, row_index: int) -> 'RollNumberRowConfig':
        """Create default numeric row (0-9)"""
        return cls(
            row_index=row_index,
            character_set='0123456789',
            num_columns=10,
            label=f'Digit {row_index + 1}'
        )

    @classmethod
    def create_alpha(cls, row_index: int, uppercase: bool = True) -> 'RollNumberRowConfig':
        """Create alphabetic row (A-Z or a-z)"""
        chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if uppercase else 'abcdefghijklmnopqrstuvwxyz'
        return cls(
            row_index=row_index,
            character_set=chars,
            num_columns=len(chars),
            label=f'Letter {row_index + 1}'
        )


@dataclass
class Topic:
    """Represents a topic/tag within a subject (like Addmen's Topics system)"""
    name: str                       # e.g., "Light", "Sound", "Electricity"
    tag: str                        # Short identifier, e.g., "LGT", "SND"

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Topic':
        """Create from dictionary"""
        return cls(
            name=data.get('name', ''),
            tag=data.get('tag', '')
        )


@dataclass
class Subject:
    """Represents a subject with topics (like Addmen's Subject Master)"""
    name: str                       # e.g., "Physics", "Chemistry", "Mathematics"
    topics: List[Topic] = field(default_factory=list)  # Topic tags within subject
    color: str = "#888888"          # Visual color for this subject

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'name': self.name,
            'topics': [t.to_dict() for t in self.topics],
            'color': self.color
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Subject':
        """Create from dictionary"""
        return cls(
            name=data.get('name', ''),
            topics=[Topic.from_dict(t) for t in data.get('topics', [])],
            color=data.get('color', '#888888')
        )

    @classmethod
    def create_physics_default(cls) -> 'Subject':
        """Create Physics with default topics"""
        return cls(
            name="Physics",
            topics=[
                Topic("Light", "LGT"),
                Topic("Sound", "SND"),
                Topic("Electricity", "ELEC"),
                Topic("Magnetism", "MAG"),
                Topic("Mechanics", "MECH"),
            ],
            color="#FF8C00"  # Orange
        )

    @classmethod
    def create_chemistry_default(cls) -> 'Subject':
        """Create Chemistry with default topics"""
        return cls(
            name="Chemistry",
            topics=[
                Topic("Organic Chemistry", "ORG"),
                Topic("Inorganic Chemistry", "INORG"),
                Topic("Physical Chemistry", "PHYS"),
                Topic("Analytical Chemistry", "ANAL"),
            ],
            color="#00C853"  # Green
        )

    @classmethod
    def create_maths_default(cls) -> 'Subject':
        """Create Mathematics with default topics"""
        return cls(
            name="Mathematics",
            topics=[
                Topic("Algebra", "ALG"),
                Topic("Geometry", "GEO"),
                Topic("Calculus", "CALC"),
                Topic("Trigonometry", "TRIG"),
                Topic("Statistics", "STAT"),
            ],
            color="#0096FF"  # Blue
        )


@dataclass
class SubjectAllocation:
    """Maps questions to subjects (replaces basic Section class functionality)"""
    subject_name: str               # Name of the subject
    start_question: int             # Starting question number (1-based)
    end_question: int               # Ending question number (1-based)
    cutoff: float = 0.0            # Minimum marks required in this subject

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'SubjectAllocation':
        """Create from dictionary"""
        return cls(
            subject_name=data.get('subject_name', ''),
            start_question=data.get('start_question', 1),
            end_question=data.get('end_question', 1),
            cutoff=data.get('cutoff', 0.0)
        )

    def question_count(self) -> int:
        """Get number of questions in this allocation"""
        return self.end_question - self.start_question + 1

    def contains_question(self, q_num: int) -> bool:
        """Check if question number belongs to this allocation"""
        return self.start_question <= q_num <= self.end_question


class QuestionBlockType(Enum):
    """Types of question blocks supported (Phase 2: Advanced Question Types)"""
    GENERAL = "general"              # Standard MCQ (A/B/C/D)
    X_MATRIX = "x_matrix"            # Matrix matching (A-D → P-S)
    Y_MATRIX = "y_matrix"            # True/False matrix
    NUMERICAL = "numerical"          # Numerical grid (multi-digit numbers)
    ALPHANUMERIC = "alphanumeric"   # Alphanumeric grid (mixed letters/numbers)


@dataclass
class QuestionBlock:
    """
    Configuration for a question block with specific type (Phase 2)
    Enables advanced question types like matrix, numerical, etc.
    """
    block_type: QuestionBlockType
    start_question: int
    end_question: int

    # Position on sheet (in mm for designer, converted to pixels for detection)
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0

    # Type-specific configuration
    config: Dict[str, Any] = field(default_factory=dict)
    # For GENERAL: {"options_per_question": 4}
    # For X_MATRIX: {"num_rows": 4, "num_options": 4, "scoring_mode": "each"}
    # For Y_MATRIX: {"num_statements": 4, "labels": ["True", "False"]}
    # For NUMERICAL: {"num_digits": 4, "allow_decimal": False, "allow_negative": False, "tolerance": 0}
    # For ALPHANUMERIC: {"num_positions": 4, "character_set": "ABC...123"}

    @property
    def num_questions(self) -> int:
        """Number of questions in this block"""
        return self.end_question - self.start_question + 1

    def contains_question(self, q_num: int) -> bool:
        """Check if question number belongs to this block"""
        return self.start_question <= q_num <= self.end_question

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'block_type': self.block_type.value,
            'start_question': self.start_question,
            'end_question': self.end_question,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'config': self.config
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'QuestionBlock':
        """Create from dictionary"""
        return cls(
            block_type=QuestionBlockType(data['block_type']),
            start_question=data['start_question'],
            end_question=data['end_question'],
            x=data.get('x', 0.0),
            y=data.get('y', 0.0),
            width=data.get('width', 0.0),
            height=data.get('height', 0.0),
            config=data.get('config', {})
        )


class Config:
    """Centralized configuration management"""

    # Application Info
    APP_NAME = "Smart Scan OMR"
    ORGANIZATION = "Rise Krishna Sai Polytechnic"
    VERSION = "2.0.0"

    # Directories
    BASE_DIR = Path(os.getcwd())
    CONFIG_DIR = BASE_DIR / ".config"
    CACHE_DIR = BASE_DIR / ".cache"
    TEMPLATES_DIR = BASE_DIR / "exam_templates"
    LOGS_DIR = BASE_DIR / "logs"

    # Image Processing Settings
    PDF_DPI = 150
    MAX_PREVIEW_WIDTH = 1100
    MAX_IMAGE_DIM = 4000
    PROCESSING_SIZE = (1800, 1600)

    # OMR Detection Parameters (Default values, can be overridden by template)
    ROI_ROLLNO = (97, 43, 577, 210)  # Roll number region coordinates
    ROI_ANSWERS = (70, 218, 1720, 1548)  # Answer bubbles region coordinates

    # Bubble Detection Settings
    BUBBLE_AREA_MIN = 300
    BUBBLE_AREA_MAX = 5000
    BUBBLE_CIRCULARITY_THRESHOLD = 0.5
    BUBBLE_FILL_THRESHOLD = 0.10  # 10% difference to detect multiple marks

    # Roll Number Detection
    ROLLNO_DIGITS = 4  # Changed from 6 to 4 to match your design
    ROLLNO_ROWS = 4    # Changed from 6 to 4 rows
    ROLLNO_COLS = 10
    ROLLNO_MIN_BUBBLES = 20  # Changed from 30 to 20 (4 rows * 5 minimum)

    # Performance Settings (Phase 3 Optimizations)
    ENABLE_MULTIPROCESSING = True  # Use parallel processing
    MAX_WORKER_PROCESSES = None  # Auto-detect (cpu_count - 1)
    PROGRESS_UPDATE_INTERVAL = 5  # Update UI every N images
    STORE_RAW_IMAGES = False  # Store thumbnails only (saves 3-5x RAM)
    OPENCV_NUM_THREADS = 4  # OpenCV thread count

    # License & Security
    LICENSE_CACHE_FILE = CACHE_DIR / ".license_cache"
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

    # UI Settings
    MIN_WINDOW_WIDTH = 900
    MIN_WINDOW_HEIGHT = 680
    DEFAULT_WINDOW_WIDTH = 1200
    DEFAULT_WINDOW_HEIGHT = 840

    # Theme Colors (Dark Theme)
    THEME_COLORS = {
        'background': '#0f1411',
        'foreground': '#f0f7f2',
        'primary': '#1e8a3e',
        'primary_hover': '#23a144',
        'primary_pressed': '#17692b',
        'secondary': '#142920',
        'border': '#2a5a44',
        'input_bg': '#0f1713',
        'input_border': '#274f3b',
        'table_bg': '#0f1713',
        'table_alternate': '#0b1510',
        'table_grid': '#274f3b',
        'table_header': '#173a2c',
        'table_selected': '#255d3f',
        'error': '#ff5252',
        'success': '#1e8a3e',
        'warning': '#ff9800',
        'topper_bg': '#0a235a',
    }

    # Subject Colors (for backward compatibility)
    SUBJECT_COLORS = {
        'default': '#888888',
        'correct': '#1e8a3e',
        'incorrect': '#ff5252',
        'skipped': '#ff9800',
    }

    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        for directory in [cls.CONFIG_DIR, cls.CACHE_DIR, cls.TEMPLATES_DIR, cls.LOGS_DIR]:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def load_credentials(cls) -> dict:
        """Load credentials from secure config file"""
        cls.ensure_directories()
        credentials_file = cls.CONFIG_DIR / "credentials.json"

        if credentials_file.exists():
            try:
                with open(credentials_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading credentials: {e}")
                return {}
        return {}

    @classmethod
    def save_credentials(cls, credentials: dict):
        """Save credentials to secure config file"""
        cls.ensure_directories()
        credentials_file = cls.CONFIG_DIR / "credentials.json"

        try:
            with open(credentials_file, 'w', encoding='utf-8') as f:
                json.dump(credentials, f, indent=2)
            # Make file readable only by owner (on Unix systems)
            if os.name != 'nt':  # Not Windows
                os.chmod(credentials_file, 0o600)
        except Exception as e:
            print(f"Error saving credentials: {e}")

    @classmethod
    def get_supabase_config(cls) -> tuple[str, str]:
        """Get Supabase URL and key from environment or config file"""
        # Priority: Environment variables > Config file
        url = cls.SUPABASE_URL or cls.load_credentials().get('supabase_url', '')
        key = cls.SUPABASE_KEY or cls.load_credentials().get('supabase_key', '')
        return url, key


class ExamSettings:
    """Configuration for a specific exam"""

    def __init__(self):
        self.name: str = "Untitled Exam"
        self.total_questions: int = 160
        self.marks_correct: float = 1.0
        self.marks_wrong: float = 0.0
        self.marks_skipped: float = 0.0
        self.sections: list[Section] = []
        self.answer_key: list[str] = []
        self._section_lookup: Optional[dict] = None  # Cache for fast section lookup

        # Subject Master System (NEW - Addmen-style)
        self.enable_subject_master: bool = False  # Use Subject Master instead of basic sections
        self.subjects: List[Subject] = []  # List of defined subjects
        self.subject_allocations: List[SubjectAllocation] = []  # Question-to-subject mapping

        # OCR Settings (for handwriting recognition)
        self.enable_ocr_boxes: bool = False
        self.name_box_label: str = "Name:"
        self.name_box_x: float = 70.0
        self.name_box_y: float = 25.0
        self.name_box_width: float = 90.0
        self.name_box_height: float = 8.0
        self.roll_ocr_box_label: str = "Roll No:"
        self.roll_ocr_box_x: float = 70.0
        self.roll_ocr_box_y: float = 35.0
        self.roll_ocr_box_width: float = 40.0
        self.roll_ocr_box_height: float = 8.0

        # Roll Number Grid Configuration (Legacy - kept for backward compatibility)
        self.roll_grid_x: float = 5.0  # X position (mm)
        self.roll_grid_y: float = 25.0  # Y position (mm)
        self.roll_grid_width: float = 50.0  # Width (mm)
        self.roll_grid_height: float = 30.0  # Height (mm)
        self.roll_grid_rows: int = 4  # Number of rows
        self.roll_grid_cols: int = 10  # Number of columns
        self.roll_bubble_size: float = 2.5  # Bubble diameter (mm)
        self.roll_bubble_spacing_h: float = 4.0  # Horizontal spacing (mm)
        self.roll_bubble_spacing_v: float = 5.0  # Vertical spacing (mm)

        # Advanced Roll Number Configuration (NEW - Industrial Grade)
        self.enable_custom_roll_grid: bool = False  # Use custom row configs
        self.roll_row_configs: List[RollNumberRowConfig] = []  # Per-row configurations
        self.roll_label_style: BubbleLabelStyle = BubbleLabelStyle()  # Roll number label styling

        # Answer Bubble Label Styling (NEW)
        self.answer_label_style: BubbleLabelStyle = BubbleLabelStyle()  # Answer label styling

        # Answer Grid Configuration
        self.answers_x: float = 0.0  # X position (mm) - 0 means use default
        self.answers_y: float = 0.0  # Y position (mm) - 0 means use default
        self.answers_width: float = 0.0  # Width (mm) - 0 means use default
        self.answers_height: float = 0.0  # Height (mm) - 0 means use default

        # Advanced Question Types (Phase 2)
        self.enable_advanced_blocks: bool = False  # Enable advanced question types
        self.question_blocks: List[QuestionBlock] = []  # Question block definitions

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'name': self.name,
            'total_questions': self.total_questions,
            'marks_correct': self.marks_correct,
            'marks_wrong': self.marks_wrong,
            'marks_skipped': self.marks_skipped,
            'sections': [s.to_dict() for s in self.sections],
            'answer_key': self.answer_key,
            # Subject Master System (NEW)
            'enable_subject_master': self.enable_subject_master,
            'subjects': [s.to_dict() for s in self.subjects],
            'subject_allocations': [a.to_dict() for a in self.subject_allocations],
            # OCR Settings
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
            # Roll Number Grid Configuration (Legacy)
            'roll_grid_x': self.roll_grid_x,
            'roll_grid_y': self.roll_grid_y,
            'roll_grid_width': self.roll_grid_width,
            'roll_grid_height': self.roll_grid_height,
            'roll_grid_rows': self.roll_grid_rows,
            'roll_grid_cols': self.roll_grid_cols,
            'roll_bubble_size': self.roll_bubble_size,
            'roll_bubble_spacing_h': self.roll_bubble_spacing_h,
            'roll_bubble_spacing_v': self.roll_bubble_spacing_v,
            # Advanced Roll Number Configuration (NEW)
            'enable_custom_roll_grid': self.enable_custom_roll_grid,
            'roll_row_configs': [config.to_dict() for config in self.roll_row_configs],
            # DEBUG: Log what we're serializing
            # logger.info(f"[CONFIG.to_dict] enable_custom_roll_grid={self.enable_custom_roll_grid}")
            # logger.info(f"[CONFIG.to_dict] roll_row_configs count={len(self.roll_row_configs)}")
            'roll_label_style': self.roll_label_style.to_dict(),
            'answer_label_style': self.answer_label_style.to_dict(),
            # Answer Grid Configuration
            'answers_x': self.answers_x,
            'answers_y': self.answers_y,
            'answers_width': self.answers_width,
            'answers_height': self.answers_height,
            # Advanced Question Types (Phase 2)
            'enable_advanced_blocks': self.enable_advanced_blocks,
            'question_blocks': [block.to_dict() for block in self.question_blocks],
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ExamSettings':
        """Create from dictionary"""
        settings = cls()
        settings.name = data.get('name', 'Untitled Exam')
        settings.total_questions = data.get('total_questions', 160)
        settings.marks_correct = data.get('marks_correct', 1.0)
        settings.marks_wrong = data.get('marks_wrong', 0.0)
        settings.marks_skipped = data.get('marks_skipped', 0.0)
        settings.sections = [Section.from_dict(s) for s in data.get('sections', [])]
        settings.answer_key = data.get('answer_key', [])

        # Load Subject Master System (NEW)
        settings.enable_subject_master = data.get('enable_subject_master', False)
        settings.subjects = [Subject.from_dict(s) for s in data.get('subjects', [])]
        settings.subject_allocations = [
            SubjectAllocation.from_dict(a) for a in data.get('subject_allocations', [])
        ]

        # Load OCR Settings
        settings.enable_ocr_boxes = data.get('enable_ocr_boxes', False)
        settings.name_box_label = data.get('name_box_label', 'Name:')
        settings.name_box_x = data.get('name_box_x', 70.0)
        settings.name_box_y = data.get('name_box_y', 25.0)
        settings.name_box_width = data.get('name_box_width', 90.0)
        settings.name_box_height = data.get('name_box_height', 8.0)
        settings.roll_ocr_box_label = data.get('roll_ocr_box_label', 'Roll No:')
        settings.roll_ocr_box_x = data.get('roll_ocr_box_x', 70.0)
        settings.roll_ocr_box_y = data.get('roll_ocr_box_y', 35.0)
        settings.roll_ocr_box_width = data.get('roll_ocr_box_width', 40.0)
        settings.roll_ocr_box_height = data.get('roll_ocr_box_height', 8.0)

        # Load Roll Grid Configuration (Legacy)
        settings.roll_grid_x = data.get('roll_grid_x', 5.0)
        settings.roll_grid_y = data.get('roll_grid_y', 25.0)
        settings.roll_grid_width = data.get('roll_grid_width', 50.0)
        settings.roll_grid_height = data.get('roll_grid_height', 30.0)
        settings.roll_grid_rows = data.get('roll_grid_rows', 4)
        settings.roll_grid_cols = data.get('roll_grid_cols', 10)
        settings.roll_bubble_size = data.get('roll_bubble_size', 2.5)
        settings.roll_bubble_spacing_h = data.get('roll_bubble_spacing_h', 4.0)
        settings.roll_bubble_spacing_v = data.get('roll_bubble_spacing_v', 5.0)

        # Load Advanced Roll Number Configuration (NEW)
        settings.enable_custom_roll_grid = data.get('enable_custom_roll_grid', False)
        settings.roll_row_configs = [
            RollNumberRowConfig.from_dict(cfg)
            for cfg in data.get('roll_row_configs', [])
        ]
        settings.roll_label_style = BubbleLabelStyle.from_dict(
            data.get('roll_label_style', {})
        )
        settings.answer_label_style = BubbleLabelStyle.from_dict(
            data.get('answer_label_style', {})
        )

        # Load Answer Grid Configuration
        settings.answers_x = data.get('answers_x', 0.0)
        settings.answers_y = data.get('answers_y', 0.0)
        settings.answers_width = data.get('answers_width', 0.0)
        settings.answers_height = data.get('answers_height', 0.0)

        # Load Advanced Question Types (Phase 2)
        settings.enable_advanced_blocks = data.get('enable_advanced_blocks', False)
        settings.question_blocks = [
            QuestionBlock.from_dict(block_data)
            for block_data in data.get('question_blocks', [])
        ]

        return settings

    def save_template(self, filepath: str):
        """Save exam settings as template"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, indent=2)
        except Exception as e:
            raise Exception(f"Failed to save template: {e}")

    @classmethod
    def load_template(cls, filepath: str) -> 'ExamSettings':
        """Load exam settings from template"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls.from_dict(data)
        except Exception as e:
            raise Exception(f"Failed to load template: {e}")

    def get_section_for_question(self, q_num: int) -> Optional[str]:
        """Fast O(1) section lookup using cached dictionary"""
        if self._section_lookup is None:
            # Build lookup table once on first access
            self._section_lookup = {}
            for section in self.sections:
                for q in range(section.start_question, section.end_question + 1):
                    self._section_lookup[q] = section.name

        return self._section_lookup.get(q_num)

    def get_subject_for_question(self, q_num: int) -> Optional[str]:
        """Get subject name for a given question number"""
        for allocation in self.subject_allocations:
            if allocation.contains_question(q_num):
                return allocation.subject_name
        return None

    def get_subject_by_name(self, name: str) -> Optional[Subject]:
        """Get subject object by name"""
        for subject in self.subjects:
            if subject.name == name:
                return subject
        return None

    def initialize_subject_master(self):
        """Initialize the exam with enhanced subject master system"""
        if SUBJECT_MASTER_AVAILABLE:
            self.enable_subject_master = True
            # Load predefined subjects from the global subject master
            master = get_subject_master()
            # Copy subjects from the master (user can customize later)
            self.subjects = []
            for subject_name in master.get_subject_names():
                subject_obj = master.get_subject(subject_name)
                if subject_obj:
                    # Convert from subject_master.Subject to config.Subject
                    config_subject = Subject(
                        name=subject_obj.name,
                        topics=[Topic(t.name, t.tag) for t in subject_obj.topics],
                        color=subject_obj.color
                    )
                    self.subjects.append(config_subject)

    def add_subject_allocation(self, subject_name: str, start_q: int, end_q: int, cutoff: float = 0.0):
        """Add a subject allocation"""
        allocation = SubjectAllocation(
            subject_name=subject_name,
            start_question=start_q,
            end_question=end_q,
            cutoff=cutoff
        )
        self.subject_allocations.append(allocation)

    def get_subject_allocation(self, subject_name: str) -> Optional[SubjectAllocation]:
        """Get allocation for a specific subject"""
        for allocation in self.subject_allocations:
            if allocation.subject_name == subject_name:
                return allocation
        return None

    def validate_subject_allocations(self) -> List[str]:
        """Validate subject allocations for gaps/overlaps"""
        errors = []
        if not self.subject_allocations:
            return errors

        # Sort allocations by start question
        sorted_allocs = sorted(self.subject_allocations, key=lambda a: a.start_question)

        # Check for gaps and overlaps
        expected_next = 1
        for allocation in sorted_allocs:
            if allocation.start_question < expected_next:
                errors.append(
                    f"Overlap: {allocation.subject_name} starts at Q{allocation.start_question} "
                    f"but Q{expected_next} was expected"
                )
            elif allocation.start_question > expected_next:
                errors.append(
                    f"Gap: Questions {expected_next} to {allocation.start_question - 1} are not allocated"
                )

            if allocation.end_question < allocation.start_question:
                errors.append(
                    f"Invalid range: {allocation.subject_name} end Q{allocation.end_question} "
                    f"< start Q{allocation.start_question}"
                )

            expected_next = allocation.end_question + 1

        # Check if all questions are covered
        if sorted_allocs and sorted_allocs[-1].end_question < self.total_questions:
            errors.append(
                f"Incomplete: Questions {sorted_allocs[-1].end_question + 1} to "
                f"{self.total_questions} are not allocated"
            )

        return errors

    def get_subject_wise_summary(self) -> List[dict]:
        """Get summary of subject allocations"""
        summary = []
        for allocation in self.subject_allocations:
            subject = self.get_subject_by_name(allocation.subject_name)
            summary.append({
                'subject': allocation.subject_name,
                'color': subject.color if subject else '#888888',
                'questions': f"Q{allocation.start_question}-{allocation.end_question}",
                'count': allocation.question_count(),
                'cutoff': allocation.cutoff
            })
        return summary

    # Question Block Management (Phase 2)

    def add_question_block(self, block: QuestionBlock):
        """Add a question block"""
        self.question_blocks.append(block)

    def remove_question_block(self, index: int):
        """Remove a question block by index"""
        if 0 <= index < len(self.question_blocks):
            del self.question_blocks[index]

    def get_block_for_question(self, q_num: int) -> Optional[QuestionBlock]:
        """Get the question block containing a specific question"""
        for block in self.question_blocks:
            if block.contains_question(q_num):
                return block
        return None

    def validate_question_blocks(self) -> List[str]:
        """Validate question blocks for gaps/overlaps"""
        errors = []
        if not self.question_blocks:
            return errors

        # Sort blocks by start question
        sorted_blocks = sorted(self.question_blocks, key=lambda b: b.start_question)

        # Check for gaps and overlaps
        expected_next = 1
        for block in sorted_blocks:
            if block.start_question < expected_next:
                errors.append(
                    f"Overlap: {block.block_type.value} block starts at Q{block.start_question} "
                    f"but Q{expected_next} was expected"
                )
            elif block.start_question > expected_next:
                errors.append(
                    f"Gap: Questions {expected_next} to {block.start_question - 1} are not allocated"
                )

            if block.end_question < block.start_question:
                errors.append(
                    f"Invalid range: {block.block_type.value} block end Q{block.end_question} "
                    f"< start Q{block.start_question}"
                )

            expected_next = block.end_question + 1

        # Check if all questions are covered
        if sorted_blocks and sorted_blocks[-1].end_question < self.total_questions:
            errors.append(
                f"Incomplete: Questions {sorted_blocks[-1].end_question + 1} to "
                f"{self.total_questions} are not allocated"
            )

        return errors

    def auto_create_default_block(self):
        """Auto-create a default GENERAL block covering all questions"""
        if not self.question_blocks and self.total_questions > 0:
            default_block = QuestionBlock(
                block_type=QuestionBlockType.GENERAL,
                start_question=1,
                end_question=self.total_questions,
                config={'options_per_question': 4}
            )
            self.question_blocks = [default_block]


class Section:
    """Represents a section/subject in the exam"""

    def __init__(self, name: str = "Section", start_q: int = 1, end_q: int = 40, color: str = "#888888"):
        self.name = name
        self.start_question = start_q
        self.end_question = end_q
        self.color = color

    def to_dict(self) -> dict:
        return {
            'name': self.name,
            'start_question': self.start_question,
            'end_question': self.end_question,
            'color': self.color,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Section':
        return cls(
            name=data.get('name', 'Section'),
            start_q=data.get('start_question', 1),
            end_q=data.get('end_question', 40),
            color=data.get('color', '#888888')
        )

    def question_count(self) -> int:
        return self.end_question - self.start_question + 1

    def contains_question(self, q_num: int) -> bool:
        """Check if question number belongs to this section (1-indexed)"""
        return self.start_question <= q_num <= self.end_question


# Initialize directories on module load
Config.ensure_directories()
