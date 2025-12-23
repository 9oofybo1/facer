from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap

from styles import STYLE
import cv2
import numpy as np

from image_utils import extract_face
from recognition import compare_faces
from database import get_all_photos, get_person_by_id


class RecognitionWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Распознавание")
        self.setStyleSheet(STYLE)
        self.setFixedSize(900, 700)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        # ===== Основной layout (горизонтальный) =====
        main_layout = QHBoxLayout(self)
        main_layout.setAlignment(Qt.AlignCenter)
        main_layout.setSpacing(30)
        main_layout.setContentsMargins(40, 40, 40, 40)

        # ===== Левая часть — видео =====
        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignCenter)
        left_layout.setSpacing(10)

        title = QLabel("Распознавание лиц")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        self.video = QLabel()
        self.video.setFixedSize(500, 400)
        self.video.setStyleSheet("background-color: black;")
        self.video.setAlignment(Qt.AlignCenter)

        left_layout.addWidget(title)
        left_layout.addWidget(self.video)

        # ===== Правая часть — информация =====
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignCenter)
        right_layout.setSpacing(12)

        info_title = QLabel("Результат распознавания")
        info_title.setAlignment(Qt.AlignCenter)

        self.info_box = QTextEdit()
        self.info_box.setReadOnly(True)
        self.info_box.setFixedSize(300, 300)
        self.info_box.setText("Ожидание распознавания...")

        btn_exit = QPushButton("Выход")
        btn_exit.clicked.connect(self.close)

        right_layout.addWidget(info_title)
        right_layout.addWidget(self.info_box)
        right_layout.addWidget(btn_exit, alignment=Qt.AlignCenter)

        # ===== Добавляем части в основной layout =====
        main_layout.addLayout(left_layout)
        main_layout.addLayout(right_layout)

        # ===== Камера =====
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        face = extract_face(frame)

        best_score = 0
        best_person_id = None

        if face is not None:
            for person_id, blob in get_all_photos():
                db_img = cv2.imdecode(
                    np.frombuffer(blob, np.uint8),
                    cv2.IMREAD_GRAYSCALE
                )
                score = compare_faces(face, db_img)
                if score > best_score:
                    best_score = score
                    best_person_id = person_id

        # ===== Обновление текстовой информации =====
        if best_score >= 50 and best_person_id is not None:
            person = get_person_by_id(best_person_id)
            self.update_person_info(person, best_score)
        else:
            self.update_person_info(None, best_score)

        # ===== Видео без текста =====
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        self.video.setPixmap(QPixmap.fromImage(img))

    def update_person_info(self, person, similarity):
        if person is None:
            self.info_box.setText(
                "Результат:\n\n"
                "Неопознанное лицо\n\n"
                f"Совпадение: {similarity:.1f}%"
            )
        else:
            self.info_box.setText(
                "Результат распознавания:\n\n"
                f"Имя: {person[1]}\n"
                f"Фамилия: {person[2]}\n"
                f"Академическая группа: {person[3]}\n\n"
                f"Совпадение: {similarity:.1f}%"
            )

    def closeEvent(self, event):
        if self.cap.isOpened():
            self.cap.release()
        event.accept()
