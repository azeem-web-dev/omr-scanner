"""
Database Manager for Student Portal
Handles SQLite database operations for storing and retrieving exam results

Schema:
- exams: Stores exam metadata
- results: Stores student results for each exam
"""
import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
import json


# ===== Data Models =====
@dataclass
class ExamRecord:
    """Represents an exam record"""
    id: int
    exam_name: str
    exam_date: str
    total_questions: int
    max_score: float
    created_at: str


@dataclass
class ResultRecord:
    """Represents a student result record"""
    id: int
    exam_id: int
    roll_number: str
    total_score: float
    percentage: float
    correct_count: int
    incorrect_count: int
    skipped_count: int
    section_scores: Optional[str]  # JSON string
    created_at: str


class DatabaseManager:
    """Manages database operations for student portal"""

    def __init__(self, db_path: str = "portal_data.db"):
        """
        Initialize database manager

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.connection = None

    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection (creates if needed)"""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
        return self.connection

    def initialize_db(self):
        """Create database tables if they don't exist"""
        conn = self._get_connection()
        cursor = conn.cursor()

        # Create exams table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_name TEXT NOT NULL,
                exam_date TEXT NOT NULL,
                total_questions INTEGER NOT NULL,
                max_score REAL NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        # Create results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER NOT NULL,
                roll_number TEXT NOT NULL,
                total_score REAL NOT NULL,
                percentage REAL NOT NULL,
                correct_count INTEGER NOT NULL,
                incorrect_count INTEGER NOT NULL,
                skipped_count INTEGER NOT NULL,
                section_scores TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
                UNIQUE(exam_id, roll_number)
            )
        """)

        # Create indices for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_results_exam_id
            ON results(exam_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_results_roll_number
            ON results(roll_number)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_results_total_score
            ON results(total_score DESC)
        """)

        conn.commit()

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None

    # ===== Exam Operations =====
    def create_exam(
        self,
        exam_name: str,
        exam_date: str,
        total_questions: int,
        max_score: float
    ) -> int:
        """
        Create a new exam record

        Returns:
            exam_id: ID of created exam
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO exams (exam_name, exam_date, total_questions, max_score, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (exam_name, exam_date, total_questions, max_score, datetime.now().isoformat()))

        conn.commit()
        return cursor.lastrowid

    def get_exam_by_id(self, exam_id: int) -> Optional[ExamRecord]:
        """Get exam by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM exams WHERE id = ?", (exam_id,))
        row = cursor.fetchone()

        if row:
            return ExamRecord(
                id=row['id'],
                exam_name=row['exam_name'],
                exam_date=row['exam_date'],
                total_questions=row['total_questions'],
                max_score=row['max_score'],
                created_at=row['created_at']
            )
        return None

    def get_all_exams(self) -> List[ExamRecord]:
        """Get all exams ordered by date descending"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM exams ORDER BY exam_date DESC, created_at DESC")
        rows = cursor.fetchall()

        return [
            ExamRecord(
                id=row['id'],
                exam_name=row['exam_name'],
                exam_date=row['exam_date'],
                total_questions=row['total_questions'],
                max_score=row['max_score'],
                created_at=row['created_at']
            )
            for row in rows
        ]

    def get_latest_exam(self) -> Optional[ExamRecord]:
        """Get the most recent exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM exams ORDER BY exam_date DESC, created_at DESC LIMIT 1")
        row = cursor.fetchone()

        if row:
            return ExamRecord(
                id=row['id'],
                exam_name=row['exam_name'],
                exam_date=row['exam_date'],
                total_questions=row['total_questions'],
                max_score=row['max_score'],
                created_at=row['created_at']
            )
        return None

    def delete_exam(self, exam_id: int) -> bool:
        """Delete an exam and all its results"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM results WHERE exam_id = ?", (exam_id,))
        cursor.execute("DELETE FROM exams WHERE id = ?", (exam_id,))

        conn.commit()
        return cursor.rowcount > 0

    # ===== Result Operations =====
    def insert_result(
        self,
        exam_id: int,
        roll_number: str,
        total_score: float,
        percentage: float,
        correct_count: int,
        incorrect_count: int,
        skipped_count: int,
        section_scores: Optional[dict] = None
    ) -> int:
        """
        Insert a student result

        Returns:
            result_id: ID of inserted result
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # Convert section_scores dict to JSON string
        section_scores_json = None
        if section_scores:
            section_scores_json = json.dumps(section_scores)

        try:
            cursor.execute("""
                INSERT INTO results (
                    exam_id, roll_number, total_score, percentage,
                    correct_count, incorrect_count, skipped_count,
                    section_scores, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                exam_id, roll_number, total_score, percentage,
                correct_count, incorrect_count, skipped_count,
                section_scores_json, datetime.now().isoformat()
            ))

            conn.commit()
            return cursor.lastrowid

        except sqlite3.IntegrityError:
            # Duplicate roll number for this exam - update instead
            cursor.execute("""
                UPDATE results
                SET total_score = ?, percentage = ?,
                    correct_count = ?, incorrect_count = ?, skipped_count = ?,
                    section_scores = ?
                WHERE exam_id = ? AND roll_number = ?
            """, (
                total_score, percentage,
                correct_count, incorrect_count, skipped_count,
                section_scores_json, exam_id, roll_number
            ))
            conn.commit()
            return cursor.lastrowid

    def get_result_by_roll(self, exam_id: int, roll_number: str) -> Optional[ResultRecord]:
        """Get a student's result for a specific exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM results
            WHERE exam_id = ? AND roll_number = ?
        """, (exam_id, roll_number))

        row = cursor.fetchone()

        if row:
            return ResultRecord(
                id=row['id'],
                exam_id=row['exam_id'],
                roll_number=row['roll_number'],
                total_score=row['total_score'],
                percentage=row['percentage'],
                correct_count=row['correct_count'],
                incorrect_count=row['incorrect_count'],
                skipped_count=row['skipped_count'],
                section_scores=row['section_scores'],
                created_at=row['created_at']
            )
        return None

    def get_all_results_for_exam(self, exam_id: int) -> List[ResultRecord]:
        """Get all results for a specific exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM results
            WHERE exam_id = ?
            ORDER BY total_score DESC
        """, (exam_id,))

        rows = cursor.fetchall()

        return [
            ResultRecord(
                id=row['id'],
                exam_id=row['exam_id'],
                roll_number=row['roll_number'],
                total_score=row['total_score'],
                percentage=row['percentage'],
                correct_count=row['correct_count'],
                incorrect_count=row['incorrect_count'],
                skipped_count=row['skipped_count'],
                section_scores=row['section_scores'],
                created_at=row['created_at']
            )
            for row in rows
        ]

    # ===== Statistics Operations =====
    def get_exam_student_count(self, exam_id: int) -> int:
        """Get total number of students for an exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) as count FROM results WHERE exam_id = ?", (exam_id,))
        row = cursor.fetchone()

        return row['count'] if row else 0

    def get_exam_average_score(self, exam_id: int) -> float:
        """Get average score for an exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT AVG(total_score) as avg FROM results WHERE exam_id = ?", (exam_id,))
        row = cursor.fetchone()

        return round(row['avg'], 2) if row and row['avg'] else 0.0

    def get_exam_highest_score(self, exam_id: int) -> float:
        """Get highest score for an exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT MAX(total_score) as max FROM results WHERE exam_id = ?", (exam_id,))
        row = cursor.fetchone()

        return row['max'] if row and row['max'] else 0.0

    def get_exam_lowest_score(self, exam_id: int) -> float:
        """Get lowest score for an exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT MIN(total_score) as min FROM results WHERE exam_id = ?", (exam_id,))
        row = cursor.fetchone()

        return row['min'] if row and row['min'] else 0.0

    def get_student_rank(self, exam_id: int, roll_number: str) -> Optional[int]:
        """Get a student's rank in the exam (1-indexed)"""
        conn = self._get_connection()
        cursor = conn.cursor()

        # Get the student's score first
        cursor.execute("""
            SELECT total_score FROM results
            WHERE exam_id = ? AND roll_number = ?
        """, (exam_id, roll_number))

        score_row = cursor.fetchone()
        if not score_row:
            return None

        student_score = score_row['total_score']

        # Count how many students have a higher score
        cursor.execute("""
            SELECT COUNT(*) + 1 as rank FROM results
            WHERE exam_id = ? AND total_score > ?
        """, (exam_id, student_score))

        rank_row = cursor.fetchone()
        return rank_row['rank'] if rank_row else None

    def get_top_performers(self, exam_id: int, limit: int = 10) -> List[ResultRecord]:
        """Get top N performers for an exam"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM results
            WHERE exam_id = ?
            ORDER BY total_score DESC
            LIMIT ?
        """, (exam_id, limit))

        rows = cursor.fetchall()

        return [
            ResultRecord(
                id=row['id'],
                exam_id=row['exam_id'],
                roll_number=row['roll_number'],
                total_score=row['total_score'],
                percentage=row['percentage'],
                correct_count=row['correct_count'],
                incorrect_count=row['incorrect_count'],
                skipped_count=row['skipped_count'],
                section_scores=row['section_scores'],
                created_at=row['created_at']
            )
            for row in rows
        ]
