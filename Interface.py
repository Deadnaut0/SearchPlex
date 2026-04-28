import sys
import os
import cv2
import numpy as np
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLineEdit, QLabel, QComboBox,
                             QListWidget, QListWidgetItem, QFileDialog, QTabWidget,
                             QTextEdit, QScrollArea, QFrame, QSplitter, QAbstractItemView)
from PyQt5.QtGui import QFont, QColor, QPixmap, QIcon
from PyQt5.QtCore import Qt, QSize, QTimer, QUrl, QByteArray
from PyQt5.QtMultimedia import QMediaPlayer, QAudioOutput, QMediaContent
from ClassicSearch import ClassicSearch
from WhooshSearch import WhooshSearch
from ImageSearch import ImageSearch
from AudioSearch import AudioSearch


class SearchIndexationInterface(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔍 SearchPlex - Multi-Modal Search Engine")
        self.setGeometry(100, 100, 1600, 900)
        
        # Initialize search engines
        self.classic_search = ClassicSearch()
        self.whoosh_search = WhooshSearch()
        self.image_search = ImageSearch()
        self.audio_search = AudioSearch()
        
        # Initialize audio player
        self.media_player = QMediaPlayer()
        try:
            # Try to set audio output for newer PyQt5 versions
            self.audio_output = QAudioOutput()
            self.media_player.setAudioOutput(self.audio_output)
        except (AttributeError, NameError):
            # Fallback for older PyQt5 versions
            pass
        
        # Initialize UI
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """Initialize the user interface"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()
        
        # Title
        title = QLabel("🔍 SearchPlex - Multi-Modal Search Engine")
        title_font = QFont("Arial", 24, QFont.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # Mode selection
        mode_layout = QHBoxLayout()
        mode_label = QLabel("Select Search Mode:")
        mode_font = QFont("Arial", 12, QFont.Bold)
        mode_label.setFont(mode_font)
        
        self.mode_buttons = {
            'text': QPushButton("📄 Text Search"),
            'image': QPushButton("🖼️ Image Search"),
            'audio': QPushButton("🎵 Audio Search")
        }
        
        for mode, btn in self.mode_buttons.items():
            btn.setFixedHeight(40)
            btn.setFont(QFont("Arial", 11))
            btn.clicked.connect(lambda checked, m=mode: self.switch_mode(m))
            mode_layout.addWidget(btn)
        
        mode_layout.insertWidget(0, mode_label)
        main_layout.addLayout(mode_layout)
        
        # Tab widget for different search modes
        self.tabs = QTabWidget()
        self.tabs.setFont(QFont("Arial", 11))
        
        # Text Search Tab
        self.text_tab = self.create_text_search_tab()
        self.tabs.addTab(self.text_tab, "📄 Text Search")
        
        # Image Search Tab
        self.image_tab = self.create_image_search_tab()
        self.tabs.addTab(self.image_tab, "🖼️ Image Search")
        
        # Audio Search Tab
        self.audio_tab = self.create_audio_search_tab()
        self.tabs.addTab(self.audio_tab, "🎵 Audio Search")
        
        main_layout.addWidget(self.tabs)
        main_widget.setLayout(main_layout)
    
    def create_text_search_tab(self):
        """Create the text search tab with split view for results"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Search type selection
        search_type_layout = QHBoxLayout()
        search_type_label = QLabel("Search Method:")
        search_type_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.text_search_type = QComboBox()
        self.text_search_type.addItems(["Classic Search (TF-IDF)", "Whoosh Search"])
        self.text_search_type.setFont(QFont("Arial", 10))
        
        search_type_layout.addWidget(search_type_label)
        search_type_layout.addWidget(self.text_search_type)
        search_type_layout.addStretch()
        layout.addLayout(search_type_layout)
        
        # Search input
        input_label = QLabel("Enter your search query:")
        input_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(input_label)
        
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type keywords to search in documents...")
        self.text_input.setFont(QFont("Arial", 11))
        self.text_input.setFixedHeight(35)
        self.text_input.returnPressed.connect(self.perform_text_search)
        layout.addWidget(self.text_input)
        
        # Search button
        search_btn = QPushButton("🔍 Search")
        search_btn.setFixedHeight(40)
        search_btn.setFont(QFont("Arial", 11, QFont.Bold))
        search_btn.clicked.connect(self.perform_text_search)
        layout.addWidget(search_btn)
        
        # Split view for results
        splitter = QSplitter(Qt.Horizontal)
        
        # Left side: Results list
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        results_label = QLabel("Search Results:")
        results_label.setFont(QFont("Arial", 11, QFont.Bold))
        left_layout.addWidget(results_label)
        
        self.text_results = QListWidget()
        self.text_results.setFont(QFont("Arial", 10))
        self.text_results.setMaximumWidth(400)
        self.text_results.itemSelectionChanged.connect(self.on_text_result_selected)
        left_layout.addWidget(self.text_results)
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # Right side: Document content preview
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        preview_label = QLabel("Document Preview:")
        preview_label.setFont(QFont("Arial", 11, QFont.Bold))
        right_layout.addWidget(preview_label)
        
        self.text_preview = QTextEdit()
        self.text_preview.setFont(QFont("Arial", 10))
        self.text_preview.setReadOnly(True)
        right_layout.addWidget(self.text_preview)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        layout.addWidget(splitter)
        widget.setLayout(layout)
        return widget
    
    def create_image_search_tab(self):
        """Create the image search tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Search type selection
        search_type_layout = QHBoxLayout()
        search_type_label = QLabel("Search Method:")
        search_type_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.image_search_type = QComboBox()
        self.image_search_type.addItems(["Classic Search", "Semantic Search (AI)"])
        self.image_search_type.setFont(QFont("Arial", 10))
        
        search_type_layout.addWidget(search_type_label)
        search_type_layout.addWidget(self.image_search_type)
        search_type_layout.addStretch()
        layout.addLayout(search_type_layout)
        
        # Upload button
        upload_btn = QPushButton("📤 Upload Image")
        upload_btn.setFixedHeight(40)
        upload_btn.setFont(QFont("Arial", 11, QFont.Bold))
        upload_btn.clicked.connect(self.upload_image)
        layout.addWidget(upload_btn)
        
        # Split view: Upload on left, results on right
        splitter = QSplitter(Qt.Horizontal)
        
        # Left: Image preview
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        left_layout.addWidget(QLabel("Uploaded Image:"))
        self.image_preview = QLabel()
        self.image_preview.setAlignment(Qt.AlignCenter)
        self.image_preview.setFont(QFont("Arial", 10))
        self.image_preview.setText("No image selected")
        self.image_preview.setMinimumHeight(250)
        self.image_preview.setMinimumWidth(300)
        self.image_preview.setStyleSheet("border: 2px dashed #3498db; border-radius: 5px;")
        left_layout.addWidget(self.image_preview)
        
        search_btn = QPushButton("🔍 Find Similar Images")
        search_btn.setFixedHeight(40)
        search_btn.setFont(QFont("Arial", 11, QFont.Bold))
        search_btn.clicked.connect(self.perform_image_search)
        left_layout.addWidget(search_btn)
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # Right: Results
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        results_label = QLabel("Similar Images Found:")
        results_label.setFont(QFont("Arial", 11, QFont.Bold))
        right_layout.addWidget(results_label)
        
        self.image_results = QListWidget()
        self.image_results.setFont(QFont("Arial", 10))
        self.image_results.itemSelectionChanged.connect(self.on_image_result_selected)
        right_layout.addWidget(self.image_results)
        
        # Result image preview
        result_label = QLabel("Result Image Preview:")
        result_label.setFont(QFont("Arial", 11, QFont.Bold))
        right_layout.addWidget(result_label)
        
        self.image_result_preview = QLabel()
        self.image_result_preview.setAlignment(Qt.AlignCenter)
        self.image_result_preview.setText("Select result to preview")
        self.image_result_preview.setMinimumHeight(200)
        self.image_result_preview.setStyleSheet("border: 1px solid #bdc3c7; border-radius: 5px;")
        right_layout.addWidget(self.image_result_preview)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
        widget.setLayout(layout)
        return widget
    
    def create_audio_search_tab(self):
        """Create the audio search tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Search type selection
        search_type_layout = QHBoxLayout()
        search_type_label = QLabel("Search Method:")
        search_type_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.audio_search_type = QComboBox()
        self.audio_search_type.addItems(["Classic Search", "Semantic Search (AI)"])
        self.audio_search_type.setFont(QFont("Arial", 10))
        
        search_type_layout.addWidget(search_type_label)
        search_type_layout.addWidget(self.audio_search_type)
        search_type_layout.addStretch()
        layout.addLayout(search_type_layout)
        
        # Upload button
        upload_btn = QPushButton("📤 Upload Audio File")
        upload_btn.setFixedHeight(40)
        upload_btn.setFont(QFont("Arial", 11, QFont.Bold))
        upload_btn.clicked.connect(self.upload_audio)
        layout.addWidget(upload_btn)
        
        # Split view: Upload on left, results on right
        splitter = QSplitter(Qt.Horizontal)
        
        # Left: Audio file display
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        left_layout.addWidget(QLabel("Uploaded Audio File:"))
        self.audio_file_label = QLabel()
        self.audio_file_label.setAlignment(Qt.AlignCenter)
        self.audio_file_label.setFont(QFont("Arial", 10))
        self.audio_file_label.setText("No audio file selected")
        self.audio_file_label.setMinimumHeight(100)
        self.audio_file_label.setStyleSheet("border: 2px dashed #3498db; border-radius: 5px;")
        left_layout.addWidget(self.audio_file_label)
        
        search_btn = QPushButton("🔍 Find Similar Audio")
        search_btn.setFixedHeight(40)
        search_btn.setFont(QFont("Arial", 11, QFont.Bold))
        search_btn.clicked.connect(self.perform_audio_search)
        left_layout.addWidget(search_btn)
        
        left_layout.addStretch()
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # Right: Results
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        results_label = QLabel("Similar Audio Files Found:")
        results_label.setFont(QFont("Arial", 11, QFont.Bold))
        right_layout.addWidget(results_label)
        
        self.audio_results = QListWidget()
        self.audio_results.setFont(QFont("Arial", 10))
        self.audio_results.itemSelectionChanged.connect(self.on_audio_result_selected)
        right_layout.addWidget(self.audio_results)
        
        # Audio player controls
        player_label = QLabel("Audio Player:")
        player_label.setFont(QFont("Arial", 11, QFont.Bold))
        right_layout.addWidget(player_label)
        
        player_layout = QHBoxLayout()
        
        self.audio_play_btn = QPushButton("▶️ Play")
        self.audio_play_btn.setFont(QFont("Arial", 10, QFont.Bold))
        self.audio_play_btn.clicked.connect(self.play_audio)
        player_layout.addWidget(self.audio_play_btn)
        
        self.audio_pause_btn = QPushButton("⏸️ Pause")
        self.audio_pause_btn.setFont(QFont("Arial", 10, QFont.Bold))
        self.audio_pause_btn.clicked.connect(self.pause_audio)
        player_layout.addWidget(self.audio_pause_btn)
        
        self.audio_stop_btn = QPushButton("⏹️ Stop")
        self.audio_stop_btn.setFont(QFont("Arial", 10, QFont.Bold))
        self.audio_stop_btn.clicked.connect(self.stop_audio)
        player_layout.addWidget(self.audio_stop_btn)
        
        right_layout.addLayout(player_layout)
        
        self.audio_status_label = QLabel("No audio loaded")
        status_font = QFont("Arial", 9)
        status_font.setItalic(True)
        self.audio_status_label.setFont(status_font)
        right_layout.addWidget(self.audio_status_label)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
        widget.setLayout(layout)
        return widget
    
    def switch_mode(self, mode):
        """Switch between search modes"""
        mode_index = {'text': 0, 'image': 1, 'audio': 2}
        self.tabs.setCurrentIndex(mode_index[mode])
    
    def perform_text_search(self):
        """Perform text search"""
        query = self.text_input.text().strip()
        
        if not query:
            self.show_message("Please enter a search query")
            return
        
        search_type = self.text_search_type.currentText()
        self.text_results.clear()
        self.text_preview.clear()
        
        if "Classic" in search_type:
            results = self.classic_search.search(query)
        else:
            # Index documents first if needed
            self.whoosh_search.index_documents()
            results = self.whoosh_search.search(query)
        
        if not results:
            item = QListWidgetItem("No results found")
            item_font = QFont("Arial", 10)
            item_font.setItalic(True)
            item.setFont(item_font)
            self.text_results.addItem(item)
        else:
            for i, result in enumerate(results[:10], 1):
                doc_text = result['document']
                if len(doc_text) > 80:
                    doc_text = doc_text[:80] + "..."
                
                score = result.get('similarity', result.get('score', 0))
                item_text = f"{i}. [{score:.3f}] {doc_text}"
                item = QListWidgetItem(item_text)
                item.setFont(QFont("Arial", 10))
                item.setData(Qt.UserRole, result)  # Store full result
                self.text_results.addItem(item)
    
    def on_text_result_selected(self):
        """Handle text result selection"""
        current_item = self.text_results.currentItem()
        if current_item:
            result = current_item.data(Qt.UserRole)
            if result:
                # Display full document in preview
                preview_text = f"Document Content:\n\n{result['document']}\n\n"
                preview_text += f"---\nSimilarity Score: {result.get('similarity', result.get('score', 0)):.4f}\n"
                preview_text += f"Source: {result.get('filepath', 'Unknown')}"
                self.text_preview.setText(preview_text)
    
    def upload_image(self):
        """Upload an image file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "",
            "Image Files (*.png *.jpg *.jpeg *.bmp *.gif);;All Files (*)"
        )
        
        if file_path:
            self.current_image_path = file_path
            pixmap = QPixmap(file_path)
            
            # Scale pixmap to fit preview
            scaled_pixmap = pixmap.scaledToWidth(300, Qt.SmoothTransformation)
            self.image_preview.setPixmap(scaled_pixmap)
    
    def perform_image_search(self):
        """Perform image search"""
        if not hasattr(self, 'current_image_path'):
            self.show_message("Please upload an image first")
            return
        
        search_type = self.image_search_type.currentText()
        self.image_results.clear()
        self.image_result_preview.setText("Select result to preview")
        
        if "Classic" in search_type:
            results = self.image_search.classic_search(self.current_image_path)
        else:
            results = self.image_search.semantic_search(self.current_image_path)
        
        if not results:
            item = QListWidgetItem("No similar images found")
            item_font = QFont("Arial", 10)
            item_font.setItalic(True)
            item.setFont(item_font)
            self.image_results.addItem(item)
        else:
            for i, result in enumerate(results[:10], 1):
                item_text = f"{i}. [{result['similarity']:.3f}] {result['description']}"
                item = QListWidgetItem(item_text)
                item.setFont(QFont("Arial", 10))
                item.setData(Qt.UserRole, result)  # Store full result
                self.image_results.addItem(item)
    
    def on_image_result_selected(self):
        """Handle image result selection"""
        current_item = self.image_results.currentItem()
        if current_item:
            result = current_item.data(Qt.UserRole)
            if result and 'path' in result:
                pixmap = QPixmap(result['path'])
                scaled_pixmap = pixmap.scaledToWidth(250, Qt.SmoothTransformation)
                self.image_result_preview.setPixmap(scaled_pixmap)
    
    def upload_audio(self):
        """Upload an audio file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Audio File", "",
            "Audio Files (*.mp3 *.wav *.flac *.ogg);;All Files (*)"
        )
        
        if file_path:
            self.current_audio_path = file_path
            file_name = Path(file_path).name
            self.audio_file_label.setText(f"📁 {file_name}")
            self.audio_status_label.setText("Audio loaded: " + file_name)
    
    def perform_audio_search(self):
        """Perform audio search"""
        if not hasattr(self, 'current_audio_path'):
            self.show_message("Please upload an audio file first")
            return
        
        search_type = self.audio_search_type.currentText()
        self.audio_results.clear()
        self.audio_status_label.setText("Searching...")
        
        if "Classic" in search_type:
            results = self.audio_search.classic_search(self.current_audio_path)
        else:
            results = self.audio_search.semantic_search(self.current_audio_path)
        
        self.audio_status_label.setText("Search complete")
        
        if not results:
            item = QListWidgetItem("No similar audio files found")
            item_font = QFont("Arial", 10)
            item_font.setItalic(True)
            item.setFont(item_font)
            self.audio_results.addItem(item)
        else:
            for i, result in enumerate(results[:10], 1):
                item_text = f"{i}. [{result['similarity']:.3f}] {result['description']}"
                item = QListWidgetItem(item_text)
                item.setFont(QFont("Arial", 10))
                item.setData(Qt.UserRole, result)  # Store full result
                self.audio_results.addItem(item)
    
    def on_audio_result_selected(self):
        """Handle audio result selection"""
        current_item = self.audio_results.currentItem()
        if current_item:
            result = current_item.data(Qt.UserRole)
            if result:
                # Set the current audio path for playback
                if 'path' in result:
                    self.current_audio_path = result['path']
                self.audio_status_label.setText(f"Selected: {result.get('description', 'Unknown')}")
    
    def play_audio(self):
        """Play the selected audio file"""
        if hasattr(self, 'current_audio_path'):
            try:
                # Convert to absolute path for QMediaPlayer
                abs_path = os.path.abspath(self.current_audio_path)
                # Try newer PyQt5 API first
                self.media_player.setSource(QUrl.fromLocalFile(abs_path))
            except AttributeError:
                # Fallback for older PyQt5 versions
                abs_path = os.path.abspath(self.current_audio_path)
                self.media_player.setMedia(QMediaContent(QUrl.fromLocalFile(abs_path)))
            
            self.media_player.play()
            self.audio_status_label.setText(f"Playing: {Path(self.current_audio_path).name}")
    
    def pause_audio(self):
        """Pause audio playback"""
        self.media_player.pause()
        self.audio_status_label.setText("Paused")
    
    def stop_audio(self):
        """Stop audio playback"""
        self.media_player.stop()
        self.audio_status_label.setText("Stopped")
    
    def show_message(self, message):
        """Show a status message"""
        status_item = QListWidgetItem(message)
        msg_font = QFont("Arial", 10)
        msg_font.setItalic(True)
        status_item.setFont(msg_font)
    
    def apply_styles(self):
        """Apply light and clear styling"""
        style = """
        QMainWindow {
            background-color: #f5f5f5;
        }
        QWidget {
            background-color: #f5f5f5;
            color: #2c3e50;
        }
        QPushButton {
            background-color: #3498db;
            color: white;
            border: none;
            border-radius: 5px;
            font-weight: bold;
            padding: 8px;
        }
        QPushButton:hover {
            background-color: #2980b9;
        }
        QPushButton:pressed {
            background-color: #1f618d;
        }
        QLineEdit {
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            padding: 5px;
            background-color: white;
        }
        QLineEdit:focus {
            border: 2px solid #3498db;
        }
        QComboBox {
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            padding: 5px;
            background-color: white;
        }
        QComboBox:focus {
            border: 2px solid #3498db;
        }
        QListWidget {
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            background-color: white;
            gridline-color: #ecf0f1;
        }
        QListWidget::item:selected {
            background-color: #3498db;
            color: white;
        }
        QTextEdit {
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            background-color: white;
            padding: 5px;
        }
        QLabel {
            color: #2c3e50;
        }
        QTabWidget::pane {
            border: 2px solid #bdc3c7;
        }
        QTabBar::tab {
            background-color: #ecf0f1;
            color: #2c3e50;
            padding: 8px 20px;
            border: 1px solid #bdc3c7;
        }
        QTabBar::tab:selected {
            background-color: #3498db;
            color: white;
        }
        QSplitter::handle {
            background-color: #bdc3c7;
            width: 2px;
        }
        """
        self.setStyleSheet(style)


