import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QPushButton, QProgressBar)
from PySide6.QtGui import QPixmap, QFont
# Included QSize in our QtCore imports
from PySide6.QtCore import Qt, QThread, Signal, QSize 

# Import our decoupled components
from api_client import ApiNinjasClient
from image_processor import ImageColorAnalyzer

API_KEY = "oKOuHBCZScSJY3rrxQf1eDfOdOTnR5haGarEPqaU"

# Modern Dark Theme Stylesheet
MODERN_STYLE = """
QMainWindow {
    background-color: #121212;
}

QWidget {
    color: #E0E0E0;
    font-family: 'Segoe UI', Helvetica, Arial, sans-serif;
}

/* Image Container Frame */
QLabel#imageFrame {
    border: 2px dashed #333333;
    border-radius: 12px;
    background-color: #1E1E1E;
    color: #888888;
    font-size: 14px;
    padding: 10px;
}

/* Metadata Text */
QLabel#titleLabel {
    font-size: 15px;
    font-weight: 600;
    color: #FFFFFF;
}

QLabel#colorValueLabel {
    font-size: 16px;
    font-weight: bold;
    color: #BB86FC; /* Accent Material Purple */
}

/* Progress Bar */
QProgressBar {
    border: none;
    border-radius: 4px;
    background-color: #2C2C2C;
    height: 6px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #03DAC6; /* Cyan accent */
    border-radius: 4px;
}

/* Elegant Action Button */
QPushButton#fetchButton {
    background-color: #BB86FC;
    color: #000000;
    font-size: 14px;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    min-height: 20px;
}
QPushButton#fetchButton:hover {
    background-color: #D7AEFF;
}
QPushButton#fetchButton:pressed {
    background-color: #9A67EA;
}
QPushButton#fetchButton:disabled {
    background-color: #333333;
    color: #777777;
}
"""

class ImageFetchWorker(QThread):
    """Asynchronous orchestrator for backend tasks."""
    finished = Signal(bytes, str, str) # image_bytes, hex_color, error_message

    def __init__(self, client: ApiNinjasClient):
        super().__init__()
        self.client = client

    def run(self):
        try:
            img_bytes = self.client.fetch_random_image()
            hex_color = ImageColorAnalyzer.find_dominant_hex(img_bytes)
            self.finished.emit(img_bytes, hex_color, "")
        except Exception as e:
            self.finished.emit(b"", "", str(e))


class MainWindow(QMainWindow):
    """The Presentation layer. Configured with modern styling parameters."""
    def __init__(self, client: ApiNinjasClient):
        super().__init__()
        self.client = client
        self.setWindowTitle("Simple Pyside6 Color Identifier ")
        self.setMinimumSize(480, 640)
        
        # Apply style sheets globally across this window
        self.setStyleSheet(MODERN_STYLE)
        self._init_ui()

    def _init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # Outer Layout with comfortable margins
        layout = QVBoxLayout(main_widget)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # 1. Image viewport Frame
        self.image_label = QLabel("Click the button below to discover art")
        self.image_label.setObjectName("imageFrame")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.image_label, stretch=1)

        # 2. Analytics Panel Card
        panel_widget = QWidget()
        panel_widget.setStyleSheet("background-color: #1E1E1E; border-radius: 10px;")
        panel_layout = QHBoxLayout(panel_widget)
        panel_layout.setContentsMargins(16, 12, 16, 12)
        
        # Color Preview Pill
        self.color_preview = QWidget()
        self.color_preview.setFixedSize(36, 36)
        self.color_preview.setStyleSheet("background-color: #2C2C2C; border-radius: 18px;")
        
        # Labels
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        title_label = QLabel("DOMINANT COLOR")
        title_label.setObjectName("titleLabel")
        self.color_text_label = QLabel("None")
        self.color_text_label.setObjectName("colorValueLabel")
        text_layout.addWidget(title_label)
        text_layout.addWidget(self.color_text_label)

        panel_layout.addWidget(self.color_preview)
        panel_layout.addSpacing(12)
        panel_layout.addLayout(text_layout)
        panel_layout.addStretch()
        layout.addWidget(panel_widget)

        # 3. Micro Progress Bar Loader
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # 4. Interactive Call-To-Action Button
        self.fetch_button = QPushButton("Fetch Random Image")
        self.fetch_button.setObjectName("fetchButton")
        self.fetch_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.fetch_button.clicked.connect(self.trigger_image_pipeline)
        layout.addWidget(self.fetch_button)

    def trigger_image_pipeline(self):
        self.fetch_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.image_label.setText("Analyzing visual structures...")

        self.worker = ImageFetchWorker(self.client)
        self.worker.finished.connect(self.handle_pipeline_result)
        self.worker.start()

    def handle_pipeline_result(self, image_bytes, hex_color, error_msg):
        self.fetch_button.setEnabled(True)
        self.progress_bar.setVisible(False)

        if error_msg:
            self.image_label.setText(f"An Error Occurred:\n{error_msg}")
            self.color_text_label.setText("N/A")
            self.color_preview.setStyleSheet("background-color: #2C2C2C; border-radius: 18px;")
            return

        # Render image dynamically scaling inside our rounded frame
        pixmap = QPixmap()
        pixmap.loadFromData(image_bytes)
        
        # --- FIXED LINE AREA START ---
        # Safeguarded geometry extraction using manual side math
        label_size = self.image_label.size()
        margins = self.image_label.contentsMargins()
        
        target_width = label_size.width() - (margins.left() + margins.right())
        target_height = label_size.height() - (margins.top() + margins.bottom())
        target_size = QSize(target_width, target_height)
        # --- FIXED LINE AREA END ---
        
        scaled_pixmap = pixmap.scaled(target_size, 
                                      Qt.AspectRatioMode.KeepAspectRatio, 
                                      Qt.TransformationMode.SmoothTransformation)
        self.image_label.setPixmap(scaled_pixmap)

        # Update Color Analytics View
        self.color_text_label.setText(hex_color.upper())
        self.color_preview.setStyleSheet(f"background-color: {hex_color}; border-radius: 18px; border: 2px solid #FFFFFF;")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Modern systems typography standard setup
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    api_client = ApiNinjasClient(api_key=API_KEY)
    window = MainWindow(client=api_client)
    window.show()
    sys.exit(app.exec())