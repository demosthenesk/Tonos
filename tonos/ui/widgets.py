"""Επαναχρησιμοποιήσιμα στοιχεία. Προσαρμογή από το Linux Defender (GPL-2.0)."""
import re

import numpy as np
from tonos.qt import (QAbstractSpinBox, QColor, QComboBox, QDoubleSpinBox, QFrame, QHBoxLayout, QLabel, QPainter,
                      QPen, QPointF, QPushButton, QRect, QSizePolicy, QSlider, QSpinBox, QStyle,
                      QStyleOptionSpinBox, QVBoxLayout, QValidator, QWidget, Qt)

from tonos.i18n import num, parse_number
from tonos.synth import AM, BB, MB, NOISE_KINDS, PN, PT
from tonos.ui.icons import svg_icon, svg_pixmap


class _NoWheel:
    """Η ροδέλα κυλά τη σελίδα και δεν αλλάζει κατά λάθος ένταση ή συχνότητα."""

    def wheelEvent(self, e):
        e.ignore()


class Combo(_NoWheel, QComboBox):
    pass


class Slider(_NoWheel, QSlider):
    def __init__(self, lo, hi, value=0):
        super().__init__(Qt.Horizontal)
        self.setRange(lo, hi)
        self.setValue(value)
        self.setPageStep(5)
        self.setMinimumHeight(24)


class IntSpin(_NoWheel, QSpinBox):
    pass


class NumberSpin(_NoWheel, QDoubleSpinBox):
    """Πεδίο συχνότητας. Δέχεται και κόμμα και τελεία, σε κάθε γλώσσα. Εφαρμόζεται με Enter ή έξοδο από το πεδίο,
    ώστε πληκτρολογώντας «100» να μην περνά ο ήχος από το 1 και το 10."""

    def __init__(self, lo, hi, value, suffix=" Hz"):
        super().__init__()
        self.setDecimals(3)
        self.setRange(lo, hi)
        self.setSuffix(suffix)
        self.setKeyboardTracking(False)
        self.setValue(value)

    def _strip(self, text):
        s = self.suffix()
        return text[:-len(s)] if s and text.endswith(s) else text

    def textFromValue(self, v):
        return num(v)

    def valueFromText(self, text):
        t = self._strip(text).strip()
        # «12.500» ή «1,000»: διαχωριστικό χιλιάδων. Κανείς δεν γράφει έτσι το 12,5, ούτε το ίδιο το πεδίο.
        if re.match(r"[1-9]\d?[.,]\d\d0$", t) and int(re.sub(r"\D", "", t)) <= self.maximum():
            return float(re.sub(r"\D", "", t))
        try:
            return parse_number(t)
        except ValueError:
            return self.value()

    def validate(self, text, pos):
        t = self._strip(text).strip()
        if not t or t in (",", "."):
            return QValidator.Intermediate, text, pos
        try:
            parse_number(t)
        except ValueError:
            return QValidator.Invalid, text, pos
        return QValidator.Acceptable, text, pos     # τιμές εκτός ορίων πηγαίνουν στο πλησιέστερο όριο

    def stepBy(self, steps):
        v = self.value()
        step = 0.1 if v + steps * 0.1 < 20 else 1 if v + steps < 1000 else 10 if v + steps * 10 < 10_000 else 100
        self.setValue(round(v + steps * step, 3))
        self.selectAll()


