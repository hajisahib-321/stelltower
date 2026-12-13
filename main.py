"""TOWER STEEL – entry point."""
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from app import config
from app.db.base import init_db
from app.ui import theme
from app.ui.login import LoginDialog
from app.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(config.APP_NAME_EN)
    app.setLayoutDirection(Qt.RightToLeft)
    theme.apply(app)
    try:
        init_db()
    except Exception as e:  # pragma: no cover
        QMessageBox.critical(None, "خطا", f"باز کردن پایگاه داده ممکن نشد:\n{e}")
        return 1
    while True:
        dlg = LoginDialog()
        if dlg.exec() != LoginDialog.Accepted:
            return 0
        win = MainWindow(dlg.user)
        relogin = {"v": False}

        def _logout():
            relogin["v"] = True
            win.close()
        win.logout_requested.connect(_logout)
        win.show()
        app.exec()
        if not relogin["v"]:
            return 0


if __name__ == "__main__":
    sys.exit(main())
