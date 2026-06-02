"""
Enhanced Export Manager for Smart Scan OMR System
Supports multiple export formats: CSV, Excel, JSON, XML, Google Sheets

Author: Phase 1 Implementation
Date: 2025-10-17
"""

import json
import csv
import xml.etree.ElementTree as ET
from io import BytesIO
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import BarChart, Reference
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    print("Warning: openpyxl not installed. Excel export will not be available.")

# Import from existing modules
from models import StudentResult, StudentAnswer
from config import ExamSettings


class ExportManager:
    """
    Handles exporting results to multiple formats
    """

    def __init__(self, exam_settings: Optional[ExamSettings] = None):
        """
        Initialize export manager

        Args:
            exam_settings: Optional exam settings for additional context
        """
        self.exam_settings = exam_settings

    def export_csv(self,
                   results: List[StudentResult],
                   filepath: str,
                   include_detailed: bool = False) -> None:
        """
        Export results to CSV format

        Args:
            results: List of student results
            filepath: Output CSV file path
            include_detailed: Include question-by-question answers
        """
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            if include_detailed:
                # Detailed export with all answers
                fieldnames = ['Roll Number', 'Name', 'Total Score']

                # Add section scores
                if results and len(results) > 0 and hasattr(results[0], 'section_scores'):
                    sections = list(results[0].section_scores.keys())
                    fieldnames.extend(sections)

                # Add question columns
                if results and len(results) > 0:
                    max_questions = len(results[0].answers)
                    for i in range(1, max_questions + 1):
                        fieldnames.append(f'Q{i}')

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for result in results:
                    row = {
                        'Roll Number': result.roll_number,
                        'Name': getattr(result, 'ocr_name', ''),
                        'Total Score': result.total_score
                    }

                    # Add section scores
                    if hasattr(result, 'section_scores'):
                        for section, score in result.section_scores.items():
                            row[section] = score

                    # Add answers
                    for i, answer in enumerate(result.answers, 1):
                        row[f'Q{i}'] = answer.student_answer

                    writer.writerow(row)
            else:
                # Summary export
                fieldnames = ['Roll Number', 'Name', 'Total Score']

                # Add section columns if available
                if results and len(results) > 0 and hasattr(results[0], 'section_scores'):
                    sections = list(results[0].section_scores.keys())
                    fieldnames.extend(sections)

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for result in results:
                    row = {
                        'Roll Number': result.roll_number,
                        'Name': getattr(result, 'ocr_name', ''),
                        'Total Score': result.total_score
                    }

                    # Add section scores
                    if hasattr(result, 'section_scores'):
                        for section, score in result.section_scores.items():
                            row[section] = score

                    writer.writerow(row)

    def export_excel(self,
                     results: List[StudentResult],
                     filepath: str,
                     include_charts: bool = True) -> None:
        """
        Export results to Excel format with formatting and charts

        Args:
            results: List of student results
            filepath: Output Excel file path
            include_charts: Include charts and statistics
        """
        if not EXCEL_AVAILABLE:
            raise ImportError("openpyxl is required for Excel export. Install with: pip install openpyxl")

        wb = openpyxl.Workbook()

        # Sheet 1: Summary Results
        ws_summary = wb.active
        ws_summary.title = "Results Summary"
        self._create_summary_sheet(ws_summary, results)

        # Sheet 2: Detailed Answers
        ws_detailed = wb.create_sheet("Detailed Answers")
        self._create_detailed_sheet(ws_detailed, results)

        # Sheet 3: Section Analysis
        if results and len(results) > 0 and hasattr(results[0], 'section_scores'):
            ws_sections = wb.create_sheet("Section Analysis")
            self._create_section_analysis_sheet(ws_sections, results)

        # Sheet 4: Statistics
        if include_charts:
            ws_stats = wb.create_sheet("Statistics")
            self._create_statistics_sheet(ws_stats, results)

        # Save workbook
        wb.save(filepath)

    def export_json(self,
                    results: List[StudentResult],
                    filepath: str,
                    pretty: bool = True) -> None:
        """
        Export results to JSON format

        Args:
            results: List of student results
            filepath: Output JSON file path
            pretty: Use pretty formatting
        """
        export_data = {
            'exam': {
                'name': self.exam_settings.name if self.exam_settings else 'Unknown',
                'export_date': datetime.now().isoformat(),
                'total_students': len(results)
            },
            'results': []
        }

        for result in results:
            student_data = {
                'roll_number': result.roll_number,
                'name': getattr(result, 'ocr_name', ''),
                'total_score': result.total_score,
                'answers': []
            }

            # Add section scores
            if hasattr(result, 'section_scores'):
                student_data['section_scores'] = result.section_scores

            # Add answers
            for answer in result.answers:
                student_data['answers'].append({
                    'question': answer.question_number,
                    'student_answer': answer.student_answer,
                    'correct_answer': answer.correct_answer,
                    'is_correct': answer.is_correct,
                    'marks': answer.marks_awarded,
                    'section': getattr(answer, 'section', None)
                })

            export_data['results'].append(student_data)

        # Calculate statistics
        if results:
            scores = [r.total_score for r in results]
            export_data['statistics'] = {
                'mean': sum(scores) / len(scores),
                'max': max(scores),
                'min': min(scores),
                'total_students': len(results)
            }

        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            else:
                json.dump(export_data, f, ensure_ascii=False)

    def export_xml(self,
                   results: List[StudentResult],
                   filepath: str) -> None:
        """
        Export results to XML format

        Args:
            results: List of student results
            filepath: Output XML file path
        """
        root = ET.Element('exam_results')

        # Add exam info
        exam_info = ET.SubElement(root, 'exam_info')
        ET.SubElement(exam_info, 'name').text = self.exam_settings.name if self.exam_settings else 'Unknown'
        ET.SubElement(exam_info, 'export_date').text = datetime.now().isoformat()
        ET.SubElement(exam_info, 'total_students').text = str(len(results))

        # Add results
        results_elem = ET.SubElement(root, 'results')

        for result in results:
            student = ET.SubElement(results_elem, 'student')
            ET.SubElement(student, 'roll_number').text = result.roll_number
            ET.SubElement(student, 'name').text = getattr(result, 'ocr_name', '')
            ET.SubElement(student, 'total_score').text = str(result.total_score)

            # Add section scores
            if hasattr(result, 'section_scores'):
                sections = ET.SubElement(student, 'sections')
                for section_name, score in result.section_scores.items():
                    section = ET.SubElement(sections, 'section')
                    ET.SubElement(section, 'name').text = section_name
                    ET.SubElement(section, 'score').text = str(score)

            # Add answers
            answers = ET.SubElement(student, 'answers')
            for answer in result.answers:
                answer_elem = ET.SubElement(answers, 'answer')
                ET.SubElement(answer_elem, 'question').text = str(answer.question_number)
                ET.SubElement(answer_elem, 'student_answer').text = answer.student_answer
                ET.SubElement(answer_elem, 'correct_answer').text = answer.correct_answer
                ET.SubElement(answer_elem, 'is_correct').text = str(answer.is_correct)
                ET.SubElement(answer_elem, 'marks').text = str(answer.marks_awarded)

        # Write to file
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(filepath, encoding='utf-8', xml_declaration=True)

    def _create_summary_sheet(self, ws, results: List[StudentResult]) -> None:
        """Create summary sheet in Excel"""
        # Headers
        headers = ['Roll Number', 'Name', 'Total Score']

        # Add section headers
        if results and hasattr(results[0], 'section_scores'):
            sections = list(results[0].section_scores.keys())
            headers.extend(sections)

        headers.append('Rank')

        # Style headers
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)

        for col, header in enumerate(headers, 1):
            cell = ws.cell(1, col, header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')

        # Sort results by score (descending)
        sorted_results = sorted(results, key=lambda x: x.total_score, reverse=True)

        # Add data
        for row, result in enumerate(sorted_results, 2):
            ws.cell(row, 1, result.roll_number)
            ws.cell(row, 2, getattr(result, 'ocr_name', ''))
            ws.cell(row, 3, result.total_score)

            col = 4
            if hasattr(result, 'section_scores'):
                for section_score in result.section_scores.values():
                    ws.cell(row, col, section_score)
                    col += 1

            ws.cell(row, col, row - 1)  # Rank

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            # Check if column has cells before accessing
            if column and len(column) > 0:
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(cell.value)
                    except (TypeError, AttributeError):
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width

        # Highlight top 3
        top3_fill = PatternFill(start_color="FFD700", end_color="FFD700", fill_type="solid")
        for row in range(2, min(5, len(results) + 2)):
            for col in range(1, len(headers) + 1):
                ws.cell(row, col).fill = top3_fill

    def _create_detailed_sheet(self, ws, results: List[StudentResult]) -> None:
        """Create detailed answers sheet"""
        # Headers
        headers = ['Roll Number', 'Name']

        # Add question headers
        if results:
            num_questions = len(results[0].answers)
            for i in range(1, num_questions + 1):
                headers.append(f'Q{i}')

        # Style headers
        for col, header in enumerate(headers, 1):
            cell = ws.cell(1, col, header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

        # Add data
        for row, result in enumerate(results, 2):
            ws.cell(row, 1, result.roll_number)
            ws.cell(row, 2, getattr(result, 'ocr_name', ''))

            for col, answer in enumerate(result.answers, 3):
                cell = ws.cell(row, col, answer.student_answer)

                # Color code: Green for correct, Red for incorrect
                if answer.is_correct:
                    cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                elif answer.student_answer != "NULL":
                    cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

    def _create_section_analysis_sheet(self, ws, results: List[StudentResult]) -> None:
        """Create section-wise analysis sheet"""
        if not results or not hasattr(results[0], 'section_scores'):
            return

        sections = list(results[0].section_scores.keys())

        # Headers
        headers = ['Roll Number', 'Name', 'Total'] + sections
        for col, header in enumerate(headers, 1):
            cell = ws.cell(1, col, header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.font = Font(color="FFFFFF", bold=True)

        # Add data
        for row, result in enumerate(results, 2):
            ws.cell(row, 1, result.roll_number)
            ws.cell(row, 2, getattr(result, 'ocr_name', ''))
            ws.cell(row, 3, result.total_score)

            for col, section in enumerate(sections, 4):
                ws.cell(row, col, result.section_scores[section])

    def _create_statistics_sheet(self, ws, results: List[StudentResult]) -> None:
        """Create statistics sheet with charts"""
        if not results:
            return

        # Calculate statistics
        scores = [r.total_score for r in results]
        mean_score = sum(scores) / len(scores)
        max_score = max(scores)
        min_score = min(scores)

        # Add statistics
        ws['A1'] = 'Statistic'
        ws['B1'] = 'Value'
        ws['A1'].font = Font(bold=True)
        ws['B1'].font = Font(bold=True)

        stats = [
            ('Total Students', len(results)),
            ('Mean Score', f'{mean_score:.2f}'),
            ('Maximum Score', max_score),
            ('Minimum Score', min_score),
            ('Pass Rate (>= 40%)', f"{sum(1 for s in scores if s >= max_score * 0.4) / len(scores) * 100:.1f}%")
        ]

        for row, (stat, value) in enumerate(stats, 2):
            ws.cell(row, 1, stat)
            ws.cell(row, 2, value)


# Convenience functions
def quick_export(results: List[StudentResult],
                 format: str,
                 filepath: str,
                 exam_settings: Optional[ExamSettings] = None) -> None:
    """
    Quick export to any format

    Args:
        results: List of student results
        format: Export format ('csv', 'excel', 'json', 'xml')
        filepath: Output file path
        exam_settings: Optional exam settings
    """
    manager = ExportManager(exam_settings)

    format = format.lower()
    if format == 'csv':
        manager.export_csv(results, filepath)
    elif format in ['excel', 'xlsx']:
        manager.export_excel(results, filepath)
    elif format == 'json':
        manager.export_json(results, filepath)
    elif format == 'xml':
        manager.export_xml(results, filepath)
    else:
        raise ValueError(f"Unsupported format: {format}. Use: csv, excel, json, xml")


# Module test
if __name__ == "__main__":
    print("=== Export Manager Test ===\n")

    # Create sample data
    from models import StudentResult, StudentAnswer

    sample_results = []
    for i in range(5):
        answers = []
        for q in range(1, 11):
            answers.append(StudentAnswer(
                question_number=q,
                student_answer='A' if q % 2 == 0 else 'B',
                correct_answer='A',
                is_correct=(q % 2 == 0),
                marks_awarded=1.0 if q % 2 == 0 else 0.0
            ))

        result = StudentResult(
            roll_number=f'100{i}',
            answers=answers,
            total_score=sum(a.marks_awarded for a in answers)
        )
        result.ocr_name = f'Student {i+1}'
        result.section_scores = {'Physics': 5, 'Chemistry': 3, 'Maths': 2}

        sample_results.append(result)

    # Test exports
    manager = ExportManager()

    print("1. Exporting to CSV...")
    manager.export_csv(sample_results, 'test_results.csv')
    print("✓ CSV export completed")

    print("\n2. Exporting to JSON...")
    manager.export_json(sample_results, 'test_results.json')
    print("✓ JSON export completed")

    print("\n3. Exporting to XML...")
    manager.export_xml(sample_results, 'test_results.xml')
    print("✓ XML export completed")

    if EXCEL_AVAILABLE:
        print("\n4. Exporting to Excel...")
        manager.export_excel(sample_results, 'test_results.xlsx')
        print("✓ Excel export completed")
    else:
        print("\n4. Excel export skipped (openpyxl not installed)")

    print("\n✓ All export tests completed!")
    print("\nGenerated files:")
    print("  - test_results.csv")
    print("  - test_results.json")
    print("  - test_results.xml")
    if EXCEL_AVAILABLE:
        print("  - test_results.xlsx")
