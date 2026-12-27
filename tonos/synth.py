"""Μηχανή σύνθεσης ήχου. Καθαρό numpy: δεν γνωρίζει ούτε Qt ούτε κάρτα ήχου.

Κάθε τύπος ήχου είναι ένα «σχήμα» με τιμές στο [-1, 1]. Η έξοδος είναι ο σταθμισμένος μέσος των σχημάτων και τα
βάρη αθροίζουν πάντα στο 1, άρα το μείγμα δεν μπορεί να ξεπεράσει το 1 ούτε κατά τη διάρκεια μιας αλλαγής.
Οι ταλαντωτές κρατούν τη φάση τους από μπλοκ σε μπλοκ και οι συχνότητες, τα βάρη και η ένταση αλλάζουν βαθμιαία,
οπότε καμία αλλαγή ρύθμισης δεν δημιουργεί ασυνέχεια («κλικ»).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, fields, replace

import numpy as np

SAMPLE_RATE = 48_000
FREQ_MIN, FREQ_MAX = 0.1, 22_000.0
RATE_MAX = 1000.0             # ρυθμός διακροτήματος ή διαμόρφωσης: πιο πάνω δεν ακούγεται ως ρυθμός
CARRIER_MIN, CARRIER_MAX = 20.0, 1000.0
LOW_TONE = 150.0               # κάτω από εδώ τα μικρά ηχεία σχεδόν δεν αποδίδουν
AUDIBLE_MIN = 20.0            # συμβατικό κάτω όριο ακοής για καθαρό τόνο
DEFAULT_CARRIER = 250.0
HIGH_TONE = 8000.0            # από εδώ και πάνω πολλοί δεν ακούν τον τόνο, ενώ αυτός παίζει
VERY_HIGH_TONE = 16_000.0
HIGH_CEILING, VERY_HIGH_CEILING = -18.0, -30.0      # dBFS, ανώτατη στάθμη που δεν ξεπερνά καμία ρύθμιση

PT, BB, MB, AM, WN, PN = "PT", "BB", "MB", "AM", "WN", "PN"
KINDS = (PT, BB, MB, AM, WN, PN)
BEAT_KINDS = (BB, MB, AM)     # η «συχνότητα» είναι ρυθμός πάνω σε ακουστό φορέα
NOISE_KINDS = (WN, PN)

PARAM_GLIDE = 0.08            # s, ομαλή μετάβαση συχνοτήτων, βαρών και έντασης
FADE_IN, FADE_OUT, TIMER_FADE = 1.5, 1.0, 5.0


def _clamp(v, lo, hi, default):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return min(hi, max(lo, v)) if math.isfinite(v) else default


@dataclass(frozen=True)
class Spec:
    """Τι ακούγεται. Αμετάβλητο, ώστε να περνά με ασφάλεια από τη διεπαφή στο νήμα του ήχου."""
    kind: str = PT
    freq: float = 440.0       # τόνος (PT) ή ρυθμός διακροτήματος/διαμόρφωσης
    carrier: float = DEFAULT_CARRIER
    centered: bool = False    # True: φορέας ± ρυθμός/2, False: φορέας και φορέας + ρυθμός
    depth: float = 1.0        # βάθος διαμόρφωσης πλάτους
    noise: str = "none"       # θόρυβος φόντου: none, white, pink
    noise_level: float = 0.3  # μερίδιο του θορύβου στο μείγμα

    def clean(self) -> "Spec":
        """Έγκυρο αντίγραφο, ό,τι κι αν περιέχει το αρχείο ρυθμίσεων."""
        return Spec(
            kind=self.kind if self.kind in KINDS else PT,
            freq=_clamp(self.freq, FREQ_MIN, RATE_MAX if self.kind in BEAT_KINDS else FREQ_MAX, 440.0),
            carrier=_clamp(self.carrier, CARRIER_MIN, CARRIER_MAX, DEFAULT_CARRIER),
            centered=bool(self.centered),
            depth=_clamp(self.depth, 0.05, 1.0, 1.0),
            noise=self.noise if self.noise in ("none", "white", "pink") else "none",
            noise_level=_clamp(self.noise_level, 0.0, 0.9, 0.3),
        )

    def tones(self) -> tuple[float, float]:
        """(χαμηλός, υψηλός) τόνος που παράγεται πραγματικά, σε Hz.

        BB: αριστερό και δεξί αυτί. MB: τα δύο συστατικά. AM: ο φορέας (δύο φορές). PT: ο τόνος (δύο φορές).
        """
        if self.kind == PT:
            return self.freq, self.freq
        if self.kind == AM:
            # Με ρυθμό πάνω από τον μισό φορέα η περιβάλλουσα παύει να έχει νόημα: ο φορέας ανεβαίνει.
            c = max(self.carrier, 2 * self.freq)
            return c, c
        if self.kind in (BB, MB):
            low = self.carrier - self.freq / 2 if self.centered else self.carrier
            low = max(low, CARRIER_MIN)
            return low, low + self.freq
        return self.carrier, self.carrier

    def highest(self) -> float:
        """Η υψηλότερη συχνότητα του σήματος, μαζί με την άνω πλευρική ζώνη της διαμόρφωσης. 0 για σκέτο θόρυβο."""
        if self.kind in NOISE_KINDS:
            return 0.0
        return self.tones()[1] + (self.freq if self.kind == AM else 0.0)

    def risk(self) -> int:
        """Πόσο εύκολα παίζει δυνατά χωρίς να ακούγεται: 0 καθόλου, 1 από 8 kHz, 2 από 16 kHz ή κάτω από 20 Hz."""
        if self.kind != PT:
            return 0
        return 2 if self.freq >= VERY_HIGH_TONE or self.freq < AUDIBLE_MIN else int(self.freq >= HIGH_TONE)

    def low(self) -> bool:
        """Ό,τι ακούγεται είναι κάτω από τα 150 Hz. Κρίνει ο τόνος που παίζει, όχι ο ρυθμός."""
        return self.kind not in NOISE_KINDS and self.tones()[1] < LOW_TONE

    def headphones(self) -> int:
        """Ακουστικά: 2 απαραίτητα (διωτικό), 1 συνιστώνται (χαμηλός τόνος), 0 χωρίς επισήμανση."""
        if self.kind == BB:
            return 2
        return int(self.low() and self.tones()[1] >= AUDIBLE_MIN)

    def ceiling(self) -> float:
        """Ανώτατη στάθμη σε dBFS για αυτόν τον ήχο."""
        if self.kind != PT or self.freq < HIGH_TONE:
            return 0.0
        return HIGH_CEILING if self.freq < VERY_HIGH_TONE else VERY_HIGH_CEILING

    def weights(self) -> np.ndarray:
        w = np.zeros(6)
        if self.kind in NOISE_KINDS:
            w[KINDS.index(self.kind)] = 1.0
            return w
        m = self.noise_level if self.noise != "none" else 0.0
        w[KINDS.index(self.kind)] = 1.0 - m
        if m:
            w[KINDS.index(WN if self.noise == "white" else PN)] = m
        return w

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d) -> "Spec":
        names = {f.name for f in fields(Spec)}
        try:
            return replace(Spec(), **{k: v for k, v in dict(d).items() if k in names}).clean()
        except (TypeError, ValueError):
            return Spec()


class _Glide:
    """Διάνυσμα παραμέτρων που πηγαίνει στον στόχο του με καμπύλη smoothstep."""

    def __init__(self, value, n):
        self.start = self.target = np.atleast_1d(np.asarray(value, float))
        self.n, self.pos = max(1, int(n)), max(1, int(n))

    @property
    def settled(self):
        return self.pos >= self.n

    def value(self):
        s = self.pos / self.n
        return self.start + (self.target - self.start) * (s * s * (3 - 2 * s))

    def to(self, target):
        target = np.atleast_1d(np.asarray(target, float))
        if np.array_equal(target, self.target):
            return
        self.start, self.target, self.pos = self.value(), target, 0

    def jump(self, target):
        self.start = self.target = np.atleast_1d(np.asarray(target, float))
        self.pos = self.n

    def block(self, n):
        """Πίνακας (παράμετροι, n)."""
        if self.settled:
            return np.repeat(self.target[:, None], n, axis=1)
        s = np.minimum(self.pos + np.arange(1, n + 1), self.n) / self.n
        self.pos = min(self.n, self.pos + n)
        return self.start[:, None] + (self.target - self.start)[:, None] * (s * s * (3 - 2 * s))


_pink_cache: dict[int, np.ndarray] = {}


def _pink_table(sr: int) -> np.ndarray:
    """Ροζ θόρυβος (ισχύς 1/f, 20 Hz και πάνω) περίπου 44 s, κατασκευασμένος στο πεδίο της συχνότητας.

    Ο αντίστροφος FFT είναι περιοδικός, άρα το τέλος του πίνακα ενώνεται με την αρχή του χωρίς ραφή."""
    if sr not in _pink_cache:
        n = 1 << 21
        rng = np.random.default_rng(20261226)
        f = np.fft.rfftfreq(n, 1 / sr)
        mag = np.zeros_like(f)
        band = f >= 20
        mag[band] = 1 / np.sqrt(f[band])
        phase = 2 * np.pi * rng.random(f.size)
        # Όχι np.exp(1j * phase): το Wine 9 δεν έχει την cexp, και εκεί ελέγχεται το .exe.
        x = np.fft.irfft(mag * (np.cos(phase) + 1j * np.sin(phase)), n)
        _pink_cache[sr] = (x / np.abs(x).max()).astype(np.float32)
    return _pink_cache[sr]


class Synth:
    """Παράγει στερεοφωνικά μπλοκ float32 (n, 2). Η render() καλείται από ένα μόνο νήμα.

    Οι set_* μπορούν να κληθούν από άλλο νήμα: απλώς αντικαθιστούν μία αναφορά, που διαβάζεται στην αρχή του μπλοκ.
    """

    def __init__(self, spec: Spec = Spec(), amplitude: float = 0.01, sample_rate: int = SAMPLE_RATE,
                 fade_in: float = FADE_IN, fade_out: float = FADE_OUT, seed=None):
        self._spec = spec.clean()
        self._applied = self._spec
        self._amp = float(amplitude)
        self._setup(sample_rate)
        self._phase = np.zeros(3)             # χαμηλός τόνος, υψηλός τόνος, διαμόρφωση
        self._gate = False
        self._env = 0.0                       # θέση της περιβάλλουσας, 0..1
        self.fade_in, self.fade_out = fade_in, fade_out
        self._out_fade = fade_out
        self._remaining = None                # δείγματα ως το τέλος του χρονοδιακόπτη
        self._timer_request = None
        self.timer_finished = False
        self._rng = np.random.default_rng(seed)
        self._pink_pos = int(self._rng.integers(self._pink.size))
        self.level = 0.0                      # κορυφή τελευταίου μπλοκ
        self.played = 0                       # δείγματα με ανοιχτή έξοδο, συνολικά

    def _setup(self, sample_rate):
        self.sr = sample_rate
        s, g = self._spec, PARAM_GLIDE * sample_rate
        self._freqs = _Glide([s.tones()[0], s.tones()[1], s.freq], g)
        self._weights = _Glide(self._weight_vector(s), g)
        self._depth = _Glide(s.depth, g)
        self._volume = _Glide(self._amp, g)
        self._pink = _pink_table(sample_rate)

    def set_rate(self, sample_rate: int):
        """Ρυθμός δειγματοληψίας της συσκευής. Μόνο με κλειστή έξοδο: κανένα νήμα δεν καλεί τότε τη render()."""
        if sample_rate != self.sr:
            self._setup(sample_rate)

    def _fits(self, s: Spec):
        # Πάνω από το μισό του ρυθμού δειγματοληψίας θα ακουγόταν άλλος, χαμηλότερος τόνος (αναδίπλωση).
        return s.highest() < 0.499 * self.sr

    @property
    def too_high(self):
        """Η έξοδος δεν μπορεί να αποδώσει τον τόνο: μένει σιωπηλός αντί να ακουστεί λάθος."""
        return not self._fits(self._spec)

    def _weight_vector(self, s: Spec):
        w = s.weights()
        if not self._fits(s):
            w[:4] = 0
        return w

    # -- έλεγχος (οποιοδήποτε νήμα) ------------------------------------------
    def _freq_vector(self, s: Spec):
        if not self._fits(s):
            return self._freqs.target
        low, high = s.tones()
        return [low, high, s.freq]

    def set_spec(self, spec: Spec):
        self._spec = spec.clean()

    def set_amplitude(self, amp: float):
        self._amp = min(1.0, max(0.0, float(amp)))

    def set_timer(self, seconds):
        """Διάρκεια από τώρα μέχρι την πλήρη σιωπή, ή None για συνεχή αναπαραγωγή."""
        self._timer_request = (None if not seconds else float(seconds),)

    def start(self):
        self.timer_finished = False
        self._gate = True

    def stop(self, fade=None):
        self._out_fade = self.fade_out if fade is None else fade
        self._gate = False

    @property
    def idle(self):
        """Η έξοδος έχει κλείσει εντελώς."""
        return not self._gate and self._env <= 0

    @property
    def gate(self):
        return self._gate

    @property
    def remaining(self):
        r = self._remaining
        return None if r is None else r / self.sr

    # -- νήμα ήχου ---------------------------------------------------------------
    def render(self, n: int) -> np.ndarray:
        if n > 8192:
            return np.concatenate([self.render(min(8192, n - i)) for i in range(0, n, 8192)])
        req, self._timer_request = self._timer_request, None
        if req is not None:
            self._remaining = None if req[0] is None else int(req[0] * self.sr)
        spec, amp = self._spec, self._amp
        if self.idle:
            # Σε σιωπή οι νέες τιμές εφαρμόζονται αμέσως, χωρίς ολίσθηση στην επόμενη έναρξη.
            self._applied = spec
            self._freqs.jump(self._freq_vector(spec))
            self._weights.jump(self._weight_vector(spec))
            self._depth.jump(spec.depth)
            self._volume.jump(amp)
            self._phase[:] = 0
            self.level = 0.0
            return np.zeros((n, 2), np.float32)
        if spec is not self._applied:
            self._applied = spec
            self._freqs.to(self._freq_vector(spec))
            self._weights.to(self._weight_vector(spec))
            self._depth.to(spec.depth)
        self._volume.to(amp)

        sig = self._mix(n)
        sig *= self._volume.block(n) * self._envelope(n)
        self.level = float(np.abs(sig).max())
        self.played += n
        return np.ascontiguousarray(sig.T, np.float32)

    def _mix(self, n):
        w = self._weights.block(n)
        active = w.any(axis=1)
        out = np.zeros((2, n))
        # Οι φάσεις προχωρούν πάντα, ακόμη κι όταν ένα σχήμα έχει μηδενικό βάρος.
        ph = self._phase[:, None] + np.cumsum(self._freqs.block(n), axis=1) * (2 * np.pi / self.sr)
        self._phase = ph[:, -1] % (2 * np.pi)
        depth = self._depth.block(n)[0]
        if active[:4].any():
            low = np.sin(ph[0])
            if active[0]:
                out += w[0] * low
            if active[1] or active[2]:
                high = np.sin(ph[1])
                out[0] += w[1] * low
                out[1] += w[1] * high
                out += w[2] * 0.5 * (low + high)
            if active[3]:
                out += w[3] * low * (1 - depth * (0.5 + 0.5 * np.cos(ph[2])))
        if active[4]:
            out += w[4] * self._rng.uniform(-1, 1, n)
        if active[5]:
            idx = (self._pink_pos + np.arange(n)) % self._pink.size
            self._pink_pos = (self._pink_pos + n) % self._pink.size
            out += w[5] * self._pink[idx]
        return out

    def _envelope(self, n):
        """sin² περιβάλλουσα έναρξης και λήξης, με τον χρονοδιακόπτη ακριβή στο δείγμα."""
        if self._gate and self._remaining is not None:
            fade = min(int(TIMER_FADE * self.sr), max(1, self._remaining)) if self._env >= 1 else \
                int(self.fade_out * self.sr)
            until = self._remaining - fade
            self._remaining = max(0, self._remaining - n)
            if until < n:
                k = max(0, until)
                head = self._ramp(k, True)
                self._out_fade = fade / self.sr
                self._gate = False
                self.timer_finished = True
                return np.concatenate([head, self._ramp(n - k, False)])
        elif not self._gate and self._remaining is not None:
            self._remaining = max(0, self._remaining - n)
        return self._ramp(n, self._gate)

    def _ramp(self, n, up):
        if n <= 0:
            return np.zeros(0)
        if up and self._env >= 1:
            return np.ones(n)
        step = 1 / max(1, (self.fade_in if up else self._out_fade) * self.sr)
        pos = np.clip(self._env + (step if up else -step) * np.arange(1, n + 1), 0, 1)
        self._env = float(pos[-1])
        if self._env < 1e-9:
            self._env = 0.0
        return np.sin(np.pi / 2 * pos) ** 2


def db_to_amp(db: float) -> float:
    return 10 ** (db / 20)


def volume_to_amp(percent: float, ceiling_db: float) -> float:
    """Τετραγωνική καμπύλη: λεπτότερος έλεγχος στις χαμηλές στάθμες."""
    v = min(100.0, max(0.0, percent)) / 100
    return db_to_amp(ceiling_db) * v * v
