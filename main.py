"""Point d'entrée : python main.py."""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    application = QApplication(sys.argv)
    stylesheet = Path(__file__).parent / "ui" / "theme.qss"
    application.setStyleSheet(stylesheet.read_text(encoding="utf-8"))
    window = MainWindow()
    window.show()
    return application.exec()


if __name__ == "__main__":
    sys.exit(main())
