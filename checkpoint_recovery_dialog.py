"""
Checkpoint Recovery Dialog
Shown when a previous scan was interrupted and can be resumed
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGroupBox, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime


class CheckpointRecoveryDialog(QDialog):
    """Dialog asking user if they want to resume from checkpoint"""

    def __init__(self, checkpoint_meta: dict, parent=None):
        super().__init__(parent)
        self.checkpoint_meta = checkpoint_meta
        self.resume_requested = False

        self.setWindowTitle("Resume Previous Scan?")
        self.setMinimumWidth(500)
        self.setModal(True)

        self._setup_ui()
        self._apply_theme()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header with icon
        header = QLabel("📁 Previous Scan Detected")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header.setFont(header_font)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Description
        desc = QLabel(
            "A previous scan was interrupted and can be resumed.\n"
            "Would you like to continue from where you left off?"
        )
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(desc)

        # Checkpoint info group
        info_group = QGroupBox("Checkpoint Information")
        info_layout = QVBoxLayout()

        # Parse timestamp
        try:
            checkpoint_time = datetime.fromisoformat(self.checkpoint_meta['timestamp'])
            time_str = checkpoint_time.strftime("%B %d, %Y at %I:%M %p")
            age = datetime.now() - checkpoint_time
            age_hours = age.total_seconds() / 3600

            if age_hours < 1:
                age_str = f"{int(age.total_seconds() / 60)} minutes ago"
            elif age_hours < 24:
                age_str = f"{int(age_hours)} hours ago"
            else:
                age_str = f"{int(age_hours / 24)} days ago"
        except Exception:
            time_str = "Unknown"
            age_str = "Unknown"

        # Info labels
        info_items = [
            ("📅 Saved:", time_str),
            ("⏰ Age:", age_str),
            ("📝 Exam:", self.checkpoint_meta.get('exam_name', 'Unknown')),
            ("✅ Processed:", f"{self.checkpoint_meta.get('processed_count', 0)} sheets"),
            ("❌ Failed:", f"{self.checkpoint_meta.get('failed_count', 0)} sheets"),
            ("📊 Progress:", f"{self.checkpoint_meta.get('progress_percentage', 0)}% complete"),
            ("📄 Total Sheets:", str(self.checkpoint_meta.get('total_sheets', 0)))
        ]

        for label_text, value_text in info_items:
            row = QHBoxLayout()
            label = QLabel(label_text)
            label.setMinimumWidth(120)
            label_font = QFont()
            label_font.setBold(True)
            label.setFont(label_font)

            value = QLabel(value_text)

            row.addWidget(label)
            row.addWidget(value)
            row.addStretch()
            info_layout.addLayout(row)

        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # Warning for old checkpoints
        age_hours = self._get_age_hours()
        if age_hours and age_hours > 24:
            warning = QLabel(
                "⚠️ Warning: This checkpoint is over 24 hours old. "
                "It's recommended to start fresh if the exam settings or answer key have changed."
            )
            warning.setWordWrap(True)
            warning.setStyleSheet("""
                QLabel {
                    background: #FFF3CD;
                    color: #856404;
                    border: 1px solid #FFEEBA;
                    border-radius: 4px;
                    padding: 10px;
                }
            """)
            layout.addWidget(warning)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line)

        # Buttons
        btn_layout = QHBoxLayout()

        self.btn_resume = QPushButton("▶️ Resume from Checkpoint")
        self.btn_resume.setMinimumHeight(40)
        self.btn_resume.clicked.connect(self._on_resume)

        self.btn_fresh = QPushButton("🔄 Start Fresh")
        self.btn_fresh.setMinimumHeight(40)
        self.btn_fresh.clicked.connect(self._on_start_fresh)

        btn_layout.addWidget(self.btn_resume)
        btn_layout.addWidget(self.btn_fresh)

        layout.addLayout(btn_layout)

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
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6BA3D0, stop:1 #5A92BF);
            }
            QLabel {
                color: #212529;
                font-size: 10pt;
            }
        """)

    def _on_resume(self):
        """User chose to resume from checkpoint"""
        self.resume_requested = True
        self.accept()

    def _on_start_fresh(self):
        """User chose to start fresh (discard checkpoint)"""
        self.resume_requested = False
        self.accept()

    def _get_age_hours(self) -> float:
        """Get checkpoint age in hours"""
        try:
            checkpoint_time = datetime.fromisoformat(self.checkpoint_meta['timestamp'])
            age = datetime.now() - checkpoint_time
            return age.total_seconds() / 3600
        except Exception:
            return 0
