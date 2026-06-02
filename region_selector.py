"""
Visual OMR Region Selector
Allows users to click-and-drag to mark regions on OMR sheet for automatic coordinate extraction
"""
import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from pathlib import Path
import json
import cv2
import numpy as np
from pdf2image import convert_from_path


class RegionType:
    """Region types for selection"""
    ROLL_GRID = "roll_grid"
    ROLL_OCR = "roll_ocr"
    NAME_OCR = "name_ocr"
    ANSWERS = "answers"


class SelectionOverlay(QWidget):
    """Transparent overlay for drawing selection rectangle"""

    selection_changed = pyqtSignal(QRect)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.start_point = None
        self.end_point = None
        self.selecting = False
        self.current_rect = QRect()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_point = event.pos()
            self.selecting = True

    def mouseMoveEvent(self, event):
        if self.selecting:
            self.end_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.selecting:
            self.end_point = event.pos()
            self.selecting = False

            # Calculate rectangle
            x1 = min(self.start_point.x(), self.end_point.x())
            y1 = min(self.start_point.y(), self.end_point.y())
            x2 = max(self.start_point.x(), self.end_point.x())
            y2 = max(self.start_point.y(), self.end_point.y())

            self.current_rect = QRect(x1, y1, x2 - x1, y2 - y1)
            self.selection_changed.emit(self.current_rect)
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self.selecting and self.start_point and self.end_point:
            # Draw selection rectangle while dragging
            x1 = min(self.start_point.x(), self.end_point.x())
            y1 = min(self.start_point.y(), self.end_point.y())
            x2 = max(self.start_point.x(), self.end_point.x())
            y2 = max(self.start_point.y(), self.end_point.y())

            rect = QRect(x1, y1, x2 - x1, y2 - y1)

            # Semi-transparent fill
            painter.setBrush(QBrush(QColor(30, 138, 62, 50)))
            painter.setPen(QPen(QColor(30, 138, 62), 2, Qt.PenStyle.DashLine))
            painter.drawRect(rect)

        elif not self.current_rect.isNull():
            # Draw final selection
            painter.setBrush(QBrush(QColor(30, 138, 62, 30)))
            painter.setPen(QPen(QColor(30, 138, 62), 3))
            painter.drawRect(self.current_rect)

    def clear_selection(self):
        """Clear current selection"""
        self.current_rect = QRect()
        self.start_point = None
        self.end_point = None
        self.selecting = False
        self.update()


