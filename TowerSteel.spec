# -*- mode: python ; coding: utf-8 -*-
# PyInstaller recipe.  Build:  pyinstaller TowerSteel.spec --noconfirm
# Result: dist/TowerSteel/TowerSteel.exe (+ _internal) - no Python needed on the target PC.
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets')],
    hiddenimports=['sqlalchemy.dialects.sqlite', 'PySide6.QtCharts',
                   'PySide6.QtSvg', 'PySide6.QtOpenGLWidgets'],
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter', 'pytest', 'PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets',
              'PySide6.Qt3DCore', 'PySide6.QtQuick', 'PySide6.QtQml'],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name='TowerSteel',
    debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
    console=False,
    icon='assets/icon/towersteel.ico',
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='TowerSteel')
