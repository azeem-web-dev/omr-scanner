"""
OMR Template Manager
Manages storage, loading, and organization of OMR templates
"""
import os
import json
import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime
from template_schema import OMRTemplate


class TemplateManager:
    """Manages OMR templates with SQLite database"""

    def __init__(self, db_path: Optional[Path] = None):
        if db_path is None:
            db_path = Path.cwd() / "templates" / "templates.db"

        self.db_path = db_path
        self.templates_dir = db_path.parent / "templates_files"

        # Create directories
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)

        # Initialize database
        self._init_database()

    def _init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create templates table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id TEXT UNIQUE NOT NULL,
                template_name TEXT NOT NULL,
                author TEXT,
                version TEXT,
                created_date TEXT,
                modified_date TEXT,
                file_path TEXT NOT NULL,
                total_questions INTEGER,
                paper_size TEXT,
                orientation TEXT,
                category TEXT DEFAULT 'general',
                tags TEXT,
                is_favorite INTEGER DEFAULT 0,
                use_count INTEGER DEFAULT 0,
                description TEXT
            )
        """)

        # Create index for fast searching
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_template_name
            ON templates(template_name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_category
            ON templates(category)
        """)

        conn.commit()
        conn.close()

    def save_template(self, template: OMRTemplate,
                     category: str = "general",
                     tags: List[str] = None,
                     description: str = "") -> str:
        """
        Save template to database and file system

        Args:
            template: OMRTemplate object
            category: Template category
            tags: List of tags
            description: Template description

        Returns:
            Template ID
        """
        # Save template JSON file
        file_name = f"{template.template_id}.json"
        file_path = self.templates_dir / file_name

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(template.to_json())

        # Calculate total questions
        total_questions = 0
        for section in template.answer_sections:
            total_questions += (section.end_question - section.start_question + 1)

        # Save to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        tags_str = ",".join(tags) if tags else ""

        cursor.execute("""
            INSERT OR REPLACE INTO templates
            (template_id, template_name, author, version, created_date, modified_date,
             file_path, total_questions, paper_size, orientation, category, tags, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            template.template_id,
            template.template_name,
            template.author,
            template.version,
            template.created_date,
            template.modified_date,
            str(file_path),
            total_questions,
            template.paper_size.name,
            template.orientation,
            category,
            tags_str,
            description
        ))

        conn.commit()
        conn.close()

        return template.template_id

    def load_template(self, template_id: str) -> Optional[OMRTemplate]:
        """
        Load template by ID

        Args:
            template_id: Unique template identifier

        Returns:
            OMRTemplate object or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT file_path FROM templates WHERE template_id = ?
        """, (template_id,))

        result = cursor.fetchone()
        conn.close()

        if not result:
            return None

        file_path = Path(result[0])
        if not file_path.exists():
            return None

        # Load template from file
        with open(file_path, 'r', encoding='utf-8') as f:
            json_str = f.read()

        # Increment use count
        self._increment_use_count(template_id)

        return OMRTemplate.from_json(json_str)

    def delete_template(self, template_id: str) -> bool:
        """
        Delete template from database and file system

        Args:
            template_id: Template to delete

        Returns:
            True if successful
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get file path
        cursor.execute("""
            SELECT file_path FROM templates WHERE template_id = ?
        """, (template_id,))

        result = cursor.fetchone()
        if not result:
            conn.close()
            return False

        file_path = Path(result[0])

        # Delete from database
        cursor.execute("""
            DELETE FROM templates WHERE template_id = ?
        """, (template_id,))

        conn.commit()
        conn.close()

        # Delete file
        if file_path.exists():
            file_path.unlink()

        return True

    def list_templates(self, category: Optional[str] = None,
                      search_query: Optional[str] = None,
                      favorites_only: bool = False) -> List[dict]:
        """
        List all templates with optional filtering

        Args:
            category: Filter by category
            search_query: Search in template name and description
            favorites_only: Show only favorites

        Returns:
            List of template metadata dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = "SELECT * FROM templates WHERE 1=1"
        params = []

        if category:
            query += " AND category = ?"
            params.append(category)

        if search_query:
            query += " AND (template_name LIKE ? OR description LIKE ?)"
            search_pattern = f"%{search_query}%"
            params.extend([search_pattern, search_pattern])

        if favorites_only:
            query += " AND is_favorite = 1"

        query += " ORDER BY use_count DESC, modified_date DESC"

        cursor.execute(query, params)
        columns = [desc[0] for desc in cursor.description]
        results = cursor.fetchall()

        conn.close()

        templates = []
        for row in results:
            template_dict = dict(zip(columns, row))
            template_dict['tags'] = template_dict['tags'].split(',') if template_dict['tags'] else []
            templates.append(template_dict)

        return templates

    def get_categories(self) -> List[str]:
        """Get all unique categories"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT category FROM templates ORDER BY category
        """)

        categories = [row[0] for row in cursor.fetchall()]
        conn.close()

        return categories

    def toggle_favorite(self, template_id: str) -> bool:
        """Toggle favorite status of template"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE templates
            SET is_favorite = CASE WHEN is_favorite = 0 THEN 1 ELSE 0 END
            WHERE template_id = ?
        """, (template_id,))

        conn.commit()
        conn.close()

        return True

    def _increment_use_count(self, template_id: str):
        """Increment use count for a template"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE templates
            SET use_count = use_count + 1
            WHERE template_id = ?
        """, (template_id,))

        conn.commit()
        conn.close()

    def export_template(self, template_id: str, export_path: Path) -> bool:
        """Export template to external location"""
        template = self.load_template(template_id)
        if not template:
            return False

        with open(export_path, 'w', encoding='utf-8') as f:
            f.write(template.to_json())

        return True

    def import_template(self, import_path: Path,
                       category: str = "imported") -> Optional[str]:
        """Import template from external file"""
        if not import_path.exists():
            return None

        with open(import_path, 'r', encoding='utf-8') as f:
            json_str = f.read()

        template = OMRTemplate.from_json(json_str)
        template.modified_date = datetime.now().isoformat()

        return self.save_template(template, category=category)

    def create_backup(self, backup_path: Path):
        """Create backup of all templates"""
        import shutil

        backup_path.mkdir(parents=True, exist_ok=True)

        # Copy database
        shutil.copy2(self.db_path, backup_path / "templates.db")

        # Copy template files
        templates_backup = backup_path / "templates_files"
        if self.templates_dir.exists():
            shutil.copytree(self.templates_dir, templates_backup, dirs_exist_ok=True)

    def restore_backup(self, backup_path: Path):
        """Restore templates from backup"""
        import shutil

        if not backup_path.exists():
            raise FileNotFoundError(f"Backup not found: {backup_path}")

        # Restore database
        db_backup = backup_path / "templates.db"
        if db_backup.exists():
            shutil.copy2(db_backup, self.db_path)

        # Restore template files
        templates_backup = backup_path / "templates_files"
        if templates_backup.exists():
            shutil.copytree(templates_backup, self.templates_dir, dirs_exist_ok=True)


def create_sample_templates(manager: TemplateManager):
    """Create sample templates for testing"""
    from template_schema import create_default_template, OMRTemplate, HeaderSection, StudentInfoSection, AnswerSection, Rectangle, BubbleConfig, PaperSize, AnchorMark, Point

    # Template 1: Standard 100 Question
    template1 = create_default_template()
    template1.template_name = "Standard 100 Questions"
    template1.author = "System"
    manager.save_template(
        template1,
        category="standard",
        tags=["100q", "4-column", "mcq"],
        description="Standard OMR template with 100 questions in 4 columns"
    )

    # Template 2: 50 Question Simple
    template2 = OMRTemplate()
    template2.template_name = "Simple 50 Questions"
    template2.author = "System"
    template2.header = HeaderSection(
        position=Rectangle(10, 10, 190, 30),
        institution_name="Rise Krishna Sai Polytechnic",
        exam_title="Quiz Exam",
        instructions="Fill bubbles completely"
    )
    template2.student_info = StudentInfoSection(
        position=Rectangle(10, 45, 190, 25),
        roll_number_digits=6
    )

    # 2 columns of 25 questions each
    for i in range(2):
        section = AnswerSection(
            section_id=f"col_{i+1}",
            section_name=f"Questions {i*25+1}-{(i+1)*25}",
            start_question=i*25+1,
            end_question=(i+1)*25,
            position=Rectangle(10 + i*95, 75, 90, 210),
            columns=1
        )
        template2.answer_sections.append(section)

    template2.anchor_marks = [
        AnchorMark(Point(5, 5), 5, "square"),
        AnchorMark(Point(205, 5), 5, "square"),
        AnchorMark(Point(5, 292), 5, "square"),
        AnchorMark(Point(205, 292), 5, "square")
    ]

    manager.save_template(
        template2,
        category="standard",
        tags=["50q", "2-column", "quiz"],
        description="Simple OMR template for 50 question quizzes"
    )

    # Template 3: 160 Question Polytechnic Exam
    template3 = OMRTemplate()
    template3.template_name = "Polytechnic 160 Questions (PCM)"
    template3.author = "System"
    template3.header = HeaderSection(
        position=Rectangle(10, 10, 190, 35),
        institution_name="Rise Krishna Sai Polytechnic",
        exam_title="Polytechnic Entrance Examination",
        instructions="Fill bubbles completely with dark pencil. Each correct answer: +1 mark"
    )
    template3.student_info = StudentInfoSection(
        position=Rectangle(10, 50, 190, 28),
        roll_number_digits=6
    )

    # Physics: 1-40
    template3.answer_sections.append(AnswerSection(
        section_id="physics",
        section_name="Physics (1-40)",
        start_question=1,
        end_question=40,
        position=Rectangle(10, 83, 45, 200),
        columns=1
    ))

    # Chemistry: 41-80
    template3.answer_sections.append(AnswerSection(
        section_id="chemistry",
        section_name="Chemistry (41-80)",
        start_question=41,
        end_question=80,
        position=Rectangle(60, 83, 45, 200),
        columns=1
    ))

    # Math: 81-120
    template3.answer_sections.append(AnswerSection(
        section_id="math1",
        section_name="Mathematics (81-120)",
        start_question=81,
        end_question=120,
        position=Rectangle(110, 83, 45, 200),
        columns=1
    ))

    # Math: 121-160
    template3.answer_sections.append(AnswerSection(
        section_id="math2",
        section_name="Mathematics (121-160)",
        start_question=121,
        end_question=160,
        position=Rectangle(160, 83, 45, 200),
        columns=1
    ))

    template3.anchor_marks = [
        AnchorMark(Point(5, 5), 5, "square"),
        AnchorMark(Point(205, 5), 5, "square"),
        AnchorMark(Point(5, 292), 5, "square"),
        AnchorMark(Point(205, 292), 5, "square")
    ]

    manager.save_template(
        template3,
        category="polytechnic",
        tags=["160q", "pcm", "entrance"],
        description="Polytechnic entrance exam template with Physics, Chemistry, and Mathematics sections"
    )

    print("Created 3 sample templates")


def test_manager():
    """Test the template manager"""
    manager = TemplateManager()

    # Create sample templates
    create_sample_templates(manager)

    # List all templates
    print("\nAll Templates:")
    templates = manager.list_templates()
    for t in templates:
        print(f"  - {t['template_name']} ({t['total_questions']} questions)")

    # Search templates
    print("\nSearch 'polytechnic':")
    results = manager.list_templates(search_query="polytechnic")
    for t in results:
        print(f"  - {t['template_name']}")

    # List categories
    print("\nCategories:")
    categories = manager.get_categories()
    for cat in categories:
        print(f"  - {cat}")


if __name__ == "__main__":
    test_manager()