class ImageViewer(QLabel):
    """Image viewer - displays image at 100% with scrolling"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.setScaledContents(False)
        self.original_pixmap = None
        # DO NOT set minimum size - it prevents proper scrolling

    def set_image(self, pixmap):
        """Set image at original size (no scaling)"""
        self.original_pixmap = pixmap
        # Display at original size - NO SCALING
        self.setPixmap(pixmap)
        # Force widget to be exactly the pixmap size
        self.setFixedSize(pixmap.size())
        self.updateGeometry()
        print(f"[IMAGE VIEWER] Image loaded: {pixmap.width()}x{pixmap.height()} pixels")
        print(f"[IMAGE VIEWER] Widget size set to: {self.width()}x{self.height()}")

    def sizeHint(self):
        """Return the size of the pixmap"""
        if self.original_pixmap:
            return self.original_pixmap.size()
        return QSize(800, 600)

    def minimumSizeHint(self):
        """Return minimum size hint"""
        if self.original_pixmap:
            return self.original_pixmap.size()
        return QSize(100, 100)


class RegionSelectorDialog(QDialog):
    """Visual region selector dialog"""

    def __init__(self, image_path=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Visual OMR Region Selector")
        self.setMinimumSize(1200, 800)

        self.image_path = image_path
        self.image_array = None  # For bubble detection
        self.scale_factor = 1.0  # Current display scale

        # Configuration storage
        self.regions = {
            RegionType.ROLL_GRID: None,
            RegionType.ROLL_OCR: None,
            RegionType.NAME_OCR: None,
            RegionType.ANSWERS: None,
        }

        # A4 dimensions
        self.A4_WIDTH_MM = 210.0
        self.A4_HEIGHT_MM = 297.0
        self.DPI = 150

        self.current_region_type = None

        self._setup_ui()
        if image_path:
            self._load_image(image_path)

    def _setup_ui(self):
        """Setup user interface"""
        layout = QVBoxLayout(self)

        # Top toolbar
        toolbar = QHBoxLayout()

        # Load image button
        load_btn = QPushButton("📂 Load OMR Image")
        load_btn.clicked.connect(self._browse_image)
        toolbar.addWidget(load_btn)

        toolbar.addStretch()

        layout.addLayout(toolbar)

        # Instructions
        instructions = QLabel(
            "<b>HOW TO USE:</b><br>"
            "1. Use <b>Mouse Wheel</b> or <b>Scroll Bars</b> to navigate the page<br>"
            "2. Click <b>\"Mark Roll Grid\"</b> button below<br>"
            "3. <b>Drag</b> to select the roll number bubble grid area (include ALL bubbles with margin)<br>"
            "4. Click <b>OK</b> to save coordinates"
        )
        instructions.setStyleSheet("background: #E7FFE7; padding: 10px; border-radius: 4px; font-size: 10pt;")
        layout.addWidget(instructions)

        # Main content area (image viewer + controls)
        content_layout = QHBoxLayout()

        # Left: Image viewer with overlay
        viewer_layout = QVBoxLayout()

        # Create scroll area for image
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(False)  # FALSE = allow scrolling for large images
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        print("[SCROLL AREA] Configured: WidgetResizable=False, ScrollBars=AlwaysOn")

        # Image viewer
        self.image_viewer = ImageViewer()

        # Selection overlay
        self.overlay = SelectionOverlay(self.image_viewer)
        self.overlay.setGeometry(self.image_viewer.rect())
        self.overlay.selection_changed.connect(self._on_selection_changed)

        self.scroll_area.setWidget(self.image_viewer)
        viewer_layout.addWidget(self.scroll_area)

        content_layout.addLayout(viewer_layout, stretch=7)

        # Right: Control panel
        control_panel = QWidget()
        control_layout = QVBoxLayout(control_panel)

        # Region selection buttons
        control_layout.addWidget(QLabel("<b>Select Region Type:</b>"))

        self.roll_grid_btn = QPushButton("🔢 Mark Roll Number Grid")
        self.roll_grid_btn.setCheckable(True)
        self.roll_grid_btn.clicked.connect(lambda: self._set_region_type(RegionType.ROLL_GRID))
        control_layout.addWidget(self.roll_grid_btn)

        self.name_ocr_btn = QPushButton("📝 Mark Name Box")
        self.name_ocr_btn.setCheckable(True)
        self.name_ocr_btn.clicked.connect(lambda: self._set_region_type(RegionType.NAME_OCR))
        control_layout.addWidget(self.name_ocr_btn)

        self.roll_ocr_btn = QPushButton("🔖 Mark Roll OCR Box")
        self.roll_ocr_btn.setCheckable(True)
        self.roll_ocr_btn.clicked.connect(lambda: self._set_region_type(RegionType.ROLL_OCR))
        control_layout.addWidget(self.roll_ocr_btn)

        self.answers_btn = QPushButton("✅ Mark Answers Area")
        self.answers_btn.setCheckable(True)
        self.answers_btn.clicked.connect(lambda: self._set_region_type(RegionType.ANSWERS))
        control_layout.addWidget(self.answers_btn)

        control_layout.addSpacing(20)

        # Current selection info
        control_layout.addWidget(QLabel("<b>Current Selection:</b>"))

        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(300)
        control_layout.addWidget(self.info_text)

        control_layout.addStretch()

        # Action buttons
        clear_btn = QPushButton("🗑️ Clear Selection")
        clear_btn.clicked.connect(self._clear_current_selection)
        control_layout.addWidget(clear_btn)

        apply_btn = QPushButton("✅ Apply Configuration")
        apply_btn.clicked.connect(self.accept)
        control_layout.addWidget(apply_btn)

        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.clicked.connect(self.reject)
        control_layout.addWidget(cancel_btn)

        content_layout.addWidget(control_panel, stretch=3)

        layout.addLayout(content_layout)

    def _browse_image(self):
        """Browse for OMR image/PDF"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select OMR Sheet Image",
            "",
            "Images (*.png *.jpg *.jpeg *.pdf)"
        )

        if file_path:
            self._load_image(file_path)

    def _load_image(self, path):
        """Load image from file"""
        self.image_path = path
        path_obj = Path(path)

        try:
            if path_obj.suffix.lower() == '.pdf':
                # Try to convert PDF to image
                try:
                    images = convert_from_path(path, dpi=self.DPI, first_page=1, last_page=1)
                    if images:
                        # Convert PIL image to QPixmap
                        img = images[0]
                        img_array = np.array(img)

                        # Store for bubble detection
                        self.image_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

                        # Convert to QPixmap
                        height, width, channel = img_array.shape
                        bytes_per_line = 3 * width
                        q_img = QImage(img_array.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
                        pixmap = QPixmap.fromImage(q_img)

                        self.image_viewer.set_image(pixmap)
                        # Resize overlay to match image size exactly
                        self.overlay.setGeometry(0, 0, pixmap.width(), pixmap.height())
                        self.overlay.raise_()  # Ensure overlay is on top
                        print(f"[OVERLAY] Resized to: {pixmap.width()}x{pixmap.height()}")
                except Exception as pdf_error:
                    # Poppler not installed
                    QMessageBox.critical(
                        self,
                        "Error",
                        f"Unable to load PDF file. Poppler is required for PDF support.\n\n"
                        f"Please do one of the following:\n\n"
                        f"1. Convert your PDF to an image (PNG/JPG) first, then load it\n"
                        f"2. Install poppler-utils:\n"
                        f"   - Windows: Download from https://github.com/oschwartz10612/poppler-windows/releases\n"
                        f"   - Extract and add to PATH\n\n"
                        f"Error: {pdf_error}"
                    )
                    return

            else:
                # Load image directly
                self.image_array = cv2.imread(path)
                if self.image_array is None:
                    raise Exception(f"Failed to read image file: {path}")

                pixmap = QPixmap(path)
                self.image_viewer.set_image(pixmap)
                # Resize overlay to match image size exactly
                self.overlay.setGeometry(0, 0, pixmap.width(), pixmap.height())
                self.overlay.raise_()  # Ensure overlay is on top
                print(f"[OVERLAY] Resized to: {pixmap.width()}x{pixmap.height()}")

            self._update_info()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load image:\n{e}")

    def _set_region_type(self, region_type):
        """Set current region selection type"""
        self.current_region_type = region_type

        # Update button states
        self.roll_grid_btn.setChecked(region_type == RegionType.ROLL_GRID)
        self.name_ocr_btn.setChecked(region_type == RegionType.NAME_OCR)
        self.roll_ocr_btn.setChecked(region_type == RegionType.ROLL_OCR)
        self.answers_btn.setChecked(region_type == RegionType.ANSWERS)

        self.overlay.clear_selection()
        self._update_info()

    def _on_selection_changed(self, rect):
        """Handle selection change"""
        if not self.current_region_type or rect.isNull():
            return

        # No scaling - coordinates are direct (always 100%)
        img_rect = rect

        # Convert to mm
        x_mm, y_mm, w_mm, h_mm = self._pixels_to_mm(
            img_rect.x(), img_rect.y(), img_rect.width(), img_rect.height()
        )

        # Create region config
        region_config = {
            'x': x_mm,
            'y': y_mm,
            'width': w_mm,
            'height': h_mm,
            'pixel_x': img_rect.x(),
            'pixel_y': img_rect.y(),
            'pixel_width': img_rect.width(),
            'pixel_height': img_rect.height(),
        }

        # Auto-detect grid parameters for roll number grid
        if self.current_region_type == RegionType.ROLL_GRID:
            grid_params = self._detect_grid_parameters(img_rect)
            if grid_params:
                region_config.update(grid_params)

        self.regions[self.current_region_type] = region_config
        self._update_info()

    def _pixels_to_mm(self, x, y, width, height):
        """Convert pixel coordinates to millimeters"""
        if self.image_array is None:
            return 0, 0, 0, 0

        img_height, img_width = self.image_array.shape[:2]

        # Scale factors
        scale_x = self.A4_WIDTH_MM / img_width
        scale_y = self.A4_HEIGHT_MM / img_height

        x_mm = x * scale_x
        y_mm = y * scale_y
        w_mm = width * scale_x
        h_mm = height * scale_y

        return x_mm, y_mm, w_mm, h_mm

    def _detect_grid_parameters(self, rect):
        """Auto-detect grid rows, columns, bubble size from selected region"""
        if self.image_array is None:
            return None

        try:
            # Extract ROI
            x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
            roi = self.image_array[y:y+h, x:x+w]

            # Convert to grayscale
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (5, 5), 0)

            # Detect circles (bubbles)
            circles = cv2.HoughCircles(
                blur,
                cv2.HOUGH_GRADIENT,
                dp=1,
                minDist=20,
                param1=50,
                param2=30,
                minRadius=5,
                maxRadius=30
            )

            if circles is None or len(circles[0]) < 10:
                # Fallback: default values
                return {
                    'rows': 4,
                    'cols': 10,
                    'bubble_size_mm': 2.5,
                    'spacing_h_mm': 4.0,
                    'spacing_v_mm': 5.0,
                }

            circles = np.round(circles[0, :]).astype("int")

            # Cluster by Y (rows)
            y_positions = circles[:, 1]
            y_sorted = np.sort(np.unique(y_positions))
            rows = 1
            for i in range(1, len(y_sorted)):
                if y_sorted[i] - y_sorted[i-1] > 20:  # New row
                    rows += 1

            # Cluster by X (columns)
            x_positions = circles[:, 0]
            x_sorted = np.sort(np.unique(x_positions))
            cols = 1
            for i in range(1, len(x_sorted)):
                if x_sorted[i] - x_sorted[i-1] > 20:  # New column
                    cols += 1

            # Average bubble size
            radii = circles[:, 2]
            avg_bubble_diameter_px = np.mean(radii) * 2

            # Convert to mm
            scale_x = self.A4_WIDTH_MM / self.image_array.shape[1]
            scale_y = self.A4_HEIGHT_MM / self.image_array.shape[0]
            bubble_size_mm = avg_bubble_diameter_px * scale_x

            # Calculate spacing
            if len(x_sorted) > 1:
                h_spacing_px = np.mean(np.diff(x_sorted))
                h_spacing_mm = h_spacing_px * scale_x
            else:
                h_spacing_mm = 4.0

            if len(y_sorted) > 1:
                v_spacing_px = np.mean(np.diff(y_sorted))
                v_spacing_mm = v_spacing_px * scale_y
            else:
                v_spacing_mm = 5.0

            return {
                'rows': rows,
                'cols': cols,
                'bubble_size_mm': round(bubble_size_mm, 2),
                'spacing_h_mm': round(h_spacing_mm, 2),
                'spacing_v_mm': round(v_spacing_mm, 2),
            }

        except Exception as e:
            print(f"Grid detection error: {e}")
            return {
                'rows': 4,
                'cols': 10,
                'bubble_size_mm': 2.5,
                'spacing_h_mm': 4.0,
                'spacing_v_mm': 5.0,
            }

    def _update_info(self):
        """Update info display"""
        info_lines = []

        if self.current_region_type:
            info_lines.append(f"<b>Selecting: {self.current_region_type.replace('_', ' ').title()}</b>")
            info_lines.append("")

        for region_type, config in self.regions.items():
            if config:
                region_name = region_type.replace('_', ' ').title()
                info_lines.append(f"<b>{region_name}:</b>")
                info_lines.append(f"  Position: ({config['x']:.1f}, {config['y']:.1f}) mm")
                info_lines.append(f"  Size: {config['width']:.1f} × {config['height']:.1f} mm")

                if region_type == RegionType.ROLL_GRID:
                    info_lines.append(f"  Grid: {config.get('rows', '?')} rows × {config.get('cols', '?')} cols")
                    info_lines.append(f"  Bubble size: {config.get('bubble_size_mm', '?')} mm")
                    info_lines.append(f"  Spacing H: {config.get('spacing_h_mm', '?')} mm")
                    info_lines.append(f"  Spacing V: {config.get('spacing_v_mm', '?')} mm")

                info_lines.append("")

        self.info_text.setHtml("<br>".join(info_lines))

    def _clear_current_selection(self):
        """Clear current selection"""
        if self.current_region_type:
            self.regions[self.current_region_type] = None
            self.overlay.clear_selection()
            self._update_info()

    def get_configuration(self):
        """Get final configuration"""
        return self.regions


def test_region_selector():
    """Test the region selector"""
    app = QApplication(sys.argv)
    dialog = RegionSelectorDialog()
    result = dialog.exec()

    if result == QDialog.DialogCode.Accepted:
        config = dialog.get_configuration()
        print("Configuration:")
        print(json.dumps(config, indent=2))

    sys.exit()


if __name__ == "__main__":
    test_region_selector()
