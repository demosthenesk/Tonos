"""Παράγει tonos.svg, tonos.png και tonos.ico από το εικονίδιο της εφαρμογής (tonos/ui/icons.py)."""
import os
import struct
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from tonos.qt import QBuffer, QApplication, QIODevice  # noqa: E402

from tonos.ui.icons import APP_ICON_SVG, _render_app  # noqa: E402

app = QApplication([])


def png(size):
    b = QBuffer()
    b.open(QIODevice.WriteOnly)
    _render_app(size).save(b, "PNG")
    return bytes(b.data())


(here / "tonos.svg").write_text(APP_ICON_SVG, encoding="utf-8")
(here / "tonos.png").write_bytes(png(256))
sizes = (16, 24, 32, 48, 64, 128, 256)
images = [png(s) for s in sizes]
head, offset = struct.pack("<HHH", 0, 1, len(sizes)), 6 + 16 * len(sizes)
for s, d in zip(sizes, images):
    head += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(d), offset)
    offset += len(d)
(here / "tonos.ico").write_bytes(head + b"".join(images))
