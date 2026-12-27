# PyInstaller 3.5, η τελευταία έκδοση για Python 3.4. Τρέχει στον φάκελο που γράφει το convert.py.
import os
import sys

app = os.path.abspath(".")
sys.path.insert(0, app)
import tonos  # noqa: E402,F401
from pathlib import Path  # noqa: E402
from tonos.ui import style  # noqa: E402
style.ASSETS = Path(workpath) / "theme"
for theme in style.THEMES:
    style.stylesheet(theme)
import _sounddevice_data  # noqa: E402
portaudio = os.path.join(list(_sounddevice_data.__path__)[0], "portaudio-binaries", "libportaudio32bit.dll")
python = os.path.dirname(sys.executable)

a = Analysis(["launch.py"], pathex=[app],
             datas=[("LICENSE", "."), ("tonos/fonts/*", "fonts"), (str(style.ASSETS / "*.svg"), "theme")],
             binaries=[(portaudio, "_sounddevice_data/portaudio-binaries"),
                       (os.path.join(python, "msvcp100.dll"), "."), (os.path.join(python, "msvcr100.dll"), ".")],
             hiddenimports=["_cffi_backend", "_sounddevice", "_sounddevice_data", "PySide.QtXml"],
             excludes=["tkinter", "numpy.testing.tests", "pkg_resources", "setuptools", "distutils", "PySide.QtNetwork",
                       "PySide.QtOpenGL", "PySide.QtDeclarative", "PySide.QtScript", "PySide.QtSql", "PySide.QtWebKit"])
# Πρόσθετα της Qt που δεν χρησιμοποιούνται. Μένουν οι εικόνες και τα εικονίδια SVG.
KEEP = ("qsvg4.dll", "qsvgicon4.dll", "qico4.dll")
a.binaries = [b for b in a.binaries if "plugins" not in b[0].lower() or os.path.basename(b[0].replace("\\", "/")).lower() in KEEP]
pyz = PYZ(a.pure)
programs = [EXE(pyz, a.scripts, exclude_binaries=True, name=name, icon="tonos.ico", console=console, upx=False)
            for name, console in (("Tonos", False), ("Tonos-debug", True))]
coll = COLLECT(programs[0], programs[1], a.binaries, a.datas, name="Tonos", upx=False)
