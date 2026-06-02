"""
Domain Models for OMR Scanner
Represents students, answer sheets, and results
"""
from dataclasses import dataclass, field
from typing import List, Optional
import pandas as pd
from config import ExamSettings, Section


@dataclass
class StudentAnswer:
    """Represents a student's answer to a single question"""
    question_number: int
    student_answer: str  # A, B, C, D, or NULL
    correct_answer: str
    is_correct: bool
    marks_awarded: float
    section: Optional[str] = None

    @property
    def status(self) -> str:
        """Return answer status: Correct, Incorrect, or Skipped"""
        if self.student_answer == "NULL":
            return "Skipped"
        return "Correct" if self.is_correct else "Incorrect"


@dataclass
class StudentResult:
    """Complete results for a student"""
    roll_number: str
    answers: List[StudentAnswer]
    image_index: int = -1
    raw_image: Optional[object] = None  # cv2 image array

    @property
    def total_score(self) -> float:
        """Calculate total marks"""
        return sum(ans.marks_awarded for ans in self.answers)

    @property
    def correct_count(self) -> int:
        return sum(1 for ans in self.answers if ans.is_correct)

    @property
    def incorrect_count(self) -> int:
        return sum(1 for ans in self.answers if ans.status == "Incorrect")

    @property
    def skipped_count(self) -> int:
        return sum(1 for ans in self.answers if ans.status == "Skipped")

    def section_score(self, section: Section) -> float:
        """Calculate score for a specific section"""
        return sum(
            ans.marks_awarded
            for ans in self.answers
            if section.contains_question(ans.question_number)
        )

    def section_correct(self, section: Section) -> int:
        """Count correct answers in a section"""
        return sum(
            1 for ans in self.answers
            if section.contains_question(ans.question_number) and ans.is_correct
        )

    def to_dict(self, settings: ExamSettings) -> dict:
        """Convert to dictionary for CSV export"""
        result = {
            'Roll No': self.roll_number,
            'Total Score': f"{self.total_score:.2f}",
            'Correct': self.correct_count,
            'Incorrect': self.incorrect_count,
            'Skipped': self.skipped_count,
        }

        # Add section-wise scores
        for section in settings.sections:
            result[f'{section.name} Score'] = f"{self.section_score(section):.2f}"
            result[f'{section.name} Correct'] = self.section_correct(section)

        return result

    def to_detailed_dict(self) -> dict:
        """Convert to detailed dictionary with all answers"""
        return {
            'roll_number': self.roll_number,
            'total_score': self.total_score,
            'correct': self.correct_count,
            'incorrect': self.incorrect_count,
            'skipped': self.skipped_count,
            'answers': [
                {
                    'q': ans.question_number,
                    'student': ans.student_answer,
                    'correct': ans.correct_answer,
                    'status': ans.status,
                    'marks': ans.marks_awarded,
                    'section': ans.section,
                }
                for ans in self.answers
            ]
        }


class ResultsManager:
    """Manages collection of student results"""

    def __init__(self, settings: ExamSettings):
        self.settings = settings
        self.results: List[StudentResult] = []

    def add_result(self, result: StudentResult):
        """Add a student result"""
        self.results.append(result)

    def get_result_by_roll(self, roll_number: str) -> Optional[StudentResult]:
        """Find result by roll number"""
        for result in self.results:
            if result.roll_number == roll_number:
                return result
        return None

    def get_result_by_index(self, index: int) -> Optional[StudentResult]:
        """Get result by list index"""
        if 0 <= index < len(self.results):
            return self.results[index]
        return None

    def update_roll_number(self, index: int, new_roll: str):
        """Update a student's roll number"""
        if 0 <= index < len(self.results):
            self.results[index].roll_number = new_roll

    def get_topper(self) -> Optional[StudentResult]:
        """Get the student with highest score"""
        if not self.results:
            return None
        return max(self.results, key=lambda r: r.total_score)

    def get_section_topper(self, section: Section) -> Optional[StudentResult]:
        """Get the student with highest score in a specific section"""
        if not self.results:
            return None
        return max(self.results, key=lambda r: r.section_score(section))

    def get_statistics(self) -> dict:
        """Calculate overall statistics"""
        if not self.results:
            return {}

        total_scores = [r.total_score for r in self.results]
        return {
            'total_students': len(self.results),
            'average_score': sum(total_scores) / len(total_scores),
            'highest_score': max(total_scores),
            'lowest_score': min(total_scores),
            'topper_roll': self.get_topper().roll_number if self.get_topper() else "N/A",
        }

    def export_to_csv(self, filepath: str):
        """Export results to CSV file"""
        if not self.results:
            raise ValueError("No results to export")

        data = [result.to_dict(self.settings) for result in self.results]
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)

    def export_detailed_json(self, filepath: str):
        """Export detailed results including all answers to JSON"""
        import json

        if not self.results:
            raise ValueError("No results to export")

        data = {
            'exam_name': self.settings.name,
            'total_questions': self.settings.total_questions,
            'marking_scheme': {
                'correct': self.settings.marks_correct,
                'wrong': self.settings.marks_wrong,
                'skipped': self.settings.marks_skipped,
            },
            'sections': [s.to_dict() for s in self.settings.sections],
            'statistics': self.get_statistics(),
            'results': [r.to_detailed_dict() for r in self.results],
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def recalculate_all_scores(self, new_answer_key: List[str]):
        """Recalculate all scores with a new answer key"""
        for result in self.results:
            for i, answer in enumerate(result.answers):
                if i < len(new_answer_key):
                    answer.correct_answer = new_answer_key[i]
                    answer.is_correct = (answer.student_answer == answer.correct_answer)

                    # Recalculate marks
                    if answer.status == "Correct":
                        answer.marks_awarded = self.settings.marks_correct
                    elif answer.status == "Incorrect":
                        answer.marks_awarded = self.settings.marks_wrong
                    else:  # Skipped
                        answer.marks_awarded = self.settings.marks_skipped

    def clear_all(self):
        """Clear all results"""
        self.results.clear()


def calculate_marks(student_ans: str, correct_ans: str, settings: ExamSettings) -> tuple[bool, float]:
    """
    Calculate marks for a single answer
    Returns: (is_correct, marks_awarded)
    """
    if student_ans == "NULL":
        return False, settings.marks_skipped

    is_correct = (student_ans == correct_ans)
    if is_correct:
        return True, settings.marks_correct
    else:
        return False, settings.marks_wrong
