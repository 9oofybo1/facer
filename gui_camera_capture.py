from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
import cv2
import numpy as np

from image_utils import extract_face, face_cascade


class CameraCaptureWindow(QWidget):
    def __init__(self, on_finish, max_photos=100):
        super().__init__()
        self.setWindowTitle("Съёмка лица")
        self.setFixedSize(800, 600)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        self.on_finish = on_finish
        self.max_photos = max_photos
        self.captured = []

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        self.video = QLabel()
        self.video.setFixedSize(640, 480)
        self.video.setStyleSheet("background:black;")
        self.video.setAlignment(Qt.AlignCenter)

        self.progress = QLabel("0 / 100")
        self.progress.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.video)
        layout.addWidget(self.progress)

        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(80)  # небольшой интервал

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            if len(self.captured) < self.max_photos:
                face = gray[y:y+h, x:x+w]
                face = cv2.resize(face, (100, 100))
                self.captured.append(face)
                self.progress.setText(f"{len(self.captured)} / {self.max_photos}")

        if len(self.captured) >= self.max_photos:
            self.finish()

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        self.video.setPixmap(QPixmap.fromImage(img))

    def finish(self):
        self.timer.stop()
        self.cap.release()
        self.on_finish(self.captured)
        self.close()
