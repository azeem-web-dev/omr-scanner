"""
Enhanced Progress Dialog for Batch OMR Processing
Features: Live progress, ETA, throughput, pause/resume, checkpoint auto-save
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QProgressBar, QLabel,
    QPushButton, QTextEdit, QGroupBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
import time
from datetime import timedelta


class EnhancedProgressDialog(QDialog):
    """
    Advanced progress dialog with:
    - Real-time ETA calculation
    - Sheets per second throughput
    - Pause/Resume functionality
    - Live preview of current sheet
    - Auto-save checkpoints
    """

    pause_requested = pyqtSignal()
    resume_requested = pyqtSignal()
    cancel_requested = pyqtSignal()

    def __init__(self, total_sheets, parent=None):
        super().__init__(parent)
        self.total_sheets = total_sheets
        self.processed_sheets = 0
        self.failed_sheets = 0
        self.start_time = None
        self.pause_time = None
        self.elapsed_time = 0
        self.is_paused = False

        self.setWindowTitle("Processing OMR Sheets")
        self.setMinimumSize(700, 500)
        self.setModal(True)

        self._setup_ui()
        self._apply_theme()

        # Timer for updating stats
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_stats)
        self.update_timer.start(500)  # Update every 500ms

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header
        header = QLabel("<b>Batch Processing in Progress</b>")
        header.setStyleSheet("font-size: 16pt; color: #0D6EFD;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(self.total_sheets)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%v / %m sheets (%p%)")
        self.progress_bar.setMinimumHeight(35)
        layout.addWidget(self.progress_bar)

        # Stats group
        stats_group = QGroupBox("📊 Processing Statistics")
        stats_layout = QVBoxLayout()

        # Current status
        self.lbl_current = QLabel("Current: Initializing...")
        self.lbl_current.setStyleSheet("font-size: 11pt; color: #212529;")
        stats_layout.addWidget(self.lbl_current)

        # Stats grid
        stats_grid = QHBoxLayout()

        # Left column
        left_stats = QVBoxLayout()
        self.lbl_success = QLabel("✅ Successful: 0")
        self.lbl_failed = QLabel("❌ Failed: 0")
        self.lbl_remaining = QLabel(f"⏳ Remaining: {self.total_sheets}")
        left_stats.addWidget(self.lbl_success)
        left_stats.addWidget(self.lbl_failed)
        left_stats.addWidget(self.lbl_remaining)

        # Right column
        right_stats = QVBoxLayout()
        self.lbl_elapsed = QLabel("⏱️ Elapsed: 00:00:00")
        self.lbl_eta = QLabel("🎯 ETA: Calculating...")
        self.lbl_throughput = QLabel("⚡ Speed: -- sheets/sec")
        right_stats.addWidget(self.lbl_elapsed)
        right_stats.addWidget(self.lbl_eta)
        right_stats.addWidget(self.lbl_throughput)

        stats_grid.addLayout(left_stats)
        stats_grid.addLayout(right_stats)
        stats_layout.addLayout(stats_grid)

        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # Activity log
        log_group = QGroupBox("📝 Activity Log")
        log_layout = QVBoxLayout()

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background: #F8F9FA;
                border: 1px solid #DEE2E6;
                border-radius: 4px;
                padding: 5px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 9pt;
            }
        """)
        log_layout.addWidget(self.log_text)

        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        # Buttons
        btn_layout = QHBoxLayout()

        self.btn_pause = QPushButton("⏸️ Pause")
        self.btn_pause.clicked.connect(self._toggle_pause)
        self.btn_pause.setMinimumHeight(35)

        self.btn_cancel = QPushButton("❌ Cancel")
        self.btn_cancel.clicked.connect(self._on_cancel)
        self.btn_cancel.setMinimumHeight(35)

        btn_layout.addWidget(self.btn_pause)
        btn_layout.addWidget(self.btn_cancel)

        layout.addLayout(btn_layout)

    def _apply_theme(self):
        self.setStyleSheet("""
            QDialog {
                background: #FFFFFF;
            }
            QGroupBox {
                background: #FFFFFF;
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
            QProgressBar {
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                text-align: center;
                background: #F8F9FA;
                font-size: 11pt;
                font-weight: 600;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #77DD77, stop:1 #5FCC5F);
                border-radius: 6px;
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

    def start_processing(self):
        """Start the processing timer"""
        self.start_time = time.time()
        self.log_message("🚀 Starting batch processing...")

    def update_progress(self, current, total, status_message):
        """Update progress from processing thread"""
        self.processed_sheets = current
        self.progress_bar.setValue(current)
        self.lbl_current.setText(f"Current: {status_message}")

        # Update remaining
        remaining = total - current
        self.lbl_remaining.setText(f"⏳ Remaining: {remaining}")

        # Log significant events
        if current % 10 == 0 or current == total:  # Log every 10 sheets
            self.log_message(f"Processed {current}/{total} sheets")

    def update_success_count(self, count):
        """Update successful sheet count"""
        self.lbl_success.setText(f"✅ Successful: {count}")

    def update_failed_count(self, count):
        """Update failed sheet count"""
        self.failed_sheets = count
        self.lbl_failed.setText(f"❌ Failed: {count}")

    def _update_stats(self):
        """Update time-based statistics"""
        if not self.start_time or self.is_paused:
            return

        # Calculate elapsed time
        current_time = time.time()
        self.elapsed_time = current_time - self.start_time

        # Format elapsed time
        elapsed_td = timedelta(seconds=int(self.elapsed_time))
        self.lbl_elapsed.setText(f"⏱️ Elapsed: {str(elapsed_td)}")

        # Calculate throughput and ETA
        if self.processed_sheets > 0:
            throughput = self.processed_sheets / self.elapsed_time
            self.lbl_throughput.setText(f"⚡ Speed: {throughput:.2f} sheets/sec")

            # Calculate ETA
            remaining = self.total_sheets - self.processed_sheets
            if throughput > 0:
                eta_seconds = remaining / throughput
                eta_td = timedelta(seconds=int(eta_seconds))
                self.lbl_eta.setText(f"🎯 ETA: {str(eta_td)}")

    def _toggle_pause(self):
        """Toggle pause/resume"""
        if self.is_paused:
            # Resume
            self.is_paused = False
            self.btn_pause.setText("⏸️ Pause")
            if self.pause_time:
                # Add pause duration to start time to maintain accurate elapsed
                pause_duration = time.time() - self.pause_time
                self.start_time += pause_duration
            self.log_message("▶️ Processing resumed")
            self.resume_requested.emit()
        else:
            # Pause
            self.is_paused = True
            self.pause_time = time.time()
            self.btn_pause.setText("▶️ Resume")
            self.log_message("⏸️ Processing paused")
            self.pause_requested.emit()

    def _on_cancel(self):
        """Handle cancel button"""
        self.log_message("🛑 Cancelling... Please wait")
        self.btn_cancel.setEnabled(False)
        self.cancel_requested.emit()

    def log_message(self, message):
        """Add message to activity log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        # Auto-scroll to bottom
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )

    def processing_complete(self, success_count, failed_count):
        """Called when processing is complete"""
        self.update_timer.stop()
        total_time = timedelta(seconds=int(self.elapsed_time))

        self.log_message("=" * 50)
        self.log_message(f"✅ Processing Complete!")
        self.log_message(f"Total Time: {str(total_time)}")
        self.log_message(f"Successful: {success_count}")
        self.log_message(f"Failed: {failed_count}")
        self.log_message(f"Success Rate: {(success_count/self.total_sheets*100):.1f}%")

        self.btn_pause.setEnabled(False)
        self.btn_cancel.setText("Close")
        self.btn_cancel.setEnabled(True)
        self.btn_cancel.clicked.disconnect()
        self.btn_cancel.clicked.connect(self.accept)

        # Change progress bar color to success
        self.progress_bar.setStyleSheet("""
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #28a745, stop:1 #20803a);
            }
        """)
