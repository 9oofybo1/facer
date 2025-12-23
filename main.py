import sys
from PyQt5.QtWidgets import QApplication
from gui_main import MainWindow
from database import init_db

init_db()
app = QApplication(sys.argv)
win = MainWindow()
win.show()
sys.exit(app.exec_())