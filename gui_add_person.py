from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit,
    QPushButton, QLabel, QFileDialog,
    QMessageBox
)
from PyQt5.QtCore import Qt
from styles import STYLE

from person_service import add_person
from image_utils import extract_face, image_to_bytes
from database import add_photo
from gui_camera_capture import CameraCaptureWindow
import cv2


class AddPersonWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Добавление человека")
        self.setFixedSize(900, 700)
        self.setStyleSheet(STYLE)

        # окно поверх других
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        self.person_created = False
        self.person_id = None

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(60, 40, 60, 40)

        title = QLabel("Добавление человека")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        self.first = QLineEdit()
        self.first.setPlaceholderText("Имя")

        self.last = QLineEdit()
        self.last.setPlaceholderText("Фамилия")

        self.group = QLineEdit()
        self.group.setPlaceholderText("Группа")

        self.desc = QLineEdit()
        self.desc.setPlaceholderText("Описание (необязательно)")

        btn_files = QPushButton("Добавить фото из файлов")
        btn_cam = QPushButton("Добавить фото с камеры")
        btn_exit = QPushButton("Выход")

        # кнопки чуть выше
        for b in (btn_files, btn_cam, btn_exit):
            b.setMinimumHeight(40)

        btn_files.clicked.connect(self.from_files)
        btn_cam.clicked.connect(self.from_camera)
        btn_exit.clicked.connect(self.close)

        layout.addWidget(title)
        layout.addWidget(self.first)
        layout.addWidget(self.last)
        layout.addWidget(self.group)
        layout.addWidget(self.desc)
        layout.addSpacing(15)
        layout.addWidget(btn_files)
        layout.addWidget(btn_cam)
        layout.addSpacing(15)
        layout.addWidget(btn_exit, alignment=Qt.AlignCenter)

    # ---------- логика ----------

    def create_person_once(self):
        """Создаёт человека только один раз"""
        if not self.person_created:
            self.person_id = add_person(
                self.first.text(),
                self.last.text(),
                self.group.text(),
                self.desc.text() or None
            )
            self.person_created = True
        return self.person_id

    def validate_fields(self):
        if not self.first.text() or not self.last.text() or not self.group.text():
            QMessageBox.warning(
                self,
                "Ошибка",
                "Имя, фамилия и группа обязательны"
            )
            return False
        return True

    def from_files(self):
        if not self.validate_fields():
            return

        pid = self.create_person_once()
        files, _ = QFileDialog.getOpenFileNames(self, "Выбор изображений")

        count = 0
        for f in files:
            img = cv2.imread(f)
            if img is None:
                continue

            face = extract_face(img)
            if face is None:
                continue

            data = image_to_bytes(face)
            add_photo(pid, f, "jpg", len(data), data)
            count += 1

        QMessageBox.information(
            self,
            "Готово",
            f"Изображения успешно добавлены!\nДобавлено: {count}"
        )

    def from_camera(self):
        if not self.validate_fields():
            return

        pid = self.create_person_once()

        def on_finish(faces):
            for face in faces:
                _, buf = cv2.imencode(".jpg", face)
                data = buf.tobytes()
                add_photo(pid, "camera", "jpg", len(data), data)

            QMessageBox.information(
                self,
                "Готово",
                "Изображения успешно добавлены!"
            )

        self.cam = CameraCaptureWindow(on_finish)
        self.cam.show()
