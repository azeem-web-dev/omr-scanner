"""
Domain Models for OMR Scanner
Represents students, answer sheets, and results
"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import pandas as pd
import json
from config import ExamSettings, Section, QuestionBlockType


@dataclass
class StudentAnswer:
    """Represents a student's answer to a single question"""
    question_number: int
    student_answer: str  # For simple: "A", for complex: JSON string or simplified string
    correct_answer: str
    is_correct: bool
    marks_awarded: float
    section: Optional[str] = None

    # Phase 2: Advanced Question Types support
    block_type: QuestionBlockType = QuestionBlockType.GENERAL
    answer_data: Optional[Dict[str, Any]] = None  # Parsed complex answer (for X-MATRIX, NUMERICAL, etc.)

    @property
    def status(self) -> str:
        """Return answer status: Correct, Incorrect, or Skipped"""
        if self.student_answer == "NULL":
            return "Skipped"
        return "Correct" if self.is_correct else "Incorrect"

    @property
    def simple_answer(self) -> str:
        """Get simple string representation (backward compatible)"""
        if self.block_type == QuestionBlockType.GENERAL:
            return self.student_answer
        elif self.answer_data:
            # For complex types, return summary string
            if self.block_type == QuestionBlockType.NUMERICAL:
                return self.answer_data.get('value', 'NULL')
            elif self.block_type == QuestionBlockType.ALPHANUMERIC:
                return self.answer_data.get('value', 'NULL')
            elif self.block_type == QuestionBlockType.X_MATRIX:
                # Return as "A:P,B:Q,C:R,D:S" format
                answers = self.answer_data.get('answers', {})
                if answers:
                    return ','.join([f"{k}:{v}" for k, v in sorted(answers.items())])
                return 'NULL'
            elif self.block_type == QuestionBlockType.Y_MATRIX:
                # Return as "T,F,T,F" format
                answers = self.answer_data.get('answers', [])
                if answers:
                    return ','.join([a[0] for a in answers])  # First letter: T or F
                return 'NULL'
        return self.student_answer

    def to_dict_detailed(self) -> dict:
        """Convert to detailed dictionary (includes answer_data)"""
        result = {
            'question_number': self.question_number,
            'student_answer': self.student_answer,
            'correct_answer': self.correct_answer,
            'is_correct': self.is_correct,
            'marks_awarded': self.marks_awarded,
            'section': self.section,
            'block_type': self.block_type.value,
        }
        if self.answer_data:
            result['answer_data'] = self.answer_data
        return result


@dataclass
class StudentResult:
    """Complete results for a student"""
    roll_number: str
    answers: List[StudentAnswer]
    image_index: int = -1
    raw_image: Optional[object] = None  # cv2 image array

    # OCR fields (for handwriting recognition)
    student_name: Optional[str] = None
    ocr_roll_number: Optional[str] = None  # OCR-detected roll number
    name_confidence: float = 0.0
    roll_ocr_confidence: float = 0.0

    # Phase 4: Candidate Database integration
    candidate_name: Optional[str] = None  # From candidate database
    father_name: Optional[str] = None  # From candidate database
    group: Optional[str] = None  # From candidate database
    section_code: Optional[str] = None  # From candidate database (section like A, B, C)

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

    def subject_score(self, subject_name: str, settings: ExamSettings) -> float:
        """Calculate score for a specific subject (using Subject Master allocations)"""
        if not settings.enable_subject_master:
            return 0.0

        # Find allocations for this subject
        total_score = 0.0
        for allocation in settings.subject_allocations:
            if allocation.subject_name == subject_name:
                for ans in self.answers:
                    if allocation.contains_question(ans.question_number):
                        total_score += ans.marks_awarded

        return total_score

    def subject_correct(self, subject_name: str, settings: ExamSettings) -> int:
        """Count correct answers in a subject"""
        if not settings.enable_subject_master:
            return 0

        count = 0
        for allocation in settings.subject_allocations:
            if allocation.subject_name == subject_name:
                for ans in self.answers:
                    if allocation.contains_question(ans.question_number) and ans.is_correct:
                        count += 1

        return count

    def subject_total_questions(self, subject_name: str, settings: ExamSettings) -> int:
        """Get total questions for a subject"""
        if not settings.enable_subject_master:
            return 0

        total = 0
        for allocation in settings.subject_allocations:
            if allocation.subject_name == subject_name:
                total += allocation.question_count()

        return total

    def to_dict(self, settings: ExamSettings) -> dict:
        """Convert to dictionary for CSV export"""
        result = {
            'Roll No': self.roll_number,
        }

        # Phase 4: Add candidate information if available
        if self.candidate_name:
            result['Name'] = self.candidate_name
        if self.father_name:
            result['Father Name'] = self.father_name
        if self.group:
            result['Group'] = self.group
        if self.section_code:
            result['Section'] = self.section_code

        # Scores and counts
        result.update({
            'Total Score': f"{self.total_score:.2f}",
            'Correct': self.correct_count,
            'Incorrect': self.incorrect_count,
            'Skipped': self.skipped_count,
        })

        # Add subject-wise scores (if Subject Master is enabled)
        if settings.enable_subject_master:
            for subject in settings.subjects:
                result[f'{subject.name} Score'] = f"{self.subject_score(subject.name, settings):.2f}"
                result[f'{subject.name} Correct'] = self.subject_correct(subject.name, settings)
                total_qs = self.subject_total_questions(subject.name, settings)
                if total_qs > 0:
                    result[f'{subject.name} %'] = f"{(self.subject_correct(subject.name, settings) / total_qs * 100):.1f}%"
        else:
            # Add section-wise scores (legacy mode)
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

    def get_subject_topper(self, subject_name: str) -> Optional[StudentResult]:
        """Get the student with highest score in a specific subject"""
        if not self.results:
            return None
        return max(self.results, key=lambda r: r.subject_score(subject_name, self.settings))

    def get_subject_statistics(self, subject_name: str) -> dict:
        """Calculate statistics for a specific subject"""
        if not self.results:
            return {}

        subject_scores = [r.subject_score(subject_name, self.settings) for r in self.results]
        topper = self.get_subject_topper(subject_name)

        return {
            'average_score': sum(subject_scores) / len(subject_scores) if subject_scores else 0,
            'highest_score': max(subject_scores) if subject_scores else 0,
            'lowest_score': min(subject_scores) if subject_scores else 0,
            'topper_roll': topper.roll_number if topper else "N/A",
        }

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
            'statistics': self.get_statistics(),
            'results': [r.to_detailed_dict() for r in self.results],
        }

        # Add subject information if Subject Master is enabled
        if self.settings.enable_subject_master:
            data['subject_master_enabled'] = True
            data['subjects'] = [s.to_dict() for s in self.settings.subjects]
            data['subject_allocations'] = [a.to_dict() for a in self.settings.subject_allocations]
            data['subject_statistics'] = {
                subject.name: self.get_subject_statistics(subject.name)
                for subject in self.settings.subjects
            }
        else:
            data['subject_master_enabled'] = False
            data['sections'] = [s.to_dict() for s in self.settings.sections]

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
