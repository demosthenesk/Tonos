"""Έξοδος ήχου (miniaudio) και εξαγωγή WAV.

Η miniaudio είναι ενσωματωμένη στο πακέτο της Python και φορτώνει μόνη της ό,τι έχει το σύστημα
(WASAPI στα Windows, PulseAudio/PipeWire ή ALSA στο Linux). Ο χρήστης δεν εγκαθιστά τίποτε.
"""
from __future__ import annotations

import atexit
import os
import time
import traceback
import wave

import miniaudio
import numpy as np

from tonos import APP_NAME
from tonos.i18n import tr
from tonos.synth import SAMPLE_RATE, Spec, Synth


class OutputError(Exception):
    pass


def list_devices() -> list[str]:
    try:
        d = miniaudio.Devices()
        return [] if d.backend.lower() == "null" else [i["name"] for i in d.get_playbacks()]
    except Exception:
        return []


def native_rate(dev) -> int:
    """Ο ρυθμός στον οποίο δουλεύει η ίδια η συσκευή, ή ο συνηθισμένος αν δεν είναι γνωστός."""
    try:
        rate = int(dev._device.playback.internalSampleRate)
    except (AttributeError, TypeError, ValueError):
        return SAMPLE_RATE
    return rate if 8000 <= rate <= 384_000 else SAMPLE_RATE


class Output:
    """Συνδέει ένα Synth με την κάρτα ήχου. Με null=True δεν ακούγεται τίποτε (δοκιμές)."""

    PERIOD_MS, PERIODS = 60, 6     # 0,36 s: περιθώριο όταν η διεπαφή απασχολεί την Python
    DRAIN = 0.7               # s αναμονή μετά τη σιωπή, ώστε να αδειάσει ο buffer πριν κλείσει η συσκευή
    STALL = 3.0               # s χωρίς κλήση από τον οδηγό = χαμένη συσκευή

    def __init__(self, synth: Synth, null: bool = False):
        self.synth = synth
        self.null = null or os.environ.get("TONOS_NULL_AUDIO") == "1"
        self._dev = None
        self._beat = 0.0
        self._idle_since = None
        self._failed = ""
        # Αν η Python τερματίσει με ανοιχτή συσκευή, το νήμα του ήχου την περιμένει για πάντα και η διεργασία κολλά.
        atexit.register(self.close)

    @property
    def is_open(self):
        return self._dev is not None

    def start(self, device_name: str = ""):
        if self._dev is None:
            self._open(device_name)
        self._idle_since = None
        self.synth.start()

    def _open(self, device_name):
        self._failed = ""
        dev = None
        try:
            backends = [miniaudio.Backend.NULL] if self.null else None
            dev_id = None
            if device_name and not self.null:
                listing = miniaudio.Devices()
                dev_id = next((i["id"] for i in listing.get_playbacks() if i["name"] == device_name), None)
                if dev_id is None:
                    raise OutputError(tr(f"Η συσκευή «{device_name}» δεν είναι συνδεδεμένη. Επιλέξτε άλλη έξοδο στις "
                                         "Ρυθμίσεις.",
                                         f"The device “{device_name}” is not connected. Choose another output in "
                                         "Settings."))
            dev = self._device(SAMPLE_RATE, dev_id, backends)
            rate = native_rate(dev)
            if rate != SAMPLE_RATE:
                # Η μετατροπή ρυθμού της miniaudio αφήνει ακουστά είδωλα στους υψηλούς τόνους (στα 44,1 kHz ένας τόνος
                # 16 kHz βγάζει και 12,1 kHz στα −15 dB). Ο ήχος συντίθεται κατευθείαν στον ρυθμό της συσκευής.
                dev.close()
                dev = None
                dev = self._device(rate, dev_id, backends)
            self.synth.set_rate(rate)
            if dev.backend.lower() == "null" and not self.null:
                raise OutputError(tr("Δεν βρέθηκε καμία έξοδος ήχου στον υπολογιστή.",
                                     "No audio output was found on this computer."))
            gen = self._stream()
            next(gen)
            self._beat = time.monotonic()
            dev.start(gen)
        except Exception as e:
            if dev is not None:
                dev.close()
            if isinstance(e, OutputError):
                raise
            raise OutputError(tr(f"Η έξοδος ήχου δεν άνοιξε: {e}", f"The audio output could not be opened: {e}")) from e
        self._dev = dev

    def _device(self, rate, dev_id, backends):
        return miniaudio.PlaybackDevice(output_format=miniaudio.SampleFormat.FLOAT32, nchannels=2, sample_rate=rate,
                                        buffersize_msec=self.PERIOD_MS, device_id=dev_id,
                                        callback_periods=self.PERIODS, backends=backends, app_name=APP_NAME)

    def _stream(self):
        out = b""
        while True:
            n = yield out
            self._beat = time.monotonic()
            try:
                out = self.synth.render(n).tobytes()
            except Exception:
                self._failed = traceback.format_exc()
                out = b"\0" * (n * 8)

    def poll(self) -> str:
        """Καλείται περιοδικά από τη διεπαφή. Κλείνει τη συσκευή μετά τη λήξη. Επιστρέφει μήνυμα σφάλματος ή ''."""
        if self._dev is None:
            return ""
        now = time.monotonic()
        if self._failed or now - self._beat > self.STALL:
            msg = tr("Σφάλμα στη σύνθεση ήχου.", "Audio synthesis error.") if self._failed else \
                tr("Η έξοδος ήχου σταμάτησε να ανταποκρίνεται.", "The audio output stopped responding.")
            self.close()
            return msg
        if self.synth.idle:
            self._idle_since = self._idle_since or now
            if now - self._idle_since > self.DRAIN:
                self.close()
        else:
            self._idle_since = None
        return ""

    def close(self):
        dev, self._dev = self._dev, None
        if dev is not None:
            dev.close()
        # Χωρίς συσκευή κανείς δεν προχωρά την περιβάλλουσα: την κλείνουμε εδώ.
        self.synth.stop(0)
        self.synth.render(1)


