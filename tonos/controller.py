"""Κατάσταση της εφαρμογής: τρέχουσα ρύθμιση, αναπαραγωγή, αποθηκευμένες ρυθμίσεις, εξαγωγή."""
from __future__ import annotations

import json
import math
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

from tonos.qt import QObject, QThread, QTimer, Signal

from tonos import APP_ID, APP_NAME, i18n
from tonos.i18n import tr
from tonos.output import Output, OutputError, export_wav
from tonos.presets import BY_ID, DEFAULT_ID
from tonos.synth import AM, AUDIBLE_MIN, BEAT_KINDS, DEFAULT_CARRIER, PT, Spec, Synth, volume_to_amp

START_VOLUME = 20                    # % σε κάθε εκκίνηση· η ένταση σκόπιμα δεν αποθηκεύεται
LOUD_VOLUME = 60                     # % πάνω από το οποίο εμφανίζεται προειδοποίηση
CEILINGS = (-24, -18, -12, -6)       # dBFS
DEFAULT_CEILING = -12
LONG_LISTEN = 60 * 60                # s συνεχούς ακρόασης
BREAK_RESET = 10 * 60                # s διαλείμματος που μηδενίζουν τον μετρητή
MAX_MINUTES = 180


def roaming_dir() -> Path:
    return Path(os.environ.get("APPDATA") or Path.home() / "AppData/Roaming") / APP_NAME


def portable_dir() -> Path | None:
    """Τα .exe είναι portable: τα δεδομένα μένουν δίπλα τους. Το sys.executable δείχνει το ίδιο το .exe και όχι τον
    προσωρινό φάκελο αποσυμπίεσης. None όταν τρέχει ο κώδικας ή το AppImage."""
    if sys.platform == "win32" and getattr(sys, "frozen", False):
        return Path(sys.executable).parent / f"{APP_NAME}-data"
    return None


def config_dir() -> Path:
    if os.environ.get("TONOS_CONFIG_DIR"):
        return Path(os.environ["TONOS_CONFIG_DIR"])
    if portable_dir():
        return portable_dir()
    if sys.platform == "win32":
        return roaming_dir()
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / APP_ID


def can_save(folder: Path) -> bool:
    probe = folder / f"write-test-{os.getpid()}"
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe.write_bytes(b"")
        probe.unlink()
        return True
    except OSError:
        return False


def old_settings() -> dict | None:
    """Ρυθμίσεις της 1.0.0, που τις κρατούσε στο προφίλ, αν το portable .exe δεν έχει ακόμη δικές του. Μόνο ανάγνωση."""
    if config_dir() != portable_dir() or (config_dir() / "settings.json").exists():
        return None
    try:
        d = json.loads((roaming_dir() / "settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d else None


class Settings:
    def __init__(self, path: Path | None = None):
        self.path = path or config_dir() / "settings.json"
        self.data = {}
        self.error = ""
        try:
            d = json.loads(self.path.read_text(encoding="utf-8"))
            self.data = d if isinstance(d, dict) else {}
        except FileNotFoundError:
            pass
        except (OSError, ValueError):
            # Κατεστραμμένο αρχείο: κρατείται αντίγραφο, για να μη χαθούν οι ρυθμίσεις του χρήστη.
            try:
                os.replace(self.path, self.path.with_suffix(".damaged.json"))
            except OSError:
                pass

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value) -> bool:
        self.data[key] = value
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, self.path)
            self.error = ""
            return True
        except OSError as e:
            self.error = str(e)
            return False


class ExportJob(QThread):
    progress = Signal(float)

    def __init__(self, path, spec, seconds, amplitude, bits, parent=None):
        super().__init__(parent)
        self.path, self.args = path, (spec, seconds, amplitude, bits)
        self.ok, self.message, self._stop = False, "", False

    def cancel(self):
        self._stop = True

    def run(self):
        try:
            self.ok = export_wav(self.path, *self.args, progress=self.progress.emit, cancelled=lambda: self._stop)
        except Exception as e:
            self.message = str(e)


