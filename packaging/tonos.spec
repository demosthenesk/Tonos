# PyInstaller: φάκελος με όλες τις βιβλιοθήκες. Στα Windows γίνεται zip, στο Linux AppImage.
import os
import sys
from pathlib import Path

here = Path(SPECPATH)
src = here.parent
windows = sys.platform == "win32"
# Το tonos/qt.py δοκιμάζει PySide6 και μετά PySide2. Στο πακέτο μπαίνει μόνο αυτή που είναι εγκατεστημένη.
try:
    import PySide6  # noqa: F401
    qt, other = "PySide6", ["PySide2", "shiboken2"]
except ImportError:
    qt, other = "PySide2", ["PySide6", "shiboken6"]

datas, binaries = [(str(src / "LICENSE"), "."), (str(src / "tonos/fonts/*"), "fonts")], []
if windows:
    sys.path.insert(0, str(src))
    from tonos.ui import style
    style.ASSETS = Path(workpath) / "theme"
    for theme in style.THEMES:
        style.stylesheet(theme)
    datas.append((str(style.ASSETS / "*.svg"), "theme"))
    binaries.append((str(Path(os.environ["TONOS_UCRT"]) / "*.dll"), "."))     # packaging/get_ucrt.py

a = Analysis(
    [str(here / "launch.py")],
    pathex=[str(src)],
    datas=datas,
    binaries=binaries,
    # Η _miniaudio ζητά την _cffi_backend από κώδικα C, οπότε το PyInstaller δεν τη βλέπει μόνο του. Το ίδιο
    # και η secrets, που τη ζητά η numpy.random.
    hiddenimports=["_cffi_backend", "_miniaudio", "secrets"],
    excludes=["tkinter", "unittest", "pytest", *other,
              *(f"{qt}.{m}" for m in ("QtNetwork", "QtQml", "QtQuick", "QtOpenGL", "QtTest"))],
)
# Κομμάτια της Qt που το πρόγραμμα δεν χρησιμοποιεί και που το PyInstaller φέρνει μαζί με τα πρόσθετά της.
UNUSED = ("qt5pdf", "qt5quick", "qt5virtualkeyboard", "qt5websockets", "qpdf", "qwebgl", "qtvirtualkeyboard",
          "qtuiotouch")
a.binaries = [b for b in a.binaries if not Path(b[0].replace("\\", "/")).name.lower().startswith(UNUSED)]
pyz = PYZ(a.pure)
# Φάκελος και όχι ένα αρχείο: τίποτε δεν αποσυμπιέζεται σε προσωρινό φάκελο κατά την εκκίνηση.
name = "Tonos" if windows else "tonos"
icon = str(here / "tonos.ico") if windows else None
programs = [EXE(pyz, a.scripts, exclude_binaries=True, name=name, icon=icon, console=False, upx=False)]
if windows:                                  # το ίδιο πρόγραμμα με κονσόλα, για διάγνωση (Tonos-debug.bat)
    programs.append(EXE(pyz, a.scripts, exclude_binaries=True, name=name + "-debug", icon=icon, console=True, upx=False))
coll = COLLECT(*programs, a.binaries, a.datas, name=name, upx=False)
