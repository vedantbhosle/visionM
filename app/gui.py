import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel,
    QFileDialog, QTextEdit, QVBoxLayout, QHBoxLayout,
    QComboBox
)
from PyQt5.QtCore import QThread, pyqtSignal
import serial.tools.list_ports

from core.detector import DefectDetector


# ----------------------------
# Worker Thread
# ----------------------------
class DetectionWorker(QThread):
    log_signal = pyqtSignal(str)

    def __init__(self, folder, port):
        super().__init__()
        self.folder = folder
        self.port = port

    def run(self):
        try:
            detector = DefectDetector("config.json")
            results = detector.start_detection(
                folder_path=self.folder,
                serial_port=self.port
            )

            for res in results:
                self.log_signal.emit(res["message"])

        except Exception as e:
            self.log_signal.emit(f"[ERROR] {str(e)}")


# ----------------------------
# Main GUI
# ----------------------------
class DefectDetectionApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Defect Detection App")
        self.setGeometry(200, 200, 700, 450)

        self.folder_path = None

        self.init_ui()
        self.load_serial_ports()

    def init_ui(self):
        layout = QVBoxLayout()

        # Folder selection
        self.folder_label = QLabel("No folder selected")
        self.btn_select_folder = QPushButton("Select Image Folder")
        self.btn_select_folder.clicked.connect(self.select_folder)

        # Serial port dropdown
        self.port_dropdown = QComboBox()
        self.port_dropdown.addItem("Simulation (No USB)", None)

        # Detect button
        self.btn_detect = QPushButton("Detect Defects")
        self.btn_detect.clicked.connect(self.start_detection)

        # Log area
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)

        # Layout grouping
        layout.addWidget(self.btn_select_folder)
        layout.addWidget(self.folder_label)
        layout.addWidget(QLabel("Serial Port:"))
        layout.addWidget(self.port_dropdown)
        layout.addWidget(self.btn_detect)
        layout.addWidget(QLabel("Detection Logs:"))
        layout.addWidget(self.log_box)

        self.setLayout(layout)

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Image Folder")
        if folder:
            self.folder_path = folder
            self.folder_label.setText(folder)

    def load_serial_ports(self):
        ports = serial.tools.list_ports.comports()
        for port in ports:
            self.port_dropdown.addItem(port.device, port.device)

    def start_detection(self):
        if not self.folder_path:
            self.log_box.append("[INFO] Please select a folder first")
            return

        port = self.port_dropdown.currentData()
        self.log_box.append("[INFO] Starting detection...")

        self.worker = DetectionWorker(self.folder_path, port)
        self.worker.log_signal.connect(self.log_box.append)
        self.worker.start()


# ----------------------------
# App Entry
# ----------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DefectDetectionApp()
    window.show()
    sys.exit(app.exec_())