class Controller(QObject):
    specChanged = Signal()
    stateChanged = Signal()
    volumeChanged = Signal()
    tick = Signal()
    failed = Signal(str)
    userPresetsChanged = Signal()
    exportChanged = Signal()

    def __init__(self, settings: Settings | None = None, null_audio=False):
        super().__init__()
        self.settings = settings or Settings()
        i18n.set_language(self.settings.get("language") or i18n.system_language())
        self.confirm_high = None              # ερώτηση πριν παίξει πρώτη φορά υψηλός τόνος· την ορίζει το παράθυρο
        self.volume_reset = False             # η ένταση γύρισε μόνη της στο αρχικό επίπεδο
        self.preset = None                    # ("cat", id), ("user", όνομα) ή None
        self.auto = False                     # ο τύπος επιλέχθηκε αυτόματα επειδή η συχνότητα δεν ακούγεται
        self._chosen_kind = False
        self.spec = Spec()
        last = self.settings.get("last_spec")
        if isinstance(last, dict):
            self.spec = Spec.from_dict(last)
        else:
            self.preset, self.spec = ("cat", DEFAULT_ID), BY_ID[DEFAULT_ID].spec
        self.volume = START_VOLUME
        m = self.settings.get("timer_minutes", 15)
        self.minutes = min(MAX_MINUTES, max(0, m)) if isinstance(m, int) else 15
        self.synth = Synth(self.spec, self.amplitude)
        self.output = Output(self.synth, null_audio)
        self.listened = 0.0
        self._clock = time.monotonic()
        self._paused_at = None
        self.export = None
        self.export_result = ("", "")         # (είδος: ok / cancelled / error, λεπτομέρεια)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self._poll)

    # -- ήχος ------------------------------------------------------------------
    @property
    def ceiling(self):
        c = self.settings.get("ceiling_db", DEFAULT_CEILING)
        return c if c in CEILINGS else DEFAULT_CEILING

    @property
    def amplitude(self):
        return volume_to_amp(self.volume, min(self.ceiling, self.spec.ceiling()))

    @property
    def level_db(self):
        a = self.amplitude
        return 20 * math.log10(a) if a > 0 else None

    @property
    def state(self):
        if self.synth.gate:
            return "playing"
        return "stopping" if self.output.is_open and not self.synth.idle else "stopped"

    def _allowed(self, spec) -> bool:
        """Την πρώτη φορά, ένας τόνος που μπορεί να μην ακούγεται παίζει μόνο αφού διαβαστεί η προειδοποίηση."""
        if spec.ceiling() == 0 or self.settings.get("high_tone_ok") or self.confirm_high is None:
            return True
        if not self.confirm_high():
            return False
        self.settings.set("high_tone_ok", True)
        return True

    def play(self):
        if not self._allowed(self.spec):
            return
        self.synth.set_spec(self.spec)
        self.synth.set_amplitude(self.amplitude)
        self.synth.set_timer(self.minutes * 60)
        try:
            self.output.start(self.settings.get("device", ""))
        except OutputError as e:
            self.stateChanged.emit()
            self.failed.emit(str(e))
            return
        now = time.monotonic()
        if self._paused_at is not None and now - self._paused_at > BREAK_RESET:
            self.listened = 0.0
        self._clock = now
        self.timer.start()
        self.stateChanged.emit()

    def stop(self):
        if self.synth.gate:
            self.synth.stop()
            self._paused_at = time.monotonic()
            self.stateChanged.emit()

    def toggle(self):
        self.stop() if self.synth.gate else self.play()

    def _poll(self):
        before = getattr(self, "_last_state", None)
        now = time.monotonic()
        if self.synth.gate:
            self.listened += now - self._clock
        self._clock = now
        err = self.output.poll()
        state = self.state
        if not self.output.is_open:
            self.timer.stop()
        if state != before:
            if state != "playing":
                self._paused_at = now
            self._last_state = state
            self.stateChanged.emit()
        self.tick.emit()
        if err:
            self.stateChanged.emit()
            self.failed.emit(err)

    def set_volume(self, percent: int):
        self.volume = int(min(100, max(0, percent)))
        self.volume_reset = False
        self.synth.set_amplitude(self.amplitude)
        self.volumeChanged.emit()

    def set_ceiling(self, db: int):
        self.settings.set("ceiling_db", db)
        self.set_volume(self.volume)

    def set_minutes(self, m: int):
        self.minutes = m
        self.settings.set("timer_minutes", m)
        if self.synth.gate:
            self.synth.set_timer(m * 60)

    def set_device(self, name: str):
        """Η νέα έξοδος ισχύει αμέσως: η παλιά συσκευή κλείνει και η αναπαραγωγή συνεχίζεται στη νέα."""
        self.settings.set("device", name)
        if self.output.is_open:
            playing = self.synth.gate
            remaining = self.synth.remaining
            self.output.close()
            if playing:
                self.play()
                self.synth.set_timer(remaining)
            self.stateChanged.emit()

    # -- επιλογή συχνότητας -------------------------------------------------------
    def _set(self, spec: Spec, preset=None):
        spec = spec.clean()
        # Όποιος ανέβασε την ένταση σε τόνο που δεν άκουγε δεν πρέπει να ακούσει ξαφνικά δυνατά τον επόμενο.
        # Το ίδιο από χαμηλό τόνο, που τα μικρά ηχεία σχεδόν δεν αποδίδουν, σε πιο ψηλό.
        louder = spec.risk() < self.spec.risk() or (self.spec.low() and not spec.low())
        reset = louder and self.volume > START_VOLUME
        self.spec = spec
        self.preset = preset
        if reset:
            self.volume, self.volume_reset = START_VOLUME, True
        self.synth.set_spec(self.spec)
        self.synth.set_amplitude(self.amplitude)
        self.settings.set("last_spec", self.spec.to_dict())
        self.specChanged.emit()

    def load(self, kind: str, key: str):
        spec = BY_ID[key].spec if kind == "cat" else self.user_spec(key)
        if spec is not None and self._may_change(spec):
            self.auto = self._chosen_kind = False
            self._set(spec, (kind, key))

    def _may_change(self, spec) -> bool:
        if self.synth.gate and not self._allowed(spec):
            self.specChanged.emit()           # η διεπαφή δείχνει ξανά αυτό που παίζει
            return False
        return True

    def edit(self, **changes):
        """Αλλαγή από τον χρήστη. Η ρύθμιση παύει να είναι η προεπιλογή από την οποία ξεκίνησε."""
        s, auto, chosen = replace(self.spec, **changes), self.auto, self._chosen_kind
        if "kind" in changes:
            auto, chosen = False, True
        elif "freq" in changes:
            if s.kind == PT and s.freq < AUDIBLE_MIN and not self._chosen_kind:
                s, auto = replace(s, kind=AM, carrier=DEFAULT_CARRIER, depth=1.0), True
            elif auto and s.freq >= AUDIBLE_MIN:
                s, auto = replace(s, kind=PT), False
        if s.clean() == self.spec:
            self.auto, self._chosen_kind = auto, chosen
        elif self._may_change(s.clean()):
            self.auto, self._chosen_kind = auto, chosen
            self._set(s)

    def make_audible(self):
        self.edit(kind=AM, carrier=DEFAULT_CARRIER, depth=1.0)

    @property
    def is_beat(self):
        return self.spec.kind in BEAT_KINDS

    # -- ρυθμίσεις του χρήστη -------------------------------------------------------
    @property
    def user_presets(self) -> list[dict]:
        v = self.settings.get("user_presets", [])
        return [p for p in v if isinstance(p, dict) and isinstance(p.get("name"), str) and p["name"]] \
            if isinstance(v, list) else []

    def user_spec(self, name):
        return next((Spec.from_dict(p.get("spec")) for p in self.user_presets if p["name"] == name), None)

    def save_user(self, name: str) -> bool:
        entry = {"name": name, "spec": self.spec.to_dict()}
        items = self.user_presets
        i = next((i for i, p in enumerate(items) if p["name"] == name), None)
        if i is None:
            items.append(entry)
        else:
            items[i] = entry
        ok = self.settings.set("user_presets", items)
        self.preset = ("user", name)
        self.userPresetsChanged.emit()
        self.specChanged.emit()
        if not ok:
            self.failed.emit(tr("Η ρύθμιση δεν αποθηκεύτηκε στον δίσκο: ", "The setting was not saved to disk: ")
                             + self.settings.error)
        return ok

    def delete_user(self, name: str):
        self.settings.set("user_presets", [p for p in self.user_presets if p["name"] != name])
        if self.preset == ("user", name):
            self.preset = None
            self.specChanged.emit()
        self.userPresetsChanged.emit()

    # -- εξαγωγή ------------------------------------------------------------------
    def start_export(self, path, minutes, level_db, bits):
        if self.export:
            return
        self.export_result = ("", "")
        self.export_progress = 0.0
        level_db = min(level_db, self.spec.ceiling())
        self.export = ExportJob(path, self.spec, minutes * 60, 10 ** (level_db / 20), bits, self)
        self.export.progress.connect(self._export_progress)
        self.export.finished.connect(self._export_done)
        self.export.start()
        self.exportChanged.emit()

    def _export_progress(self, f):
        self.export_progress = f
        self.exportChanged.emit()

    def _export_done(self):
        job, self.export = self.export, None
        if job is None:
            return
        self.export_result = ("ok", job.path) if job.ok else ("error", job.message) if job.message else \
            ("cancelled", "")
        job.deleteLater()
        self.exportChanged.emit()

    def shutdown(self):
        if self.export:
            self.export.cancel()
            self.export.wait(10_000)
        if self.output.is_open:
            self.synth.stop(0.15)
            time.sleep(0.4)
            self.output.close()
        self.timer.stop()