def export_wav(path: str, spec: Spec, seconds: float, amplitude: float, bits: int = 24, sample_rate: int = SAMPLE_RATE,
               progress=None, cancelled=None) -> bool:
    """Γράφει στερεοφωνικό PCM. Το αρχείο εμφανίζεται στη θέση του μόνο αν ολοκληρωθεί. False αν ακυρώθηκε."""
    if bits not in (16, 24):
        raise ValueError("bits must be 16 or 24")
    total = int(round(seconds * sample_rate))
    fade = min(1.5, seconds / 4)
    syn = Synth(spec, amplitude, sample_rate, fade_in=fade, fade_out=fade)
    syn.start()
    tmp = f"{path}.part"
    rng = np.random.default_rng()
    try:
        with open(tmp, "wb") as f, wave.open(f, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(bits // 8)
            w.setframerate(sample_rate)
            w.setnframes(total)
            done, stop_at = 0, total - int(fade * sample_rate)
            while done < total:
                if cancelled and cancelled():
                    break
                n = min(48_000, (stop_at if done < stop_at else total) - done)
                if done >= stop_at:
                    syn.stop(fade)
                x = syn.render(n).astype(np.float64)
                if bits == 16:
                    # Τριγωνικό dither: χωρίς αυτό οι χαμηλές στάθμες αποκτούν αρμονική παραμόρφωση κβάντισης.
                    x = x * 32767 + rng.random(x.shape) - rng.random(x.shape)
                    data = np.rint(x).clip(-32768, 32767).astype("<i2").tobytes()
                else:
                    i = np.rint(x * 8388607).clip(-8388608, 8388607).astype("<i4")
                    data = i.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
                w.writeframesraw(data)
                done += n
                if progress:
                    progress(done / total)
        if done < total:
            os.remove(tmp)
            return False
        os.replace(tmp, path)
        return True
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
