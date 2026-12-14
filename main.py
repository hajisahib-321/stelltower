"""TOWER STEEL – entry point.

    python main.py                       run the program
    TowerSteel.exe --selftest [out.txt]  headless check used by the build (CI)
"""
import os
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from app import config
from app.db.base import init_db
from app.ui import theme
from app.ui.login import LoginDialog
from app.ui.main_window import MainWindow


def selftest(out_path=None) -> int:
    """Starts the real program parts inside a throw-away data folder and
    checks that the bundle is complete (fonts, icon, DB, UI, dashboard)."""
    import tempfile
    lines, ok = [], True

    def check(name, cond, extra=""):
        nonlocal ok
        ok &= bool(cond)
        lines.append(f"{'OK  ' if cond else 'FAIL'} {name} {extra}".rstrip())

    try:
        os.environ["TOWERSTEEL_HOME"] = tempfile.mkdtemp(prefix="towersteel_selftest_")
        if not sys.platform.startswith("win"):
            os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QApplication(sys.argv)
        app.setLayoutDirection(Qt.RightToLeft)
        theme.apply(app)
        from PySide6.QtGui import QFontDatabase
        check("font Vazirmatn", "Vazirmatn" in QFontDatabase.families())
        check("icon file", config.resource_path("assets", "icon", "towersteel.ico").exists())
        init_db()
        check("database file", config.db_path().exists(), str(config.db_path()))
        from app.core import auth
        auth.create_first_admin("selftest", "Self Test", "selftest1")
        user = auth.login("selftest", "selftest1")
        win = MainWindow(user)
        win.show()
        app.processEvents()
        check("main window renders", not win.grab().isNull())
        from app.services import dashboard
        snap = dashboard.snapshot()
        check("dashboard numbers", snap["cash"]["AFN"] == 0)
    except Exception as e:  # noqa
        ok = False
        import traceback
        lines.append("FAIL exception: " + "".join(traceback.format_exception(e)))
    lines.append("SELFTEST " + ("OK" if ok else "FAILED"))
    text = "\n".join(lines)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)
    return 0 if ok else 1


def main() -> int:
    if "--selftest" in sys.argv:
        i = sys.argv.index("--selftest")
        return selftest(sys.argv[i + 1] if len(sys.argv) > i + 1 else None)
    app = QApplication(sys.argv)
    app.setApplicationName(config.APP_NAME_EN)
    app.setLayoutDirection(Qt.RightToLeft)
    theme.apply(app)
    app.setWindowIcon(QIcon(str(config.resource_path("assets", "icon", "towersteel.ico"))))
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
