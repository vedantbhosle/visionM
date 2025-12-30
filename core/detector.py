# core/detector.py

import os
import time
import json
import serial
from ultralytics import YOLO

class DefectDetector:
    """
    Reusable detection engine for GUI / CLI / Executable apps.
    Handles:
    - YOLO inference
    - Folder-based image processing
    - USB / Serial signaling
    """

    def __init__(self, config_path="config.json"):
        # Load configuration
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file '{config_path}' not found")

        with open(config_path, "r") as f:
            self.config = json.load(f)

        self.model_path = self.config.get("model_path", "best.pt")
        self.baud_rate = self.config.get("baud_rate", 9600)

        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model '{self.model_path}' not found")

        print(f"[INIT] Loading YOLO model: {self.model_path}")
        self.model = YOLO(self.model_path)
        print("[INIT] Model loaded successfully")

        self.serial_conn = None

    # -------------------------
    # Serial Handling
    # -------------------------
    def connect_serial(self, port=None):
        if not port:
            print("[INFO] No serial port provided → Simulation mode")
            return

        try:
            self.serial_conn = serial.Serial(port, self.baud_rate, timeout=1)
            time.sleep(2)
            print(f"[OK] Serial connected: {port}")
        except Exception as e:
            raise RuntimeError(f"Serial connection failed: {e}")

    def _send_serial(self, signal):
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.write(f"{signal}\n".encode())
        else:
            print(f"[SIMULATED USB] {signal}")

    # -------------------------
    # Core Detection Logic
    # -------------------------
    def process_image(self, image_path):
        name = os.path.basename(image_path)
        results = self.model(image_path, verbose=False)

        detected = []
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                detected.append(self.model.names[cls_id])

        if detected:
            unique = sorted(set(detected))
            self._send_serial("1")
            return {
                "image": name,
                "status": "Defective",
                "types": unique,
                "message": f"{name}: Defective ({', '.join(unique)})"
            }
        else:
            self._send_serial("0")
            return {
                "image": name,
                "status": "Good",
                "types": [],
                "message": f"{name}: Good"
            }

    def start_detection(self, folder_path, serial_port=None, delay=1):
        if not os.path.isdir(folder_path):
            raise ValueError("Invalid image folder")

        self.connect_serial(serial_port)

        images = sorted([
            f for f in os.listdir(folder_path)
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tiff"))
        ])

        results = []
        for img in images:
            img_path = os.path.join(folder_path, img)
            res = self.process_image(img_path)
            print(res["message"])
            results.append(res)
            time.sleep(delay)

        if self.serial_conn:
            self.serial_conn.close()

        return results
