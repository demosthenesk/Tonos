"""Αναλυτικός αυτοέλεγχος ενός χτισμένου αρχείου: `tonos --self-test --report ΦΑΚΕΛΟΣ`.

Τρέχει μέσα στο ίδιο το .exe ή AppImage, γιατί τα tests δεν βλέπουν τι λείπει από ένα πακέτο. Γράφει report.json, εικόνες
και ένα WAV. Η πραγματική έξοδος ήχου ανοίγει μόνο με μηδενικό πλάτος: δεν ακούγεται τίποτε.
"""
import json
import os
import platform
import struct
import sys
import time

import numpy as np

from tonos import VERSION, i18n
from tonos.i18n import tr
from tonos.output import Output, export_wav, list_devices
from tonos.presets import PRESETS
from tonos.qt import BINDING, QtCore
from tonos.synth import BB, Spec, Synth
from tonos.ui.style import load_fonts, missing_chars


def measured_peak(path, channel):
    """Ισχυρότερη συχνότητα ενός καναλιού 24 bit, από το αρχείο όπως γράφτηκε."""
    with open(path, "rb") as f:
        raw = np.frombuffer(f.read()[44:], np.uint8).reshape(-1, 2, 3)[:, channel]
    x = raw[:, 0] * 1.0 + raw[:, 1] * 256.0 + raw[:, 2].astype(np.int8) * 65536.0
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    return float(np.fft.rfftfreq(len(x), 1 / 48000)[spec.argmax()])


def real_output():
    out = Output(Synth(Spec(), 0.0))
    try:
        out.start()
        backend = out._dev.backend
        time.sleep(1.5)
        return {"ok": out.synth.played > 0, "backend": backend, "seconds": out.synth.played / out.synth.sr}
    except Exception as e:
        return {"ok": False, "error": str(e)}
    finally:
        out.close()


def run(win, ctl, folder):
    os.makedirs(folder, exist_ok=True)
    app = QtCore.QCoreApplication.instance()
    r = {"version": VERSION, "frozen": bool(getattr(sys, "frozen", False)), "bits": struct.calcsize("P") * 8,
         "python": platform.python_version(), "qt": f"{BINDING} {QtCore.qVersion()}", "platform": sys.platform,
         "system_language": i18n.system_language(), "presets": len(PRESETS), "settings_folder": str(ctl.settings.path.parent),
         "loaded": ctl.settings.get("self_test", "")}
    r["saved"] = ctl.settings.set("self_test", "saved earlier")
    titles = {}
    for lang in ("el", "en"):
        i18n.set_language(lang)
        win.build()
        for page in ("player", "catalogue", "evidence", "mine", "export", "settings", "info"):
            win.go(page)
            for _ in range(5):
                app.processEvents()
            win.grab().save(os.path.join(folder, f"{lang}-{page}.png"))
        titles[lang] = tr("Αναπαραγωγή", "Player")
    r["languages"] = titles
    r["font"], r["missing_characters"] = load_fonts(), missing_chars()
    r["sound_survived_language_switch"] = ctl.state == "playing"
    wav = os.path.join(folder, "bb-10-340.wav")
    export_wav(wav, Spec(BB, 10, 340, centered=True), 6, 0.1)
    r["wav_hz"] = [round(measured_peak(wav, c), 2) for c in (0, 1)]
    r["devices"] = len(list_devices())
    r["real_output_at_zero_level"] = real_output()
    r["ok"] = (r["sound_survived_language_switch"] and r["presets"] > 0 and not r["missing_characters"]
               and all(abs(a - b) < 0.5 for a, b in zip(r["wav_hz"], (335, 345))))
    with open(os.path.join(folder, "report.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    return r["ok"]
