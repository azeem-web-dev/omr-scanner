"""
PDF Report Generator for Analytics
Generates comprehensive PDF reports with statistics and charts
"""
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
    PageBreak, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from analytics_engine import AnalyticsEngine
from config import Config, ExamSettings


class ReportGenerator:
    """Generate PDF analytics reports"""

    def __init__(self, analytics: AnalyticsEngine, settings: ExamSettings):
        """
        Initialize report generator

        Args:
            analytics: AnalyticsEngine with analyzed data
            settings: ExamSettings for exam configuration
        """
        self.analytics = analytics
        self.settings = settings
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Create custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            textColor=colors.HexColor('#0D6EFD'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))

        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#212529'),
            spaceBefore=16,
            spaceAfter=8,
            fontName='Helvetica-Bold'
        ))

        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubheading',
            parent=self.styles['Heading2'],
            fontSize=13,
            textColor=colors.HexColor('#495057'),
            spaceBefore=10,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        ))

    def generate_report(self, output_dir: str = None) -> str:
        """
        Generate comprehensive PDF report

        Args:
            output_dir: Directory to save report (defaults to current directory)

        Returns:
            Path to generated PDF file
        """
        if output_dir is None:
            output_dir = Path.cwd()
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        exam_name_safe = self.settings.name.replace(" ", "_")
        filename = output_dir / f"Analytics_Report_{exam_name_safe}_{timestamp}.pdf"

        # Create PDF
        doc = SimpleDocTemplate(
            str(filename),
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )

        # Build content
        story = []

        # Title page
        story.extend(self._create_title_page())

        # Basic statistics
        story.extend(self._create_basic_stats_section())

        # Grade distribution
        story.extend(self._create_grade_distribution_section())

        # Section analysis
        if self.settings.sections:
            story.extend(self._create_section_analysis())

        # Question difficulty
        story.extend(self._create_question_difficulty_section())

        # Top performers
        story.extend(self._create_top_performers_section())

        # Build PDF
        doc.build(story)

        return str(filename)

    def _create_title_page(self) -> list:
        """Create title page elements"""
        elements = []

        # Title
        title = Paragraph(
            f"<b>Exam Analytics Report</b>",
            self.styles['CustomTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))

        # Exam info
        info_data = [
            ["Exam Name:", self.settings.name],
            ["Total Questions:", str(self.settings.total_questions)],
            ["Report Generated:", datetime.now().strftime("%B %d, %Y at %I:%M %p")],
            ["Organization:", Config.ORGANIZATION],
        ]

        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#495057')),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))

        elements.append(info_table)
        elements.append(Spacer(1, 0.5*inch))

        # Summary box
        basic_stats = self.analytics.get_basic_statistics()
        if basic_stats:
            summary_data = [
                ["Total Students", "Mean Score", "Median Score"],
                [
                    str(basic_stats['total_students']),
                    f"{basic_stats['mean']:.2f}",
                    f"{basic_stats['median']:.2f}"
                ],
            ]

            summary_table = Table(summary_data, colWidths=[2*inch, 2*inch, 2*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7CB9E8')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('TOPPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
            ]))

            elements.append(summary_table)

        elements.append(PageBreak())
        return elements

    def _create_basic_stats_section(self) -> list:
        """Create basic statistics section"""
        elements = []

        heading = Paragraph("Basic Statistics", self.styles['CustomHeading'])
        elements.append(heading)
        elements.append(Spacer(1, 0.1*inch))

        basic_stats = self.analytics.get_basic_statistics()
        if basic_stats:
            stats_data = [
                ["Statistic", "Value"],
                ["Total Students", str(basic_stats['total_students'])],
                ["Mean Score", f"{basic_stats['mean']:.2f}"],
                ["Median Score", f"{basic_stats['median']:.2f}"],
                ["Standard Deviation", f"{basic_stats['std_dev']:.2f}"],
                ["Minimum Score", f"{basic_stats['min_score']:.2f}"],
                ["Maximum Score", f"{basic_stats['max_score']:.2f}"],
                ["Range", f"{basic_stats['range']:.2f}"],
            ]

            stats_table = Table(stats_data, colWidths=[3*inch, 3*inch])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E9ECEF')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
            ]))

            elements.append(stats_table)

        elements.append(Spacer(1, 0.3*inch))
        return elements

    def _create_grade_distribution_section(self) -> list:
        """Create grade distribution section"""
        elements = []

        heading = Paragraph("Grade Distribution", self.styles['CustomHeading'])
        elements.append(heading)
        elements.append(Spacer(1, 0.1*inch))

        grade_dist = self.analytics.get_grade_distribution()
        if grade_dist:
            grade_data = [["Grade", "Students", "Percentage"]]

            total_students = sum(grade_dist.values())

            for grade, count in grade_dist.items():
                percentage = (count / total_students * 100) if total_students > 0 else 0
                grade_data.append([
                    grade,
                    str(count),
                    f"{percentage:.1f}%"
                ])

            grade_table = Table(grade_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
            grade_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E9ECEF')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
            ]))

            elements.append(grade_table)

        elements.append(Spacer(1, 0.3*inch))
        return elements

    def _create_section_analysis(self) -> list:
        """Create section analysis section"""
        elements = []

        heading = Paragraph("Section-wise Performance", self.styles['CustomHeading'])
        elements.append(heading)
        elements.append(Spacer(1, 0.1*inch))

        section_stats = self.analytics.get_section_analysis()
        if section_stats:
            section_data = [["Section", "Questions", "Mean", "Avg %"]]

            for section in section_stats:
                section_data.append([
                    section['name'],
                    str(section['total_questions']),
                    f"{section['mean_score']:.2f}",
                    f"{section['average_percentage']:.1f}%"
                ])

            section_table = Table(section_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
            section_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E9ECEF')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
            ]))

            elements.append(section_table)

        elements.append(Spacer(1, 0.3*inch))
        return elements

    def _create_question_difficulty_section(self) -> list:
        """Create question difficulty ranking section"""
        elements = []

        heading = Paragraph("Question Difficulty Ranking (Top 15 Hardest)", self.styles['CustomHeading'])
        elements.append(heading)
        elements.append(Spacer(1, 0.1*inch))

        difficulty_ranking = self.analytics.get_question_difficulty_ranking()
        if difficulty_ranking:
            diff_data = [["Rank", "Q#", "Accuracy", "Difficulty", "Discrimination"]]

            for q in difficulty_ranking[:15]:  # Top 15
                diff_data.append([
                    str(q['rank']),
                    str(q['question_number']),
                    f"{q['accuracy']:.1f}%",
                    q['difficulty'],
                    f"{q['discrimination']:.3f}"
                ])

            diff_table = Table(diff_data, colWidths=[0.8*inch, 0.8*inch, 1.5*inch, 1.5*inch, 1.5*inch])
            diff_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E9ECEF')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
            ]))

            elements.append(diff_table)

        elements.append(PageBreak())
        return elements

    def _create_top_performers_section(self) -> list:
        """Create top performers section"""
        elements = []

        heading = Paragraph("Top 10 Performers", self.styles['CustomHeading'])
        elements.append(heading)
        elements.append(Spacer(1, 0.1*inch))

        top_performers = self.analytics.get_top_performers(10)
        if top_performers:
            topper_data = [["Rank", "Roll Number", "Score", "Correct", "Percentage"]]

            for performer in top_performers:
                topper_data.append([
                    str(performer['rank']),
                    performer['roll_number'],
                    f"{performer['total_score']:.2f}",
                    str(performer['correct_count']),
                    f"{performer['percentage']:.1f}%"
                ])

            topper_table = Table(topper_data, colWidths=[1*inch, 1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])

            # Base table style
            table_style = [
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FFD700')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
            ]

            # Highlight top 3 performers (only if they exist)
            num_performers = len(top_performers)
            if num_performers >= 1:
                table_style.append(('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#FFE57F')))  # Rank 1
            if num_performers >= 2:
                table_style.append(('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#FFF9C4')))  # Rank 2
            if num_performers >= 3:
                table_style.append(('BACKGROUND', (0, 3), (-1, 3), colors.HexColor('#FFFDE7')))  # Rank 3

            topper_table.setStyle(TableStyle(table_style))

            elements.append(topper_table)

        elements.append(Spacer(1, 0.3*inch))

        # Footer
        footer = Paragraph(
            f"<i>Report generated by {Config.APP_NAME} v{Config.VERSION}</i>",
            ParagraphStyle(
                'Footer',
                parent=self.styles['Normal'],
                fontSize=9,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
        )
        elements.append(Spacer(1, 0.5*inch))
        elements.append(footer)

        return elements
