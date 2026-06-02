"""
Configuration Management for Smart Scan OMR System
Handles environment variables, credentials, and application settings
"""
import os
import json
from pathlib import Path
from typing import Optional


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

    # OMR Detection Parameters
    ROI_ROLLNO = (97, 43, 577, 210)  # Roll number region coordinates
    ROI_ANSWERS = (70, 218, 1720, 1548)  # Answer bubbles region coordinates

    # Bubble Detection Settings
    BUBBLE_AREA_MIN = 300
    BUBBLE_AREA_MAX = 5000
    BUBBLE_CIRCULARITY_THRESHOLD = 0.5
    BUBBLE_FILL_THRESHOLD = 0.10  # 10% difference to detect multiple marks

    # Roll Number Detection
    ROLLNO_DIGITS = 6
    ROLLNO_ROWS = 6
    ROLLNO_COLS = 10
    ROLLNO_MIN_BUBBLES = 30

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
