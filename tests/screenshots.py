"""Εικόνες κάθε σελίδας, σε δύο θέματα και δύο γλώσσες, χωρίς οθόνη και χωρίς ήχο.

    python tests/screenshots.py ΦΑΚΕΛΟΣ [πλάτος ύψος]
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["TONOS_CONFIG_DIR"] = tempfile.mkdtemp()

from tonos.qt import QApplication, QEventLoop, QLabel, QPushButton, QScrollArea, QTimer  # noqa: E402

from tonos import i18n  # noqa: E402
from tonos.controller import Controller  # noqa: E402
from tonos.synth import AM, BB, PT, Spec  # noqa: E402
from tonos.ui.main_window import MainWindow  # noqa: E402
from tonos.ui.pages import NameDialog, Welcome  # noqa: E402

out = sys.argv[1]
size = tuple(map(int, sys.argv[2:4])) or (1180, 780)
os.makedirs(out, exist_ok=True)
app = QApplication([])
app.setStyle("Fusion")
ctl = Controller(null_audio=True)
win = MainWindow(ctl)
win.resize(*size)
win.show()
problems = []


def wait(ms=300):                    # η Qt τακτοποιεί μια νέα σελίδα σε περισσότερα από ένα βήματα
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def clipped(root, name):
    """Ετικέτες και κουμπιά που δεν χωρούν το κείμενό τους."""
    for w in root.findChildren(QLabel) + root.findChildren(QPushButton):
        if not w.isVisible() or not w.text():
            continue
        if isinstance(w, QLabel) and w.wordWrap():
            bad = w.height() < w.heightForWidth(w.width()) - 1
        else:
            bad = w.width() < w.sizeHint().width() - 1 or w.height() < w.sizeHint().height() - 1
        if bad:
            problems.append(f"{name}: {w.text()[:60]!r}")
    for sa in root.findChildren(QScrollArea):
        if sa.isVisible() and sa.widget().width() > sa.viewport().width():
            problems.append(f"{name}: περιεχόμενο πλατύτερο κατά {sa.widget().width() - sa.viewport().width()} px")


def shot(name, widget=None):
    wait()
    w = widget or win
    tag = f"{i18n.language()}-{win.theme}-{name}"
    clipped(w, tag)
    w.grab().save(f"{out}/{tag}.png")
    page = win.pages[win.current]
    bar = page.area.verticalScrollBar()
    if widget is None and bar.maximum() > 0:
        bar.setValue(bar.maximum())
        wait()
        win.grab().save(f"{out}/{tag}-end.png")
        bar.setValue(0)


for lang in ("el", "en"):
    for theme in ("dark", "light"):
        i18n.set_language(lang)
        ctl.settings.set("theme", theme)
        ctl.settings.set("user_presets", [])
        win.build()
        win.go("mine")
        shot("mine-empty")
        win.go("player")
        ctl.load("cat", "pt-528")
        shot("player-uses")
        for f in (528, 963):
            ctl.load("cat", f"pt-{f}")
            shot(f"player-chakra-{f}")
        ctl.load("cat", "pt-90")
        shot("player-90")
        win.go("catalogue")
        win.pages["catalogue"].search.setText("90")
        shot("catalogue-90")
        win.pages["catalogue"].search.setText("chakra")
        shot("catalogue-chakra")
        win.pages["catalogue"].search.clear()
        win.go("player")
        ctl.edit(kind="PN")
        shot("player-noise")
        ctl.load("cat", "bb-10-340")
        ctl.play()
        wait(400)
        shot("player-beat")
        ctl.stop()
        ctl.load("cat", "pt-440")
        ctl.edit(freq=7.83)
        ctl.set_volume(80)
        shot("player-custom")
        ctl.edit(kind=PT, freq=5)
        shot("player-inaudible")
        ctl.load("cat", "pt-18000")
        shot("player-high")
        ctl.edit(kind="PN")
        shot("player-noise")
        ctl.set_volume(20)
        for n, s in (("Βράδυ / Evening", Spec(BB, 3, 250)), ("7,83 AM", Spec(AM, 7.83)), ("440", Spec())):
            ctl._set(s)
            ctl.save_user(n)
        win.go("mine")
        shot("mine")
        win.go("catalogue")
        page = win.pages["catalogue"]
        for q, name in (("432", "catalogue"), ("schumann", "catalogue-info"), ("zzz", "catalogue-none"),
                        ("tinnitus", "catalogue-high-info"), ("12.500", "catalogue-high"), ("", "catalogue-all")):
            page.search.setText(q)
            shot(name)
        page.search.setText("432")
        win.explain("N")
        shot("evidence")
        ctl.export_result = ("ok", "/home/user/Music/Tonos BB 10Hz 5min.wav")
        ctl.load("cat", "pt-12500")
        win.go("export")
        win.pages["export"].sync_export()
        shot("export")
        win.go("settings")
        shot("settings")
        win.go("info")
        shot("info")
        for d, name in ((Welcome(win), "welcome"), (NameDialog(win, "440 Hz"), "save")):
            d.show()
            shot(name, d)
            d.close()
ctl.shutdown()
print("\n".join(problems) or "Κανένα κομμένο κείμενο")
sys.exit(bool(problems))
