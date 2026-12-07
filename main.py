import sys
from PySide6.QtWidgets import QApplication
from src.gui import Window
app=QApplication(sys.argv)
w=Window(); w.show(); sys.exit(app.exec())
