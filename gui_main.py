from PyQt5.QtWidgets import QMainWindow, QWidget, QPushButton, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
from gui_add_person import AddPersonWindow
from gui_database import DatabaseWindow
from gui_recognition import RecognitionWindow

from styles import STYLE

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Система распознавания образов")
        self.setFixedSize(900, 700)

        central = QWidget()
        central.setStyleSheet(STYLE)

        layout = QVBoxLayout(central)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(60, 40, 60, 40)

        title = QLabel("Система распознавания образов")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        btn_add = QPushButton("Добавление человека")
        btn_db = QPushButton("База данных")
        btn_rec = QPushButton("Распознавание")

        btn_add.clicked.connect(self.open_add)
        btn_db.clicked.connect(self.open_db)
        btn_rec.clicked.connect(self.open_rec)

        layout.addWidget(title)
        layout.addSpacing(20)
        layout.addWidget(btn_add, alignment=Qt.AlignCenter)
        layout.addWidget(btn_db, alignment=Qt.AlignCenter)
        layout.addWidget(btn_rec, alignment=Qt.AlignCenter)

        self.setCentralWidget(central)

    def open_add(self):
        self.w = AddPersonWindow()
        self.w.show()

    def open_db(self):
        self.w = DatabaseWindow()
        self.w.show()

    def open_rec(self):
        self.w = RecognitionWindow()
        self.w.show()