def main():
    app = QApplication(sys.argv)
    window = SearchIndexationInterface()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()



class SearchIndexationInterface(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔍 SearchPlex - Multi-Modal Search Engine")
        self.setGeometry(100, 100, 1200, 800)
        
        # Initialize search engines
        self.classic_search = ClassicSearch()
        self.whoosh_search = WhooshSearch()
        self.image_search = ImageSearch()
        self.audio_search = AudioSearch()
        
        # Initialize UI
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """Initialize the user interface"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()
        
        # Title
        title = QLabel("🔍 SearchPlex - Multi-Modal Search Engine")
        title_font = QFont("Arial", 24, QFont.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # Mode selection
        mode_layout = QHBoxLayout()
        mode_label = QLabel("Select Search Mode:")
        mode_font = QFont("Arial", 12, QFont.Bold)
        mode_label.setFont(mode_font)
        
        self.mode_buttons = {
            'text': QPushButton("📄 Text Search"),
            'image': QPushButton("🖼️ Image Search"),
            'audio': QPushButton("🎵 Audio Search")
        }
        
        for mode, btn in self.mode_buttons.items():
            btn.setFixedHeight(40)
            btn.setFont(QFont("Arial", 11))
            btn.clicked.connect(lambda checked, m=mode: self.switch_mode(m))
            mode_layout.addWidget(btn)
        
        mode_layout.insertWidget(0, mode_label)
        main_layout.addLayout(mode_layout)
        
        # Tab widget for different search modes
        self.tabs = QTabWidget()
        self.tabs.setFont(QFont("Arial", 11))
        
        # Text Search Tab
        self.text_tab = self.create_text_search_tab()
        self.tabs.addTab(self.text_tab, "📄 Text Search")
        
        # Image Search Tab
        self.image_tab = self.create_image_search_tab()
        self.tabs.addTab(self.image_tab, "🖼️ Image Search")
        
        # Audio Search Tab
        self.audio_tab = self.create_audio_search_tab()
        self.tabs.addTab(self.audio_tab, "🎵 Audio Search")
        
        main_layout.addWidget(self.tabs)
        main_widget.setLayout(main_layout)
    
    def create_text_search_tab(self):
        """Create the text search tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Search type selection
        search_type_layout = QHBoxLayout()
        search_type_label = QLabel("Search Method:")
        search_type_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.text_search_type = QComboBox()
        self.text_search_type.addItems(["Classic Search (TF-IDF)", "Whoosh Search"])
        self.text_search_type.setFont(QFont("Arial", 10))
        
        search_type_layout.addWidget(search_type_label)
        search_type_layout.addWidget(self.text_search_type)
        search_type_layout.addStretch()
        layout.addLayout(search_type_layout)
        
        # Search input
        input_label = QLabel("Enter your search query:")
        input_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(input_label)
        
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type keywords to search in documents...")
        self.text_input.setFont(QFont("Arial", 11))
        self.text_input.setFixedHeight(35)
        self.text_input.returnPressed.connect(self.perform_text_search)
        layout.addWidget(self.text_input)
        
        # Search button
        search_btn = QPushButton("🔍 Search")
        search_btn.setFixedHeight(40)
        search_btn.setFont(QFont("Arial", 11, QFont.Bold))
        search_btn.clicked.connect(self.perform_text_search)
        layout.addWidget(search_btn)
        
        # Results display
        results_label = QLabel("Search Results:")
        results_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(results_label)
        
        self.text_results = QListWidget()
        self.text_results.setFont(QFont("Arial", 10))
        layout.addWidget(self.text_results)
        
        widget.setLayout(layout)
        return widget
    
    def create_image_search_tab(self):
        """Create the image search tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Search type selection
        search_type_layout = QHBoxLayout()
        search_type_label = QLabel("Search Method:")
        search_type_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.image_search_type = QComboBox()
        self.image_search_type.addItems(["Classic Search", "Semantic Search (AI)"])
        self.image_search_type.setFont(QFont("Arial", 10))
        
        search_type_layout.addWidget(search_type_label)
        search_type_layout.addWidget(self.image_search_type)
        search_type_layout.addStretch()
        layout.addLayout(search_type_layout)
        
        # Upload button
        upload_btn = QPushButton("📤 Upload Image")
        upload_btn.setFixedHeight(40)
        upload_btn.setFont(QFont("Arial", 11, QFont.Bold))
        upload_btn.clicked.connect(self.upload_image)
        layout.addWidget(upload_btn)
        
        # Image display
        self.image_preview = QLabel()
        self.image_preview.setAlignment(Qt.AlignCenter)
        self.image_preview.setFont(QFont("Arial", 10))
        self.image_preview.setText("No image selected")
        self.image_preview.setMinimumHeight(200)
        self.image_preview.setStyleSheet("border: 2px dashed #3498db; border-radius: 5px;")
        layout.addWidget(self.image_preview)
        
        # Search button
        search_btn = QPushButton("🔍 Find Similar Images")
        search_btn.setFixedHeight(40)
        search_btn.setFont(QFont("Arial", 11, QFont.Bold))
        search_btn.clicked.connect(self.perform_image_search)
        layout.addWidget(search_btn)
        
        # Results display
        results_label = QLabel("Similar Images Found:")
        results_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(results_label)
        
        self.image_results = QListWidget()
        self.image_results.setFont(QFont("Arial", 10))
        layout.addWidget(self.image_results)
        
        widget.setLayout(layout)
        return widget
    
    def create_audio_search_tab(self):
        """Create the audio search tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Search type selection
        search_type_layout = QHBoxLayout()
        search_type_label = QLabel("Search Method:")
        search_type_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.audio_search_type = QComboBox()
        self.audio_search_type.addItems(["Classic Search", "Semantic Search (AI)"])
        self.audio_search_type.setFont(QFont("Arial", 10))
        
        search_type_layout.addWidget(search_type_label)
        search_type_layout.addWidget(self.audio_search_type)
        search_type_layout.addStretch()
        layout.addLayout(search_type_layout)
        
        # Upload button
        upload_btn = QPushButton("📤 Upload Audio File")
        upload_btn.setFixedHeight(40)
        upload_btn.setFont(QFont("Arial", 11, QFont.Bold))
        upload_btn.clicked.connect(self.upload_audio)
        layout.addWidget(upload_btn)
        
        # File display
        self.audio_file_label = QLabel()
        self.audio_file_label.setAlignment(Qt.AlignCenter)
        self.audio_file_label.setFont(QFont("Arial", 10))
        self.audio_file_label.setText("No audio file selected")
        self.audio_file_label.setMinimumHeight(60)
        self.audio_file_label.setStyleSheet("border: 2px dashed #3498db; border-radius: 5px;")
        layout.addWidget(self.audio_file_label)
        
        # Search button
        search_btn = QPushButton("🔍 Find Similar Audio")
        search_btn.setFixedHeight(40)
        search_btn.setFont(QFont("Arial", 11, QFont.Bold))
        search_btn.clicked.connect(self.perform_audio_search)
        layout.addWidget(search_btn)
        
        # Results display
        results_label = QLabel("Similar Audio Files Found:")
        results_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(results_label)
        
        self.audio_results = QListWidget()
        self.audio_results.setFont(QFont("Arial", 10))
        layout.addWidget(self.audio_results)
        
        widget.setLayout(layout)
        return widget
    
    def switch_mode(self, mode):
        """Switch between search modes"""
        mode_index = {'text': 0, 'image': 1, 'audio': 2}
        self.tabs.setCurrentIndex(mode_index[mode])
    
    def perform_text_search(self):
        """Perform text search"""
        query = self.text_input.text().strip()
        
        if not query:
            self.show_message("Please enter a search query")
            return
        
        search_type = self.text_search_type.currentText()
        self.text_results.clear()
        self.text_preview.clear()
        
        if "Classic" in search_type:
            results = self.classic_search.search(query)
        else:
            # Index documents first if needed
            self.whoosh_search.index_documents()
            results = self.whoosh_search.search(query)
        
        if not results:
            item = QListWidgetItem("No results found")
            item_font = QFont("Arial", 10)
            item_font.setItalic(True)
            item.setFont(item_font)
            self.text_results.addItem(item)
        else:
            for i, result in enumerate(results[:10], 1):
                doc_text = result['document']
                if len(doc_text) > 80:
                    doc_text = doc_text[:80] + "..."
                
                score = result.get('similarity', result.get('score', 0))
                item_text = f"{i}. [{score:.3f}] {doc_text}"
                item = QListWidgetItem(item_text)
                item.setFont(QFont("Arial", 10))
                self.text_results.addItem(item)
    
    def upload_image(self):
        """Upload an image file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "",
            "Image Files (*.png *.jpg *.jpeg *.bmp *.gif);;All Files (*)"
        )
        
        if file_path:
            self.current_image_path = file_path
            pixmap = QPixmap(file_path)
            
            # Scale pixmap to fit preview
            scaled_pixmap = pixmap.scaledToWidth(400, Qt.SmoothTransformation)
            self.image_preview.setPixmap(scaled_pixmap)
    
    def perform_image_search(self):
        """Perform image search"""
        if not hasattr(self, 'current_image_path'):
            self.show_message("Please upload an image first")
            return
        
        search_type = self.image_search_type.currentText()
        self.image_results.clear()
        self.image_result_preview.setText("Select result to preview")
        
        if "Classic" in search_type:
            results = self.image_search.classic_search(self.current_image_path)
        else:
            results = self.image_search.semantic_search(self.current_image_path)
        
        if not results:
            item = QListWidgetItem("No similar images found")
            item_font = QFont("Arial", 10)
            item_font.setItalic(True)
            item.setFont(item_font)
            self.image_results.addItem(item)
        else:
            for i, result in enumerate(results[:10], 1):
                item_text = f"{i}. [{result['similarity']:.3f}] {result['description']}"
                item = QListWidgetItem(item_text)
                item.setFont(QFont("Arial", 10))
                self.image_results.addItem(item)
    
    def upload_audio(self):
        """Upload an audio file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Audio File", "",
            "Audio Files (*.mp3 *.wav *.flac *.ogg);;All Files (*)"
        )
        
        if file_path:
            self.current_audio_path = file_path
            file_name = Path(file_path).name
            self.audio_file_label.setText(f"📁 {file_name}")
    
    def perform_audio_search(self):
        """Perform audio search"""
        if not hasattr(self, 'current_audio_path'):
            self.show_message("Please upload an audio file first")
            return
        
        search_type = self.audio_search_type.currentText()
        self.audio_results.clear()
        self.audio_status_label.setText("Searching...")
        
        if "Classic" in search_type:
            results = self.audio_search.classic_search(self.current_audio_path)
        else:
            results = self.audio_search.semantic_search(self.current_audio_path)
        
        self.audio_status_label.setText("Search complete")
        
        if not results:
            item = QListWidgetItem("No similar audio files found")
            item_font = QFont("Arial", 10)
            item_font.setItalic(True)
            item.setFont(item_font)
            self.audio_results.addItem(item)
        else:
            for i, result in enumerate(results[:10], 1):
                item_text = f"{i}. [{result['similarity']:.3f}] {result['description']}"
                item = QListWidgetItem(item_text)
                item.setFont(QFont("Arial", 10))
                self.audio_results.addItem(item)
    
    def apply_styles(self):
        """Apply light and clear styling"""
        style = """
        QMainWindow {
            background-color: #f5f5f5;
        }
        QWidget {
            background-color: #f5f5f5;
            color: #2c3e50;
        }
        QPushButton {
            background-color: #3498db;
            color: white;
            border: none;
            border-radius: 5px;
            font-weight: bold;
            padding: 8px;
        }
        QPushButton:hover {
            background-color: #2980b9;
        }
        QPushButton:pressed {
            background-color: #1f618d;
        }
        QLineEdit {
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            padding: 5px;
            background-color: white;
        }
        QLineEdit:focus {
            border: 2px solid #3498db;
        }
        QComboBox {
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            padding: 5px;
            background-color: white;
        }
        QComboBox:focus {
            border: 2px solid #3498db;
        }
        QListWidget {
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            background-color: white;
            gridline-color: #ecf0f1;
        }
        QListWidget::item:selected {
            background-color: #3498db;
            color: white;
        }
        QLabel {
            color: #2c3e50;
        }
        QTabWidget::pane {
            border: 2px solid #bdc3c7;
        }
        QTabBar::tab {
            background-color: #ecf0f1;
            color: #2c3e50;
            padding: 8px 20px;
            border: 1px solid #bdc3c7;
        }
        QTabBar::tab:selected {
            background-color: #3498db;
            color: white;
        }
        """
        self.setStyleSheet(style)


def main():
    app = QApplication(sys.argv)
    window = SearchIndexationInterface()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
