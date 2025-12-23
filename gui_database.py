from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QTableView, QHBoxLayout
)
from PyQt5.QtGui import QStandardItemModel, QStandardItem, QPixmap, QImage
from PyQt5.QtCore import Qt
from styles import STYLE
from database import get_all_persons, delete_person, get_photos_by_person
import cv2, numpy as np

class DatabaseWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("База данных")
        self.setFixedSize(900, 700)
        self.setStyleSheet(STYLE)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(60, 40, 60, 40)

        title = QLabel("База данных")
        title.setObjectName("title")

        self.table = QTableView()
        self.model = QStandardItemModel(0, 4)
        self.model.setHorizontalHeaderLabels([
            "ID", "Имя", "Фамилия", "Группа"
        ])
        self.table.setModel(self.model)
        self.table.clicked.connect(self.show_photos)

        btn_del = QPushButton("Удалить выбранного")
        btn_del.clicked.connect(self.remove)

        self.photo = QLabel("Выберите человека")
        self.photo.setAlignment(Qt.AlignCenter)
        self.photo.setFixedHeight(200)

        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(self.photo)
        layout.addWidget(btn_del)

        btn_exit = QPushButton("Выход")
        btn_exit.clicked.connect(self.close)

        layout.addWidget(btn_exit, alignment=Qt.AlignCenter)

        self.load()

    def load(self):
        self.model.removeRows(0, self.model.rowCount())
        for p in get_all_persons():
            self.model.appendRow([
                QStandardItem(str(p[0])),
                QStandardItem(p[1]),
                QStandardItem(p[2]),
                QStandardItem(p[3])
            ])

    def current_person_id(self):
        idx = self.table.currentIndex()
        if not idx.isValid(): return None
        return int(self.model.item(idx.row(), 0).text())

    def remove(self):
        pid = self.current_person_id()
        if pid is None: return
        delete_person(pid)
        self.load()
        self.photo.setText("Удалено")

    def show_photos(self):
        pid = self.current_person_id()
        photos = get_photos_by_person(pid)
        if not photos:
            self.photo.setText("Нет фото")
            return

        blob = photos[0][1]
        img = cv2.imdecode(np.frombuffer(blob, np.uint8), cv2.IMREAD_COLOR)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch*w, QImage.Format_RGB888)
        self.photo.setPixmap(QPixmap.fromImage(qimg).scaled(
            self.photo.width(), self.photo.height(), Qt.KeepAspectRatio
        ))