class Scope(QWidget):
    """Σχηματική κυματομορφή της ρύθμισης: τι φτάνει στο αριστερό και τι στο δεξί αυτί."""

    def __init__(self, left, right, line):
        super().__init__()
        self._colors = QColor(left), QColor(right), QColor(line)
        self._spec = None
        self.setMinimumSize(200, 96)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_spec(self, spec):
        self._spec = spec
        self.update()

    def _signals(self, n):
        s = self._spec
        low, high = s.tones()
        if s.kind in NOISE_KINDS:
            x = np.random.default_rng(4).normal(size=n // 4)
            if s.kind == PN:
                f = np.maximum(np.fft.rfftfreq(x.size), 1 / x.size)
                x = np.fft.irfft(np.fft.rfft(x) / np.sqrt(f), x.size)
            return [np.repeat(x / np.abs(x).max(), 4)]
        # Σταθερός αριθμός κύκλων φορέα: με τις πραγματικές αναλογίες (250 Hz προς 0,25 Hz) θα φαινόταν μόνο μια μπάντα.
        t = np.linspace(0, 1, n)
        if s.kind == PT:
            return [np.sin(2 * np.pi * 4 * t)]
        if s.kind == AM:
            return [np.sin(2 * np.pi * 36 * t) * (1 - s.depth * (0.5 + 0.5 * np.cos(2 * np.pi * 2 * t)))]
        if s.kind == MB:
            return [0.5 * (np.sin(2 * np.pi * 36 * t) + np.sin(2 * np.pi * 38 * t))]
        return [np.sin(2 * np.pi * 9 * t), np.sin(2 * np.pi * 10 * t)]

    def paintEvent(self, _):
        if self._spec is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        sig = self._signals(max(8, w * 2))
        rows = 2 if self._spec.kind == BB else 1
        rh = h / rows
        for i, x in enumerate(sig):
            mid = rh * (i + 0.5)
            p.setPen(QPen(self._colors[2], 1))
            p.drawLine(0, int(mid), w, int(mid))
            p.setPen(QPen(self._colors[i], 1.8))
            step = w / (x.size - 1)
            pts = [(k * step, mid - v * (rh / 2 - 4)) for k, v in enumerate(x)]
            for a, b in zip(pts, pts[1:]):
                p.drawLine(QPointF(*a), QPointF(*b))
        p.end()


def label(text="", obj=None, wrap=False, muted=False):
    l = QLabel(text)
    if obj:
        l.setObjectName(obj)
    if muted:
        l.setProperty("muted", True)
    l.setWordWrap(wrap)
    l.setTextInteractionFlags(Qt.TextSelectableByMouse if wrap else Qt.NoTextInteraction)
    return l


def card(obj="Card", margins=18, spacing=10, layout="v"):
    f = QFrame()
    f.setObjectName(obj)
    lay = QVBoxLayout(f) if layout == "v" else QHBoxLayout(f)
    lay.setContentsMargins(margins, margins, margins, margins)
    lay.setSpacing(spacing)
    return f, lay


def sep():
    f = QFrame()
    f.setObjectName("Sep")
    return f


def button(text, kind=None, icon=None, color="#c9d1d9", on_click=None):
    b = QPushButton(" " + text if icon else text)
    if kind:
        b.setObjectName(kind)
    if icon:
        b.setIcon(svg_icon(icon, color))
    b.setCursor(Qt.PointingHandCursor)
    if on_click:
        # QPushButton.clicked passes a "checked" bool; never forward it, so handlers with default
        # arguments (lambda k=kind: …) keep their defaults.
        b.clicked.connect(lambda _checked=False: on_click())
    return b


class IconLabel(QLabel):
    def __init__(self, name, color, size=28):
        super().__init__()
        self.setPixmap(svg_pixmap(name, color, size))
        self.setFixedSize(size + 4, size + 4)
        self.setAlignment(Qt.AlignCenter)

    def set_icon(self, name, color, size=28):
        self.setPixmap(svg_pixmap(name, color, size))


def fit_field(sb):
    """Give a number/time field enough width for its longest value (maximum, minimum, special text, suffix),
    next to its up/down buttons, so no digit is ever hidden. Returns the field."""
    from tonos.ui.style import SPIN_BUTTON_W
    texts = [sb.prefix() + sb.textFromValue(v) + sb.suffix() for v in (sb.minimum(), sb.maximum(), sb.value())]
    if isinstance(sb, NumberSpin):
        texts.append("88888,888" + sb.suffix())
    if sb.specialValueText():
        texts.append(sb.specialValueText())
    sb.ensurePolished()
    fm = sb.fontMetrics()
    text_w = max(fm.horizontalAdvance(t) for t in texts)
    # space the style takes around the text (padding, border, up/down buttons), measured on a sample width
    opt = QStyleOptionSpinBox()
    sb.initStyleOption(opt)
    opt.rect = QRect(0, 0, 400, max(24, sb.sizeHint().height()))
    edit = sb.style().subControlRect(QStyle.CC_SpinBox, opt, QStyle.SC_SpinBoxEditField, sb)
    overhead = 400 - edit.width() if 0 < edit.width() < 400 else 8 + SPIN_BUTTON_W + 2 + 8
    need = text_w + overhead + 4 + 10          # + line-edit margins + room for the caret
    base = sb.property("ld_base_min")
    if base is None:                          # the width the page asked for; fitting only ever adds to it
        base = sb.minimumWidth()
        sb.setProperty("ld_base_min", base)
    sb.setMinimumWidth(max(int(base), need))
    # same height as the line edits and drop-downs next to it (text + 5px padding top/bottom + border)
    sb.setMinimumHeight(max(sb.minimumHeight(), fm.height() + 2 * 5 + 2 + 2))
    return sb


class SettingRow(QWidget):
    """Title + description on the left, a control on the right."""

    def __init__(self, title, desc, control):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 8, 0, 8)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(label(title, wrap=True))
        if desc:
            d = label(desc, wrap=True, muted=True)
            d.setTextInteractionFlags(Qt.NoTextInteraction)
            col.addWidget(d)
        lay.addLayout(col, 1)
        lay.addSpacing(16)
        if isinstance(control, QAbstractSpinBox):
            fit_field(control)
        lay.addWidget(control, 0, Qt.AlignVCenter | Qt.AlignRight)
        self.control = control
