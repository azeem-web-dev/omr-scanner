"""
Analytics Dialog with Charts and Visualizations
Displays comprehensive exam analytics with interactive charts
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QGroupBox,
    QScrollArea, QWidget, QHeaderView, QGridLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from analytics_engine import AnalyticsEngine
from models import ResultsManager
from config import ExamSettings

# Try to import matplotlib for charts
try:
    import matplotlib
    matplotlib.use('Qt5Agg')
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class AnalyticsDialog(QDialog):
    """Main analytics dialog with multiple tabs"""

    def __init__(self, results_manager: ResultsManager, settings: ExamSettings, parent=None):
        super().__init__(parent)
        self.results_manager = results_manager
        self.settings = settings
        self.analytics = AnalyticsEngine(results_manager, settings)

        self.setWindowTitle("Exam Analytics & Reports")
        self.setMinimumSize(1200, 800)

        self._setup_ui()
        self._apply_theme()
        self._populate_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        # Header
        header = QLabel(f"<b>Analytics: {self.settings.name}</b>")
        header.setStyleSheet("font-size: 16pt; color: #0D6EFD;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Tab widget for different analysis views
        self.tabs = QTabWidget()

        # Tab 1: Overview
        self.tab_overview = self._create_overview_tab()
        self.tabs.addTab(self.tab_overview, "📊 Overview")

        # Tab 2: Score Distribution
        self.tab_scores = self._create_scores_tab()
        self.tabs.addTab(self.tab_scores, "📈 Score Distribution")

        # Tab 3: Question Analysis
        self.tab_questions = self._create_questions_tab()
        self.tabs.addTab(self.tab_questions, "❓ Question Analysis")

        # Tab 4: Section Analysis
        if self.settings.sections:
            self.tab_sections = self._create_sections_tab()
            self.tabs.addTab(self.tab_sections, "📚 Section Analysis")

        # Tab 5: Top Performers
        self.tab_toppers = self._create_toppers_tab()
        self.tabs.addTab(self.tab_toppers, "🏆 Top Performers")

        layout.addWidget(self.tabs)

        # Buttons
        btn_layout = QHBoxLayout()

        btn_export_pdf = QPushButton("📄 Export PDF Report")
        btn_export_pdf.clicked.connect(self._export_pdf_report)
        btn_export_pdf.setMinimumHeight(35)

        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        btn_close.setMinimumHeight(35)

        btn_layout.addWidget(btn_export_pdf)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)

        layout.addLayout(btn_layout)

    def _create_overview_tab(self) -> QWidget:
        """Create overview tab with basic statistics"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Statistics summary
        stats_group = QGroupBox("Basic Statistics")
        stats_layout = QGridLayout()

        self.lbl_total_students = QLabel()
        self.lbl_mean_score = QLabel()
        self.lbl_median_score = QLabel()
        self.lbl_std_dev = QLabel()
        self.lbl_min_score = QLabel()
        self.lbl_max_score = QLabel()

        stats_layout.addWidget(QLabel("<b>Total Students:</b>"), 0, 0)
        stats_layout.addWidget(self.lbl_total_students, 0, 1)

        stats_layout.addWidget(QLabel("<b>Mean Score:</b>"), 1, 0)
        stats_layout.addWidget(self.lbl_mean_score, 1, 1)

        stats_layout.addWidget(QLabel("<b>Median Score:</b>"), 2, 0)
        stats_layout.addWidget(self.lbl_median_score, 2, 1)

        stats_layout.addWidget(QLabel("<b>Standard Deviation:</b>"), 0, 2)
        stats_layout.addWidget(self.lbl_std_dev, 0, 3)

        stats_layout.addWidget(QLabel("<b>Min Score:</b>"), 1, 2)
        stats_layout.addWidget(self.lbl_min_score, 1, 3)

        stats_layout.addWidget(QLabel("<b>Max Score:</b>"), 2, 2)
        stats_layout.addWidget(self.lbl_max_score, 2, 3)

        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # Grade distribution
        grade_group = QGroupBox("Grade Distribution")
        grade_layout = QVBoxLayout()

        self.table_grades = QTableWidget()
        self.table_grades.setColumnCount(2)
        self.table_grades.setHorizontalHeaderLabels(["Grade", "Students"])
        self.table_grades.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_grades.setMaximumHeight(250)

        grade_layout.addWidget(self.table_grades)
        grade_group.setLayout(grade_layout)
        layout.addWidget(grade_group)

        # Chart placeholder
        if MATPLOTLIB_AVAILABLE:
            self.overview_chart = self._create_grade_chart()
            layout.addWidget(self.overview_chart)

        layout.addStretch()
        return tab

    def _create_scores_tab(self) -> QWidget:
        """Create score distribution tab with histogram"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        if MATPLOTLIB_AVAILABLE:
            self.score_histogram = self._create_score_histogram()
            layout.addWidget(self.score_histogram)

            # Percentiles table
            percentile_group = QGroupBox("Score Percentiles")
            percentile_layout = QVBoxLayout()

            self.table_percentiles = QTableWidget()
            self.table_percentiles.setColumnCount(2)
            self.table_percentiles.setHorizontalHeaderLabels(["Percentile", "Score"])
            self.table_percentiles.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            self.table_percentiles.setMaximumHeight(200)

            percentile_layout.addWidget(self.table_percentiles)
            percentile_group.setLayout(percentile_layout)
            layout.addWidget(percentile_group)
        else:
            layout.addWidget(QLabel("Matplotlib not available. Install matplotlib to view charts."))

        layout.addStretch()
        return tab

    def _create_questions_tab(self) -> QWidget:
        """Create question analysis tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Difficulty ranking
        difficulty_group = QGroupBox("Question Difficulty Ranking (Hardest First)")
        difficulty_layout = QVBoxLayout()

        self.table_difficulty = QTableWidget()
        self.table_difficulty.setColumnCount(5)
        self.table_difficulty.setHorizontalHeaderLabels([
            "Rank", "Question #", "Accuracy %", "Difficulty", "Discrimination"
        ])
        self.table_difficulty.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        difficulty_layout.addWidget(self.table_difficulty)
        difficulty_group.setLayout(difficulty_layout)
        layout.addWidget(difficulty_group)

        return tab

    def _create_sections_tab(self) -> QWidget:
        """Create section analysis tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Section statistics table
        section_group = QGroupBox("Section-wise Performance")
        section_layout = QVBoxLayout()

        self.table_sections = QTableWidget()
        self.table_sections.setColumnCount(7)
        self.table_sections.setHorizontalHeaderLabels([
            "Section", "Questions", "Mean", "Median", "Std Dev", "Max Marks", "Avg %"
        ])
        self.table_sections.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        section_layout.addWidget(self.table_sections)
        section_group.setLayout(section_layout)
        layout.addWidget(section_group)

        # Section comparison chart
        if MATPLOTLIB_AVAILABLE:
            self.section_chart = self._create_section_chart()
            layout.addWidget(self.section_chart)

        layout.addStretch()
        return tab

    def _create_toppers_tab(self) -> QWidget:
        """Create top performers tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        toppers_group = QGroupBox("Top 10 Performers")
        toppers_layout = QVBoxLayout()

        self.table_toppers = QTableWidget()
        self.table_toppers.setColumnCount(6)
        self.table_toppers.setHorizontalHeaderLabels([
            "Rank", "Roll Number", "Score", "Correct", "Wrong", "Percentage"
        ])
        self.table_toppers.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        toppers_layout.addWidget(self.table_toppers)
        toppers_group.setLayout(toppers_layout)
        layout.addWidget(toppers_group)

        layout.addStretch()
        return tab

    def _create_grade_chart(self):
        """Create grade distribution bar chart"""
        if not MATPLOTLIB_AVAILABLE:
            return QLabel("Charts not available")

        canvas = ChartCanvas(self, width=8, height=4)
        return canvas

    def _create_score_histogram(self):
        """Create score distribution histogram"""
        if not MATPLOTLIB_AVAILABLE:
            return QLabel("Charts not available")

        canvas = ChartCanvas(self, width=10, height=5)
        return canvas

    def _create_section_chart(self):
        """Create section comparison bar chart"""
        if not MATPLOTLIB_AVAILABLE:
            return QLabel("Charts not available")

        canvas = ChartCanvas(self, width=10, height=5)
        return canvas

    def _populate_data(self):
        """Populate all tabs with analysis data"""
        # Overview tab
        basic_stats = self.analytics.get_basic_statistics()
        if basic_stats:
            self.lbl_total_students.setText(str(basic_stats['total_students']))
            self.lbl_mean_score.setText(f"{basic_stats['mean']:.2f}")
            self.lbl_median_score.setText(f"{basic_stats['median']:.2f}")
            self.lbl_std_dev.setText(f"{basic_stats['std_dev']:.2f}")
            self.lbl_min_score.setText(f"{basic_stats['min_score']:.2f}")
            self.lbl_max_score.setText(f"{basic_stats['max_score']:.2f}")

        # Grade distribution
        grade_dist = self.analytics.get_grade_distribution()
        if grade_dist:
            self.table_grades.setRowCount(len(grade_dist))
            for row, (grade, count) in enumerate(grade_dist.items()):
                self.table_grades.setItem(row, 0, QTableWidgetItem(grade))
                self.table_grades.setItem(row, 1, QTableWidgetItem(str(count)))

            # Update grade chart
            if MATPLOTLIB_AVAILABLE and hasattr(self, 'overview_chart'):
                self._update_grade_chart(grade_dist)

        # Percentiles
        percentiles = self.analytics.get_percentiles()
        if percentiles and hasattr(self, 'table_percentiles'):
            self.table_percentiles.setRowCount(len(percentiles))
            for row, (percentile, score) in enumerate(percentiles.items()):
                self.table_percentiles.setItem(row, 0, QTableWidgetItem(percentile))
                self.table_percentiles.setItem(row, 1, QTableWidgetItem(f"{score:.2f}"))

        # Score histogram
        if MATPLOTLIB_AVAILABLE and hasattr(self, 'score_histogram'):
            score_dist = self.analytics.get_score_distribution()
            if score_dist:
                self._update_score_histogram(score_dist)

        # Question difficulty
        difficulty_ranking = self.analytics.get_question_difficulty_ranking()
        if difficulty_ranking:
            self.table_difficulty.setRowCount(len(difficulty_ranking[:20]))  # Show top 20
            for row, q_data in enumerate(difficulty_ranking[:20]):
                self.table_difficulty.setItem(row, 0, QTableWidgetItem(str(q_data['rank'])))
                self.table_difficulty.setItem(row, 1, QTableWidgetItem(str(q_data['question_number'])))
                self.table_difficulty.setItem(row, 2, QTableWidgetItem(f"{q_data['accuracy']:.1f}%"))
                self.table_difficulty.setItem(row, 3, QTableWidgetItem(q_data['difficulty']))
                self.table_difficulty.setItem(row, 4, QTableWidgetItem(f"{q_data['discrimination']:.3f}"))

        # Section analysis
        if hasattr(self, 'table_sections'):
            section_stats = self.analytics.get_section_analysis()
            if section_stats:
                self.table_sections.setRowCount(len(section_stats))
                for row, section in enumerate(section_stats):
                    self.table_sections.setItem(row, 0, QTableWidgetItem(section['name']))
                    self.table_sections.setItem(row, 1, QTableWidgetItem(str(section['total_questions'])))
                    self.table_sections.setItem(row, 2, QTableWidgetItem(f"{section['mean_score']:.2f}"))
                    self.table_sections.setItem(row, 3, QTableWidgetItem(f"{section['median_score']:.2f}"))
                    self.table_sections.setItem(row, 4, QTableWidgetItem(f"{section['std_dev']:.2f}"))
                    self.table_sections.setItem(row, 5, QTableWidgetItem(f"{section['max_marks']:.0f}"))
                    self.table_sections.setItem(row, 6, QTableWidgetItem(f"{section['average_percentage']:.1f}%"))

                # Update section chart
                if MATPLOTLIB_AVAILABLE and hasattr(self, 'section_chart'):
                    self._update_section_chart(section_stats)

        # Top performers
        top_performers = self.analytics.get_top_performers(10)
        if top_performers:
            self.table_toppers.setRowCount(len(top_performers))
            for row, performer in enumerate(top_performers):
                self.table_toppers.setItem(row, 0, QTableWidgetItem(str(performer['rank'])))
                self.table_toppers.setItem(row, 1, QTableWidgetItem(performer['roll_number']))
                self.table_toppers.setItem(row, 2, QTableWidgetItem(f"{performer['total_score']:.2f}"))
                self.table_toppers.setItem(row, 3, QTableWidgetItem(str(performer['correct_count'])))
                self.table_toppers.setItem(row, 4, QTableWidgetItem(str(performer['wrong_count'])))
                self.table_toppers.setItem(row, 5, QTableWidgetItem(f"{performer['percentage']:.1f}%"))

    def _update_grade_chart(self, grade_dist: dict):
        """Update grade distribution chart"""
        if not MATPLOTLIB_AVAILABLE:
            return

        canvas = self.overview_chart
        canvas.axes.clear()

        grades = list(grade_dist.keys())
        counts = list(grade_dist.values())

        canvas.axes.bar(range(len(grades)), counts, color='#7CB9E8', edgecolor='#0D6EFD')
        canvas.axes.set_xticks(range(len(grades)))
        canvas.axes.set_xticklabels(grades, rotation=45, ha='right')
        canvas.axes.set_ylabel('Number of Students')
        canvas.axes.set_title('Grade Distribution')
        canvas.axes.grid(axis='y', alpha=0.3)

        canvas.draw()

    def _update_score_histogram(self, score_dist: dict):
        """Update score distribution histogram"""
        if not MATPLOTLIB_AVAILABLE:
            return

        canvas = self.score_histogram
        canvas.axes.clear()

        bins = score_dist['bins']
        frequencies = score_dist['frequencies']

        canvas.axes.bar(range(len(bins)), frequencies, color='#77DD77', edgecolor='#1e8a3e')
        canvas.axes.set_xticks(range(len(bins)))
        canvas.axes.set_xticklabels(bins, rotation=45, ha='right')
        canvas.axes.set_xlabel('Score Range')
        canvas.axes.set_ylabel('Number of Students')
        canvas.axes.set_title('Score Distribution')
        canvas.axes.grid(axis='y', alpha=0.3)

        canvas.draw()

    def _update_section_chart(self, section_stats: list):
        """Update section comparison chart"""
        if not MATPLOTLIB_AVAILABLE:
            return

        canvas = self.section_chart
        canvas.axes.clear()

        sections = [s['name'] for s in section_stats]
        percentages = [s['average_percentage'] for s in section_stats]

        canvas.axes.bar(range(len(sections)), percentages, color='#FFD700', edgecolor='#FF9800')
        canvas.axes.set_xticks(range(len(sections)))
        canvas.axes.set_xticklabels(sections, rotation=45, ha='right')
        canvas.axes.set_ylabel('Average Percentage')
        canvas.axes.set_title('Section-wise Performance')
        canvas.axes.set_ylim(0, 100)
        canvas.axes.grid(axis='y', alpha=0.3)

        canvas.draw()

    def _export_pdf_report(self):
        """Export analytics as PDF report"""
        from report_generator import ReportGenerator

        try:
            generator = ReportGenerator(self.analytics, self.settings)
            filename = generator.generate_report()

            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(
                self,
                "Report Generated",
                f"Analytics report saved to:\n{filename}"
            )
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Export Error", f"Failed to generate report: {e}")

    def _apply_theme(self):
        self.setStyleSheet("""
            QDialog {
                background: #FFFFFF;
            }
            QGroupBox {
                background: #F8F9FA;
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                margin-top: 10px;
                padding: 15px 10px 10px 10px;
                font-weight: 600;
                font-size: 11pt;
                color: #0D6EFD;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                background: #FFFFFF;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7CB9E8, stop:1 #6BA3D0);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 11pt;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8FC9F0, stop:1 #7CB9E8);
            }
            QTableWidget {
                background: #FFFFFF;
                border: 1px solid #DEE2E6;
                gridline-color: #DEE2E6;
            }
            QHeaderView::section {
                background: #E9ECEF;
                padding: 8px;
                border: none;
                font-weight: 600;
            }
        """)


class ChartCanvas(FigureCanvasQTAgg):
    """Matplotlib canvas for embedding charts"""

    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)
        self.setParent(parent)
