"""
Analytics Engine for OMR Scanner
Provides statistical analysis, item analysis, and performance metrics
"""
import numpy as np
from typing import List, Dict, Tuple, Optional
from collections import Counter
from models import StudentResult, ResultsManager
from config import ExamSettings


class AnalyticsEngine:
    """Statistical analysis engine for OMR results"""

    def __init__(self, results_manager: ResultsManager, settings: ExamSettings):
        """
        Initialize analytics engine

        Args:
            results_manager: ResultsManager containing all student results
            settings: ExamSettings with exam configuration
        """
        self.results_manager = results_manager
        self.settings = settings
        self.results = results_manager.results

    def get_basic_statistics(self) -> Dict:
        """Get basic statistical measures"""
        if not self.results:
            return {}

        scores = [r.total_score for r in self.results]

        return {
            'total_students': len(self.results),
            'mean': np.mean(scores),
            'median': np.median(scores),
            'std_dev': np.std(scores),
            'min_score': np.min(scores),
            'max_score': np.max(scores),
            'range': np.max(scores) - np.min(scores),
            'variance': np.var(scores),
        }

    def get_percentiles(self, percentiles: List[int] = [25, 50, 75, 90, 95]) -> Dict:
        """Calculate score percentiles"""
        if not self.results:
            return {}

        scores = [r.total_score for r in self.results]
        return {
            f'p{p}': np.percentile(scores, p)
            for p in percentiles
        }

    def get_score_distribution(self, num_bins: int = 10) -> Dict:
        """
        Get score distribution for histogram

        Args:
            num_bins: Number of bins for grouping scores

        Returns:
            Dictionary with bin ranges and frequencies
        """
        if not self.results:
            return {'bins': [], 'frequencies': []}

        scores = [r.total_score for r in self.results]
        frequencies, bin_edges = np.histogram(scores, bins=num_bins)

        # Create bin labels (e.g., "0-10", "10-20")
        bins = [f"{int(bin_edges[i])}-{int(bin_edges[i+1])}" for i in range(len(bin_edges)-1)]

        return {
            'bins': bins,
            'frequencies': frequencies.tolist(),
            'bin_edges': bin_edges.tolist()
        }

    def get_grade_distribution(self) -> Dict:
        """
        Calculate grade distribution based on common grading scale

        Returns:
            Dictionary with grade ranges and student counts
        """
        if not self.results:
            return {}

        # Define grading scale (percentage-based)
        max_marks = self.settings.total_questions * self.settings.marks_correct
        grades = {
            'A+ (90-100%)': 0,
            'A (80-89%)': 0,
            'B+ (70-79%)': 0,
            'B (60-69%)': 0,
            'C (50-59%)': 0,
            'D (40-49%)': 0,
            'F (<40%)': 0,
        }

        for result in self.results:
            percentage = (result.total_score / max_marks) * 100 if max_marks > 0 else 0

            if percentage >= 90:
                grades['A+ (90-100%)'] += 1
            elif percentage >= 80:
                grades['A (80-89%)'] += 1
            elif percentage >= 70:
                grades['B+ (70-79%)'] += 1
            elif percentage >= 60:
                grades['B (60-69%)'] += 1
            elif percentage >= 50:
                grades['C (50-59%)'] += 1
            elif percentage >= 40:
                grades['D (40-49%)'] += 1
            else:
                grades['F (<40%)'] += 1

        return grades

    def get_question_analysis(self, question_num: int) -> Dict:
        """
        Analyze performance on a specific question

        Args:
            question_num: Question number (1-indexed)

        Returns:
            Dictionary with question analysis
        """
        if not self.results:
            return {}

        correct_count = 0
        wrong_count = 0
        skipped_count = 0
        answer_choices = Counter()

        for result in self.results:
            if question_num <= len(result.answers):
                answer = result.answers[question_num - 1]

                if answer.is_correct:
                    correct_count += 1
                elif answer.student_answer == 'NULL':
                    skipped_count += 1
                else:
                    wrong_count += 1

                answer_choices[answer.student_answer] += 1

        total = len(self.results)

        return {
            'question_number': question_num,
            'total_attempts': total,
            'correct_count': correct_count,
            'wrong_count': wrong_count,
            'skipped_count': skipped_count,
            'accuracy_percentage': (correct_count / total * 100) if total > 0 else 0,
            'difficulty_level': self._calculate_difficulty(correct_count, total),
            'discrimination_index': self._calculate_discrimination(question_num),
            'answer_distribution': dict(answer_choices),
        }

    def _calculate_difficulty(self, correct_count: int, total: int) -> str:
        """Calculate difficulty level based on accuracy"""
        if total == 0:
            return "Unknown"

        accuracy = (correct_count / total) * 100

        if accuracy >= 80:
            return "Easy"
        elif accuracy >= 50:
            return "Medium"
        else:
            return "Hard"

    def _calculate_discrimination(self, question_num: int) -> float:
        """
        Calculate discrimination index for a question
        Measures how well a question differentiates between high and low performers

        Returns:
            Discrimination index (-1 to 1, higher is better)
        """
        if not self.results or len(self.results) < 4:
            return 0.0

        # Sort students by total score
        sorted_results = sorted(self.results, key=lambda r: r.total_score, reverse=True)

        # Get top 27% and bottom 27% (standard practice)
        n_group = max(1, int(len(sorted_results) * 0.27))
        top_group = sorted_results[:n_group]
        bottom_group = sorted_results[-n_group:]

        # Count correct answers in each group
        top_correct = sum(
            1 for r in top_group
            if question_num <= len(r.answers) and r.answers[question_num - 1].is_correct
        )

        bottom_correct = sum(
            1 for r in bottom_group
            if question_num <= len(r.answers) and r.answers[question_num - 1].is_correct
        )

        # Discrimination index = (Top - Bottom) / N
        discrimination = (top_correct - bottom_correct) / n_group if n_group > 0 else 0

        return round(discrimination, 3)

    def get_all_questions_analysis(self) -> List[Dict]:
        """Get analysis for all questions"""
        return [
            self.get_question_analysis(q_num)
            for q_num in range(1, self.settings.total_questions + 1)
        ]

    def get_section_analysis(self) -> List[Dict]:
        """Analyze performance by section/subject"""
        if not self.settings.sections or not self.results:
            return []

        section_stats = []

        for section in self.settings.sections:
            section_scores = []
            section_questions = range(section.start_question, section.end_question + 1)

            for result in self.results:
                # Calculate marks for this section
                section_marks = sum(
                    answer.marks_awarded
                    for answer in result.answers
                    if answer.question_number in section_questions
                )
                section_scores.append(section_marks)

            max_section_marks = len(section_questions) * self.settings.marks_correct

            section_stats.append({
                'name': section.name,
                'start_question': section.start_question,
                'end_question': section.end_question,
                'total_questions': section.question_count(),
                'max_marks': max_section_marks,
                'mean_score': np.mean(section_scores),
                'median_score': np.median(section_scores),
                'std_dev': np.std(section_scores),
                'min_score': np.min(section_scores),
                'max_score': np.max(section_scores),
                'average_percentage': (np.mean(section_scores) / max_section_marks * 100) if max_section_marks > 0 else 0,
            })

        return section_stats

    def get_top_performers(self, n: int = 10) -> List[Dict]:
        """Get top N performers"""
        if not self.results:
            return []

        sorted_results = sorted(self.results, key=lambda r: r.total_score, reverse=True)
        top_n = sorted_results[:n]

        max_marks = self.settings.total_questions * self.settings.marks_correct

        return [
            {
                'rank': idx + 1,
                'roll_number': r.roll_number,
                'total_score': r.total_score,
                'correct_count': r.correct_count,
                'wrong_count': r.incorrect_count,
                'skipped_count': r.skipped_count,
                'percentage': (r.total_score / max_marks * 100) if max_marks > 0 else 0,
            }
            for idx, r in enumerate(top_n)
        ]

    def get_question_difficulty_ranking(self) -> List[Dict]:
        """Rank questions by difficulty (hardest to easiest)"""
        question_stats = self.get_all_questions_analysis()

        # Sort by accuracy (ascending = hardest first)
        sorted_questions = sorted(
            question_stats,
            key=lambda q: q['accuracy_percentage']
        )

        return [
            {
                'rank': idx + 1,
                'question_number': q['question_number'],
                'accuracy': q['accuracy_percentage'],
                'difficulty': q['difficulty_level'],
                'discrimination': q['discrimination_index'],
            }
            for idx, q in enumerate(sorted_questions)
        ]

    def get_comprehensive_report(self) -> Dict:
        """Generate comprehensive analysis report"""
        return {
            'basic_statistics': self.get_basic_statistics(),
            'percentiles': self.get_percentiles(),
            'score_distribution': self.get_score_distribution(),
            'grade_distribution': self.get_grade_distribution(),
            'section_analysis': self.get_section_analysis(),
            'top_performers': self.get_top_performers(10),
            'question_difficulty': self.get_question_difficulty_ranking()[:20],  # Top 20 hardest
            'total_questions_analyzed': self.settings.total_questions,
            'exam_name': self.settings.name,
        }
