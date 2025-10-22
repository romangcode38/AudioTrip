import sys
import os
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QMessageBox,
    QProgressBar, QGroupBox, QFormLayout
)
from PyQt5.QtCore import Qt

class MP3Splitter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎵 MP3 Splitter")
        self.resize(550, 300)
        self.setStyleSheet("""
            QWidget {
                font-size: 12pt;
            }
            QPushButton {
                padding: 6px;
            }
            QProgressBar {
                text-align: center;
                height: 25px;
            }
        """)

        main_layout = QVBoxLayout()

        # --- Input group ---
        input_group = QGroupBox("Input MP3")
        input_layout = QHBoxLayout()
        self.input_edit = QLineEdit()
        browse_in = QPushButton("Browse…")
        browse_in.clicked.connect(self.browse_input)
        input_layout.addWidget(self.input_edit)
        input_layout.addWidget(browse_in)
        input_group.setLayout(input_layout)

        # --- Output group ---
        output_group = QGroupBox("Output Folder")
        output_layout = QHBoxLayout()
        self.output_edit = QLineEdit()
        browse_out = QPushButton("Browse…")
        browse_out.clicked.connect(self.browse_output)
        output_layout.addWidget(self.output_edit)
        output_layout.addWidget(browse_out)
        output_group.setLayout(output_layout)

        # --- Options group ---
        options_group = QGroupBox("Options")
        options_layout = QFormLayout()
        self.chunk_edit = QLineEdit("10")
        options_layout.addRow("Chunk length (minutes):", self.chunk_edit)
        options_group.setLayout(options_layout)

        # --- Buttons and progress ---
        self.start_button = QPushButton("Split MP3")
        self.start_button.setStyleSheet("font-size:14pt; font-weight:bold; height:40px;")
        self.start_button.clicked.connect(self.split_mp3)

        self.progress = QProgressBar()
        self.progress.setAlignment(Qt.AlignCenter)
        self.progress.setValue(0)

        # Add everything to main layout
        main_layout.addWidget(input_group)
        main_layout.addWidget(output_group)
        main_layout.addWidget(options_group)
        main_layout.addWidget(self.start_button)
        main_layout.addWidget(self.progress)

        self.setLayout(main_layout)
        self.center()

    def center(self):
        """Center the window on screen."""
        frame = self.frameGeometry()
        screen = QApplication.desktop().screenNumber(QApplication.desktop().cursor().pos())
        center_point = QApplication.desktop().screenGeometry(screen).center()
        frame.moveCenter(center_point)
        self.move(frame.topLeft())

    def browse_input(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select MP3 file", "", "MP3 Files (*.mp3)")
        if file:
            self.input_edit.setText(file)

    def browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.output_edit.setText(folder)

    def split_mp3(self):
        input_file = self.input_edit.text()
        output_folder = self.output_edit.text()
        try:
            chunk_length_min = float(self.chunk_edit.text())
        except ValueError:
            QMessageBox.warning(self, "Error", "Chunk length must be a number")
            return

        if not os.path.isfile(input_file):
            QMessageBox.warning(self, "Error", "Invalid input file")
            return
        if not os.path.isdir(output_folder):
            os.makedirs(output_folder, exist_ok=True)

        # Get total duration (seconds) using ffprobe
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
             input_file],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT
        )
        duration = float(result.stdout)

        chunk_length_sec = chunk_length_min * 60
        num_chunks = int(duration // chunk_length_sec + (duration % chunk_length_sec > 0))

        self.progress.setMaximum(num_chunks)
        self.progress.setValue(0)

        for i in range(num_chunks):
            start_time = i * chunk_length_sec
            out_file = os.path.join(output_folder, f"fragment_{i+1}.mp3")

            subprocess.run([
                "ffmpeg",
                "-y",
                "-ss", str(start_time),
                "-i", input_file,
                "-t", str(chunk_length_sec),
                "-acodec", "copy",
                out_file
            ])

            self.progress.setValue(i + 1)
            QApplication.processEvents()

        QMessageBox.information(self, "Done", f"Split into {num_chunks} fragments!")
        self.progress.setValue(0)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MP3Splitter()
    win.show()
    sys.exit(app.exec_())
