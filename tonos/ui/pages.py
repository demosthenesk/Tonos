"""Οι σελίδες της εφαρμογής.

Οι σελίδες δεν συνδέονται οι ίδιες στα σήματα του Controller: το κύριο παράθυρο καλεί sync() και tick(). Έτσι
μπορούν να ξαναχτιστούν σε αλλαγή γλώσσας ή θέματος, χωρίς να επηρεάζεται ο ήχος.
"""
import os
import re
import unicodedata
from pathlib import Path

from tonos.qt import (QDesktopServices, QDialog, QDoubleSpinBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
                      QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QProgressBar, QScrollArea,
                      QSignalBlocker, QSize, QSizePolicy, QStandardPaths, QTimer, QUrl, QVBoxLayout, QWidget, Qt,
                      Signal)

from tonos import APP_NAME, VERSION, i18n
from tonos.controller import CEILINGS, LONG_LISTEN, LOUD_VOLUME, MAX_MINUTES, can_save
from tonos.evidence import COMBINED, COMBINED_INTRO, GRADE_INFO, INTRO, USES_INFO, grade_counts
from tonos.i18n import hz, tr
from tonos.output import list_devices
from tonos.presets import BY_ID, GRADES, SOURCES, SOURCES_NOTE, USE_NAMES, USES, Preset, all_entries, uses_of
from tonos.synth import (AM, AUDIBLE_MIN, BB, CARRIER_MAX, CARRIER_MIN, FREQ_MAX, FREQ_MIN, KINDS, MB, NOISE_KINDS, PN,
                         PT, RATE_MAX, WN, Spec)
from tonos.texts import (advice, describe, headline, headphone_note, kind_help, kind_name, out_of_reach,
                         safety_points, use_line, uses_note)
from tonos.ui.icons import app_pixmap, svg_icon
from tonos.ui.style import color
from tonos.ui.widgets import (Combo, IconLabel, IntSpin, NumberSpin, Scope, SettingRow, Slider, button, card, fit_field,
                              label, sep)

BANDS = ((0, 20), (20, 1000), (1000, 8000), (8000, 16_000), (16_000, 1e9))      # φίλτρο του καταλόγου
KIND_ICON = {PT: "wave", BB: "headphones", MB: "volume", AM: "volume", WN: "quick", PN: "quick"}


def fmt_clock(seconds) -> str:
    s = max(0, int(round(seconds)))
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def plain(text: str) -> str:
    """Πεζά χωρίς τόνους, με τελεία στα δεκαδικά, για αναζήτηση."""
    t = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in t if not unicodedata.combining(c)).replace(",", ".").replace("ς", "σ")


def ask(parent, text, yes, no=None, danger=False):
    """Ερώτηση με κουμπιά στη γλώσσα της εφαρμογής, όχι του συστήματος. None: το πρόγραμμα έκλεισε χωρίς απάντηση."""
    box = QMessageBox(QMessageBox.Warning if danger else QMessageBox.Question, APP_NAME, text, parent=parent)
    b = box.addButton(yes, QMessageBox.AcceptRole)
    c = box.addButton(no or tr("Άκυρο", "Cancel"), QMessageBox.RejectRole)
    box.setDefaultButton(c if danger else b)
    box.setEscapeButton(c)
    box.exec()
    clicked = box.clickedButton()
    return None if clicked is None else clicked is b


def tell(parent, text):
    box = QMessageBox(QMessageBox.Warning, APP_NAME, text, parent=parent)
    box.addButton(tr("Εντάξει", "OK"), QMessageBox.AcceptRole)
    box.exec()


class Page(QWidget):
    def __init__(self, ctl, title, theme):
        super().__init__()
        self.ctl, self.theme = ctl, theme
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        body = QWidget()
        self.lay = QVBoxLayout(body)
        self.lay.setContentsMargins(32, 26, 32, 26)
        self.lay.setSpacing(16)
        self.lay.addWidget(label(title, "PageTitle"))
        self.area = QScrollArea()
        self.area.setWidgetResizable(True)
        self.area.setFrameShape(QFrame.NoFrame)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(body)
        outer.addWidget(self.area)

    def c(self, key):
        return color(self.theme, key)

    def sync(self):
        pass

    def tick(self):
        pass


def uses_html(uses, studied, found) -> str:
    """Οι εφαρμογές, μία σε κάθε γραμμή, με το είδος τους γραμμένο."""
    lines = ["<b>{}</b>: {}".format(*use_line(u, studied)) for u in uses]
    note = uses_note(uses, found)
    return "<br>".join(lines + ([note] if note else []))


class EvidenceView(QWidget):
    """Τι αναφέρεται για μία καταχώριση, με πηγές και βαθμό τεκμηρίωσης."""
    gradeClicked = Signal(str)

    def __init__(self, theme):
        super().__init__()
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(8)
        self.theme = theme

    def _clear(self, lay):
        while lay.count():
            it = lay.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
            elif it.layout():
                self._clear(it.layout())

    def _block(self, title, text, warn=False):
        self.lay.addWidget(label(title, wrap=True, muted=True))
        self.lay.addWidget(label(text, "Warn" if warn else None, wrap=True))

    def show_entry(self, e):
        self._clear(self.lay)
        if e is None:
            return
        playable = isinstance(e, Preset)
        row = QHBoxLayout()
        row.addWidget(label(tr("Τεκμηρίωση", "Evidence"), muted=True))
        for g in e.grade:
            b = button(g, "Grade", on_click=lambda g=g: self.gradeClicked.emit(g))
            b.setToolTip(tr(f"Τι σημαίνει ο βαθμός {g}", f"What grade {g} means"))
            b.setAccessibleName(tr("Βαθμός ", "Grade ") + g + ": " + tr(*GRADE_INFO[g][0]))
            b.setAccessibleDescription(b.toolTip())
            row.addWidget(b)
        row.addWidget(label(tr(*e.grade_note) if e.grade_note else "", wrap=True), 1)
        self.lay.addLayout(row)
        self.lay.addWidget(label("\n".join(f"{g}: {tr(*GRADES[g])}" for g in e.grade), wrap=True, muted=True))
        if not playable:
            self._block(tr("Γιατί δεν παίζεται", "Why it cannot be played"), tr(*e.why), warn=True)
        self._block(tr("Εφαρμογές", "Uses"), uses_html(*uses_of(None, e)))
        self._block(tr("Τι αναφέρεται", "What is reported"), tr(*e.finding))
        if playable and e.claim:
            self._block(tr("Δημοφιλής ή μεταφυσικός ισχυρισμός, μη αποδεδειγμένος",
                           "Popular or metaphysical claim, unproven"), tr(*e.claim))
        notes = []
        if playable:
            if e.note:
                notes.append(tr(*e.note))
            if e.carrier == "app":
                notes.append(tr(f"Ο φορέας {hz(e.spec.carrier)} είναι επιλογή του προγράμματος. Ο κατάλογος δεν δίνει "
                                "φορέα.",
                                f"The {hz(e.spec.carrier)} carrier is chosen by the program. The catalogue does not "
                                "give one."))
        if notes:
            self._block(tr("Για τον ήχο που παίζει εδώ", "About the sound played here"), " ".join(notes))
        self.lay.addWidget(label(tr("Πηγές", "Sources"), muted=True))
        if not e.sources:
            self.lay.addWidget(label(tr("Καμία", "None")))
        for s in e.sources:
            self.lay.addWidget(source_link(s, self.theme))
        self.lay.addStretch(1)


def source_link(n, theme):
    title, url = SOURCES[n]
    text = f'[{n}] {title.replace("&", "&amp;")} <a href="{url}" style="color:{color(theme, "blue")}">' \
           f'{tr("Άνοιγμα", "Open")}</a>'
    w = label(text, wrap=True)
    w.setTextFormat(Qt.RichText)
    w.setTextInteractionFlags(Qt.TextBrowserInteraction)
    w.setOpenExternalLinks(True)
    w.setToolTip(url)
    return w


class HeadphoneNote(QWidget):
    """Εικονίδιο και κείμενο για τα ακουστικά. Κρύβεται όταν ο ήχος δεν τα χρειάζεται."""

    def __init__(self, theme):
        super().__init__()
        r = QHBoxLayout(self)
        r.setContentsMargins(0, 4, 0, 0)
        r.setSpacing(8)
        r.addWidget(IconLabel("headphones", color(theme, "accent"), 18), 0, Qt.AlignTop)
        self.text = label("", wrap=True)
        self.text.setTextFormat(Qt.RichText)
        r.addWidget(self.text, 1)

    def show_spec(self, spec):
        note = headphone_note(spec) if spec else None
        self.setVisible(note is not None)
        self.text.setText("<b>%s</b>. %s" % note if note else "")


# ------------------------------------------------------------------ Αναπαραγωγή
class PlayerPage(Page):
    openCatalogue = Signal()

    def __init__(self, ctl, theme):
        super().__init__(ctl, tr("Αναπαραγωγή", "Player"), theme)
        self._hero()
        row = QHBoxLayout()
        row.setSpacing(16)
        row.addWidget(self._settings_card(), 3)
        row.addWidget(self._volume_card(), 2)
        self.lay.addLayout(row)
        self.info_card, il = card()
        self.info_title = label("", "H2", wrap=True)
        il.addWidget(self.info_title)
        self.evidence = EvidenceView(theme)
        il.addWidget(self.evidence)
        self.lay.addWidget(self.info_card)
        self.lay.addStretch(1)
        self._shown = object()

    def _hero(self):
        f, l = card(margins=22, layout="h")
        l.setSpacing(24)
        col = QVBoxLayout()
        col.setSpacing(4)
        self.freq_label = label("", "Freq", wrap=True)
        self.desc_label = label("", wrap=True)
        self.state_label = label("", muted=True)
        for w in (self.freq_label, self.desc_label, self.state_label):
            col.addWidget(w)
        self.headphones = HeadphoneNote(self.theme)
        col.addWidget(self.headphones)
        col.addSpacing(8)
        col.addWidget(label(tr("Εφαρμογές", "Uses"), muted=True))
        self.uses_label = label("", wrap=True)
        self.uses_label.setTextFormat(Qt.RichText)
        col.addWidget(self.uses_label)
        col.addStretch(1)
        l.addLayout(col, 3)
        sc = QVBoxLayout()
        self.scope = Scope(self.c("accent"), self.c("blue"), self.c("line"))
        sc.addWidget(self.scope, 1)
        self.scope_label = label("", "BrandSub")
        self.scope_label.setAlignment(Qt.AlignCenter)
        sc.addWidget(self.scope_label)
        l.addLayout(sc, 2)
        self.play_button = button("", "Play", on_click=self.ctl.toggle)
        self.play_button.setIconSize(QSize(20, 20))
        self.play_button.setToolTip(tr("Ctrl+Space: έναρξη ή διακοπή. Esc: διακοπή",
                                       "Ctrl+Space: play or stop. Esc: stop"))
        self.play_button.setMinimumWidth(150)
        l.addWidget(self.play_button, 0, Qt.AlignVCenter)
        self.lay.addWidget(f)

    def _settings_card(self):
        f, l = card()
        l.addWidget(label(tr("Επιλογή συχνότητας", "Choose a frequency"), "H2"))
        l.addWidget(label(tr("Προεπιλογή", "Preset"), muted=True))
        r = QHBoxLayout()
        self.preset_combo = Combo()
        self.preset_combo.setMinimumContentsLength(20)
        self.preset_combo.setSizeAdjustPolicy(Combo.AdjustToMinimumContentsLengthWithIcon)
        self.preset_combo.setMaxVisibleItems(18)
        self.preset_combo.activated.connect(self._preset_chosen)
        r.addWidget(self.preset_combo, 1)
        r.addWidget(button(tr("Αναζήτηση…", "Search…"), on_click=self.openCatalogue.emit))
        l.addLayout(r)
        l.addWidget(sep())

        g = QGridLayout()
        g.setHorizontalSpacing(12)
        g.setVerticalSpacing(10)
        g.setColumnStretch(1, 1)
        self.freq = NumberSpin(FREQ_MIN, FREQ_MAX, 440)
        self.freq.valueChanged.connect(lambda v: self.ctl.edit(freq=v))
        self.freq_name = label("")
        self.kind = Combo()
        for k in KINDS:
            self.kind.addItem(svg_icon(KIND_ICON[k], self.c("muted")), kind_name(k), k)
        self.kind.activated.connect(lambda _: self.ctl.edit(kind=self.kind.currentData()))
        self.carrier = NumberSpin(CARRIER_MIN, CARRIER_MAX, 250)
        self.carrier.valueChanged.connect(lambda v: self.ctl.edit(carrier=v))
        self.layout_combo = Combo()
        self.layout_combo.setMinimumContentsLength(20)
        self.layout_combo.setSizeAdjustPolicy(Combo.AdjustToMinimumContentsLengthWithIcon)
        self.layout_combo.addItem(tr("Φορέας και φορέας + ρυθμός", "Carrier and carrier + rate"), False)
        self.layout_combo.addItem(tr("Συμμετρικά γύρω από τον φορέα", "Symmetric around the carrier"), True)
        self.layout_combo.activated.connect(lambda _: self.ctl.edit(centered=self.layout_combo.currentData()))
        self.depth = Slider(5, 100)
        self.depth.valueChanged.connect(lambda v: self.ctl.edit(depth=v / 100))
        self.noise = Combo()
        for t, d in ((tr("Χωρίς", "None"), "none"), (tr("Λευκός", "White"), "white"), (tr("Ροζ", "Pink"), "pink")):
            self.noise.addItem(t, d)
        self.noise.activated.connect(lambda _: self.ctl.edit(noise=self.noise.currentData()))
        self.noise_level = Slider(5, 90)
        self.noise_level.valueChanged.connect(lambda v: self.ctl.edit(noise_level=v / 100))
        self.depth_value, self.noise_value = label("", muted=True), label("", muted=True)
        fr = QHBoxLayout()
        fr.setSpacing(10)
        fr.addWidget(self.freq)
        self.freq_range = label("", muted=True)
        fr.addWidget(self.freq_range, 1)
        self.rows = {
            "freq": (self.freq_name, fr),
            "kind": (label(tr("Τύπος ήχου", "Sound type")), self.kind),
            "carrier": (label(tr("Φορέας", "Carrier")), self.carrier),
            "layout": (label(tr("Δύο τόνοι", "Two tones")), self.layout_combo),
            "depth": (label(tr("Βάθος", "Depth")), self._with_value(self.depth, self.depth_value)),
            "noise": (label(tr("Θόρυβος φόντου", "Background noise")), self.noise),
            "level": (label(tr("Ποσοστό θορύβου", "Noise share")), self._with_value(self.noise_level,
                                                                                      self.noise_value)),
        }
        for i, (name, w) in enumerate(self.rows.values()):
            g.addWidget(name, i, 0)
            if isinstance(w, QHBoxLayout):
                g.addLayout(w, i, 1)
            elif w is self.carrier:
                g.addWidget(w, i, 1, Qt.AlignLeft)
            else:
                g.addWidget(w, i, 1)
        # σταθερή πρώτη στήλη: η φόρμα δεν μετακινείται όταν κρύβονται γραμμές
        g.setColumnMinimumWidth(0, max(n.sizeHint().width() for n, _ in self.rows.values()))
        l.addLayout(g)
        self.advice = label("", wrap=True)
        l.addWidget(self.advice)
        self.audible = button(tr("Παίξε το ως διαμόρφωση", "Play it as modulation"), on_click=self.ctl.make_audible)
        l.addWidget(self.audible, 0, Qt.AlignLeft)
        r = QHBoxLayout()
        r.addWidget(button(tr("Αποθήκευση στις συχνότητές μου…", "Save to my frequencies…"), icon="star",
                           color=self.c("accent"), on_click=self._save))
        r.addStretch(1)
        l.addLayout(r)
        l.addStretch(1)
        return f

    @staticmethod
    def _with_value(slider, value):
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(slider, 1)
        value.setMinimumWidth(value.fontMetrics().horizontalAdvance("100% ") + 12)
        value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        h.addWidget(value)
        return w

    def _volume_card(self):
        f, l = card()
        l.addWidget(label(tr("Ένταση και χρόνος", "Volume and time"), "H2"))
        l.addWidget(label(tr("Ένταση", "Volume"), muted=True))
        self.volume = Slider(0, 100, self.ctl.volume)
        self.volume.valueChanged.connect(self.ctl.set_volume)
        l.addWidget(self.volume)
        self.volume_value = label("")
        l.addWidget(self.volume_value)
        self.volume_warn = label("", "Warn", wrap=True)
        l.addWidget(self.volume_warn)
        l.addWidget(sep())
        l.addWidget(label(tr("Διακοπή μετά από", "Stop after"), muted=True))
        self.minutes = IntSpin()
        self.minutes.setRange(0, MAX_MINUTES)
        self.minutes.setSingleStep(5)
        self.minutes.setSuffix(tr(" λεπτά", " min"))
        self.minutes.setSpecialValueText(tr("Χωρίς όριο", "No limit"))
        self.minutes.setKeyboardTracking(False)
        self.minutes.setValue(self.ctl.minutes)
        self.minutes.valueChanged.connect(self._minutes_changed)
        l.addWidget(self.minutes, 0, Qt.AlignLeft)
        self.minutes_note = label("", wrap=True, muted=True)
        l.addWidget(self.minutes_note)
        l.addWidget(sep())
        l.addWidget(label(tr("Σταματήστε αν νιώσετε ζάλη, ενόχληση ή εμβοές. Δεν αντικαθιστά ιατρική φροντίδα.",
                             "Stop if you feel dizziness, discomfort or tinnitus. This does not replace medical care."),
                          wrap=True, muted=True))
        l.addStretch(1)
        return f

    def _minutes_changed(self, m):
        self.ctl.set_minutes(m)
        self._sync_volume()

    def fill_presets(self):
        c = self.preset_combo
        with QSignalBlocker(c):
            c.clear()
            c.addItem(tr("Δική μου συχνότητα (custom)", "My own frequency (custom)"), None)
            users = self.ctl.user_presets
            if users:
                c.insertSeparator(c.count())
                for u in users:
                    c.addItem(svg_icon("star", self.c("accent")), u["name"], ("user", u["name"]))
            band = None
            for e in all_entries():
                if isinstance(e, Preset):
                    b = sum(e.spec.freq >= x for x in (4, 13, 100, 1250, 9000, 17_000))
                    if b != band:
                        c.insertSeparator(c.count())
                        band = b
                    c.addItem(svg_icon(KIND_ICON[e.spec.kind], self.c("muted")),
                              f"{e.title()} · {kind_name(e.spec.kind)} {e.refs}".strip(), ("cat", e.id))

    def _preset_chosen(self, i):
        d = self.preset_combo.itemData(i)
        if d is None:
            self.freq.setFocus()
            self.freq.selectAll()
            self.sync()
        else:
            self.ctl.load(*d)

    def _save(self):
        self.freq.interpretText()
        dlg = NameDialog(self, headline(self.ctl.spec) + " · " + kind_name(self.ctl.spec.kind)
                         if self.ctl.spec.kind not in NOISE_KINDS else headline(self.ctl.spec))
        if not dlg.exec():
            return
        name = dlg.name()
        if self.ctl.user_spec(name) is not None and not ask(
                self, tr(f"Υπάρχει ήδη ρύθμιση με όνομα «{name}». Να αντικατασταθεί;",
                         f"A setting named “{name}” already exists. Replace it?"), tr("Αντικατάσταση", "Replace"),
                danger=True):
            return
        self.ctl.save_user(name)

    def sync(self):
        s, ctl = self.ctl.spec, self.ctl
        noise_kind = s.kind in NOISE_KINDS
        blockers = [QSignalBlocker(w) for w in (self.freq, self.carrier, self.depth, self.noise_level)]
        top = RATE_MAX if ctl.is_beat and not ctl.auto else FREQ_MAX
        self.freq.setRange(FREQ_MIN, top)
        self.freq_range.setText(tr(f"0,1 έως {top:.0f} Hz", f"0.1 to {top:.0f} Hz"))
        self.freq.setValue(s.freq)
        self.carrier.setValue(s.carrier)
        self.depth.setValue(round(s.depth * 100))
        self.noise_level.setValue(round(s.noise_level * 100))
        del blockers
        self.kind.setCurrentIndex(self.kind.findData(s.kind))
        self.kind.setToolTip(kind_help(s.kind))
        self.layout_combo.setCurrentIndex(int(s.centered))
        self.noise.setCurrentIndex(self.noise.findData(s.noise))
        self.freq_name.setText(tr("Ρυθμός", "Rate") if ctl.is_beat else tr("Συχνότητα", "Frequency"))
        self.depth_value.setText(f"{self.depth.value()}%")
        self.noise_value.setText(f"{self.noise_level.value()}%")
        self.freq.setEnabled(not noise_kind)
        for key, on in (("carrier", ctl.is_beat), ("layout", s.kind in (BB, MB)), ("depth", s.kind == AM),
                        ("noise", not noise_kind), ("level", not noise_kind and s.noise != "none")):
            for w in self.rows[key]:
                w.setVisible(on)
        idx = 0
        if ctl.preset:
            idx = next((i for i in range(self.preset_combo.count())
                        if tuple(self.preset_combo.itemData(i) or ()) == ctl.preset), 0)
        self.preset_combo.setCurrentIndex(idx)

        self.freq_label.setText(headline(s))
        self.desc_label.setText(describe(s))
        self.headphones.show_spec(s)
        self.scope.set_spec(s)
        self.scope_label.setText(tr("Σχηματικά: πάνω αριστερό, κάτω δεξί αυτί",
                                    "Schematic: top left ear, bottom right ear") if s.kind == BB
                                 else tr("Σχηματική κυματομορφή", "Schematic waveform"))
        self._sync_advice()
        self.audible.setVisible(s.kind == PT and s.freq < AUDIBLE_MIN)

        entry = BY_ID.get(ctl.preset[1]) if ctl.preset and ctl.preset[0] == "cat" else None
        self.uses_label.setText(uses_html(*uses_of(s, entry)))
        if entry is not self._shown:
            self._shown = entry
            self.info_card.setVisible(entry is not None)
            if entry:
                self.info_title.setText(f"{entry.title()} · {kind_name(entry.spec.kind)}")
            self.evidence.show_entry(entry)
        self.sync_state()
        self._sync_volume()

    def _sync_advice(self):
        ctl = self.ctl
        text, warn = (out_of_reach(ctl.synth.sr), True) if ctl.synth.too_high else advice(ctl.spec, ctl.auto)
        if text == self.advice.text():
            return
        self.advice.setObjectName("Warn" if warn else "Muted")
        self.advice.style().unpolish(self.advice)
        self.advice.style().polish(self.advice)
        self.advice.setText(text)

    def sync_state(self):
        playing = self.ctl.state == "playing"
        b = self.play_button
        if b.objectName() != ("Halt" if playing else "Play") or not b.text():
            b.setObjectName("Halt" if playing else "Play")
            b.style().unpolish(b)
            b.style().polish(b)
            b.setText(" " + (tr("Διακοπή", "Stop") if playing else tr("Έναρξη", "Play")))
            b.setIcon(svg_icon("stop" if playing else "play", self.c("risk" if playing else "accent_text")))
        self._sync_advice()                   # ο ρυθμός της συσκευής γίνεται γνωστός όταν ανοίξει
        self.tick()

    def tick(self):
        st, rem = self.ctl.state, self.ctl.synth.remaining
        if st == "playing":
            t = tr("Δεν αποδίδεται από αυτή την έξοδο", "This output cannot reproduce it") if self.ctl.synth.too_high \
                else tr("Παίζει, ακόμη κι αν δεν ακούγεται", "Playing, even if you cannot hear it") \
                if self.ctl.spec.risk() else tr("Παίζει", "Playing")
            if rem is not None:
                t += tr(f" · απομένουν {fmt_clock(rem)}", f" · {fmt_clock(rem)} left")
        elif st == "stopping":
            t = tr("Σβήνει ομαλά…", "Fading out…")
        elif self.ctl.synth.timer_finished:
            t = tr("Ο χρόνος ολοκληρώθηκε", "Time is up")
        else:
            t = tr("Σταματημένο", "Stopped")
        self.state_label.setText(t)
        if self.ctl.listened > LONG_LISTEN and not self._long_shown():
            self._sync_volume()

    def _long_shown(self):
        return bool(self.volume_warn.property("long"))

    def _sync_volume(self):
        ctl = self.ctl
        with QSignalBlocker(self.volume):
            self.volume.setValue(ctl.volume)
        db = ctl.level_db
        self.volume_value.setText(f"{ctl.volume}% · " + (tr("σίγαση", "muted") if db is None else f"\u2212{-db:.0f} dBFS"))
        warn, long = [], ctl.listened > LONG_LISTEN
        if ctl.volume > LOUD_VOLUME:
            warn.append(tr("Υψηλή στάθμη. Κρατήστε την ακρόαση σύντομη.", "High level. Keep listening short."))
        if ctl.volume_reset:
            warn.append(tr("Η ένταση γύρισε στο 20%, γιατί ο προηγούμενος τόνος ίσως δεν ακουγόταν.",
                           "The volume went back to 20%, because the previous tone may not have been audible."))
        if long:
            warn.append(tr("Ακούτε πάνω από μία ώρα. Κάντε ένα διάλειμμα.",
                           "You have been listening for over an hour. Take a break."))
        self.volume_warn.setText(" ".join(warn))
        self.volume_warn.setVisible(bool(warn))
        self.volume_warn.setProperty("long", long)
        self.minutes_note.setText(
            tr("Χωρίς όριο χρόνου είναι εύκολο να ξεχαστεί ανοιχτό.", "Without a limit it is easy to leave it running.")
            if ctl.minutes == 0 else tr("Η ένταση σβήνει ομαλά στο τέλος.", "The volume fades out at the end."))


class NameDialog(QDialog):
    def __init__(self, parent, suggestion):
        super().__init__(parent)
        self.setWindowTitle(APP_NAME)
        l = QVBoxLayout(self)
        l.setContentsMargins(24, 20, 24, 20)
        l.setSpacing(12)
        l.addWidget(label(tr("Όνομα ρύθμισης", "Setting name"), "H2"))
        self.edit = QLineEdit(suggestion)
        self.edit.setMaxLength(80)
        self.edit.setMinimumWidth(360)
        self.edit.selectAll()
        l.addWidget(self.edit)
        r = QHBoxLayout()
        r.addStretch(1)
        r.addWidget(button(tr("Άκυρο", "Cancel"), on_click=self.reject))
        self.ok = button(tr("Αποθήκευση", "Save"), "Primary", on_click=self.accept)
        self.ok.setDefault(True)
        self.edit.textChanged.connect(lambda: self.ok.setEnabled(bool(self.name())))
        r.addWidget(self.ok)
        l.addLayout(r)

    def name(self):
        return " ".join(self.edit.text().split())


# ------------------------------------------------------------------ Κατάλογος
class CataloguePage(Page):
    loaded = Signal()

    def __init__(self, ctl, theme, memory):
        super().__init__(ctl, tr("Κατάλογος", "Catalogue"), theme)
        self.memory = memory                 # φίλτρα και επιλογή, κρατιούνται σε αλλαγή γλώσσας
        self.lay.addWidget(label(tr("Συχνότητες με δημοσιευμένη έρευνα ή διαδεδομένους ισχυρισμούς. Δεν είναι "
                                    "θεραπευτικές οδηγίες.",
                                    "Frequencies with published research or widespread claims. These are not "
                                    "therapeutic instructions."), wrap=True, muted=True))
        r = QHBoxLayout()
        self.search = QLineEdit(memory.get("text", ""))
        self.search.setPlaceholderText(tr("Αναζήτηση: 40, ύπνος, Solfeggio…", "Search: 40, sleep, Solfeggio…"))
        self.search.setClearButtonEnabled(True)
        r.addWidget(self.search, 1)
        self.use = Combo()
        self.use.addItem(tr("Όλες οι εφαρμογές", "All uses"), "")
        used = {u[0] for e in all_entries() for u in USES[e.id]}
        for name, tag in sorted(((tr(*USE_NAMES[t]), t) for t in used), key=lambda x: plain(x[0])):
            self.use.addItem(name, tag)
        self.use.setMaxVisibleItems(18)
        r.addWidget(self.use, 1)
        self.lay.addLayout(r)
        r = QHBoxLayout()
        self.kind = Combo()
        self.kind.addItem(tr("Όλοι οι τύποι", "All types"), "")
        for k in (PT, BB, MB, AM):
            self.kind.addItem(kind_name(k), k)
        self.kind.addItem(tr("Δεν παίζονται", "Not playable"), "info")
        r.addWidget(self.kind, 1)
        self.band = Combo()
        self.band.addItem(tr("Όλες οι συχνότητες", "All frequencies"), -1)
        for i, (lo, hi) in enumerate(BANDS):
            self.band.addItem(tr(f"Έως {hi} Hz", f"Up to {hi} Hz") if i == 0 else tr(f"Από {lo} Hz", f"From {lo} Hz")
                              if hi > FREQ_MAX else f"{lo}–{hi} Hz", i)
        r.addWidget(self.band, 1)
        self.grade = Combo()
        self.grade.addItem(tr("Κάθε τεκμηρίωση", "Any evidence"), "")
        for g in GRADES:
            self.grade.addItem(tr("Βαθμός ", "Grade ") + g, g)
        r.addWidget(self.grade, 1)
        self.lay.addLayout(r)
        for c in (self.use, self.kind, self.band, self.grade):      # στενεύουν και με πλατιά γραμματοσειρά
            c.setSizeAdjustPolicy(Combo.AdjustToMinimumContentsLengthWithIcon)
            c.setMinimumContentsLength(12)
            c.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.use.setCurrentIndex(max(0, self.use.findData(memory.get("use", ""))))
        self.kind.setCurrentIndex(max(0, self.kind.findData(memory.get("kind", ""))))
        self.grade.setCurrentIndex(max(0, self.grade.findData(memory.get("grade", ""))))
        self.band.setCurrentIndex(memory.get("band", -1) + 1)

        r = QHBoxLayout()
        r.setSpacing(16)
        left = QVBoxLayout()
        self.count = label("", muted=True)
        self.list = QListWidget()
        self.list.setMinimumHeight(440)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setTextElideMode(Qt.ElideRight)
        left.addWidget(self.list, 1)
        left.addWidget(self.count)
        r.addLayout(left, 2)
        f, l = card()
        self.title = label("", "H2", wrap=True)
        l.addWidget(self.title)
        self.desc = label("", wrap=True, muted=True)
        l.addWidget(self.desc)
        self.headphones = HeadphoneNote(theme)
        l.addWidget(self.headphones)
        self.load_button = button(tr("Άνοιγμα στην αναπαραγωγή", "Open in the player"), "Primary", icon="play",
                                  color=self.c("accent_text"), on_click=self._load)
        self.load_button.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        l.addWidget(self.load_button)
        self.evidence = EvidenceView(theme)
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sa.setWidget(self.evidence)
        l.addWidget(sa, 1)
        r.addWidget(f, 3)
        self.lay.addLayout(r, 1)
        self.entries = all_entries()
        self.index = [plain(" ".join([e.title(), self._thousands(e), self._kind_text(e), e.refs,
                                      *(x for p in ("finding", "claim", "note", "why") for x in
                                        getattr(e, p, ())),
                                      *(x for u in USES[e.id] for x in USE_NAMES[u[0]]),
                                      *(SOURCES[s][0] for s in e.sources)])) for e in self.entries]
        self.search.textChanged.connect(self.fill)
        self.use.activated.connect(self.fill)
        self.kind.activated.connect(self.fill)
        self.grade.activated.connect(self.fill)
        self.band.activated.connect(self.fill)
        self.list.currentItemChanged.connect(self._show)
        self.list.itemActivated.connect(lambda _: self._load())
        self.fill()

    def show_grade(self, grade):
        """Όλες οι καταχωρίσεις με αυτόν τον βαθμό, χωρίς άλλο φίλτρο."""
        with QSignalBlocker(self.search):
            self.search.clear()
        for c in (self.use, self.kind, self.band):
            c.setCurrentIndex(0)
        self.grade.setCurrentIndex(self.grade.findData(grade))
        self.memory.pop("id", None)
        self.fill()

    @staticmethod
    def _thousands(e):
        """Το «12.500» του καταλόγου βρίσκει κι αυτό τα 12500 Hz."""
        f = e.spec.freq if isinstance(e, Preset) else 0
        return f"{f:,.0f}" if f >= 1000 else ""

    @staticmethod
    def _kind_text(e):
        return kind_name(e.spec.kind) if isinstance(e, Preset) else kind_name(e.code)

    def fill(self, *_):
        m = self.memory
        m["text"], m["kind"], m["grade"] = self.search.text(), self.kind.currentData(), self.grade.currentData()
        m["band"], m["use"] = self.band.currentData(), self.use.currentData()
        low, high = BANDS[m["band"]] if m["band"] >= 0 else (0, 1e9)
        words = re.sub(r"(\d)(hz)", r"\1 \2", plain(m["text"])).split()
        # χωρίς τελικό σίγμα το «ύπνος» βρίσκει και το «ύπνου»
        words = [w[:-1] if len(w) > 4 and w.endswith("σ") else w for w in words]
        keep = m.get("id")
        with QSignalBlocker(self.list):
            self.list.clear()
            row = 0
            for i, e in enumerate(self.entries):
                playable = isinstance(e, Preset)
                if m["kind"] and m["kind"] != (e.spec.kind if playable else "info"):
                    continue
                if m["use"] and all(u[0] != m["use"] for u in USES[e.id]):
                    continue
                if m["grade"] and m["grade"] not in e.grade:
                    continue
                if not low <= (e.spec.freq if playable else e.sort) <= high:
                    continue
                hay = self.index[i]
                # αριθμός: ταιριάζει ολόκληρος (το «40» δεν φέρνει το 340)
                if not all((f" {w} " in f" {hay} ") if w.replace(".", "").isdigit() else w in hay for w in words):
                    continue
                it = QListWidgetItem(svg_icon(KIND_ICON[e.spec.kind] if playable else "info",
                                              self.c("accent" if playable else "muted")),
                                     f"{e.title()}\n{self._kind_text(e)} · {' / '.join(e.grade)} {e.refs}")
                need = e.spec.headphones() if playable else 0
                if need:
                    it.setText(it.text() + "\n" + (tr("Απαραίτητα ακουστικά", "Stereo headphones required") if need == 2
                                                   else tr("Συνιστώνται ακουστικά", "Headphones recommended")))
                it.setData(Qt.UserRole, i)
                self.list.addItem(it)
                if e.id == keep:
                    row = self.list.count() - 1
            self.list.setCurrentRow(row if self.list.count() else -1)
        n = self.list.count()
        self.count.setText(tr(f"{n} από {len(self.entries)} καταχωρίσεις", f"{n} of {len(self.entries)} entries"))
        self._show()

    def current(self):
        it = self.list.currentItem()
        return self.entries[it.data(Qt.UserRole)] if it else None

    def _show(self, *_):
        e = self.current()
        playable = isinstance(e, Preset)
        self.load_button.setVisible(playable)
        self.desc.setVisible(e is not None)
        if e is None:
            self.title.setText(tr("Καμία καταχώριση δεν ταιριάζει", "No matching entry"))
        else:
            self.memory["id"] = e.id
            self.title.setText(f"{e.title()} · {self._kind_text(e)}")
            self.desc.setText(describe(e.spec) if playable else tr("Μόνο για ενημέρωση", "For information only"))
        self.headphones.show_spec(e.spec if playable else None)
        self.evidence.show_entry(e)

    def _load(self):
        e = self.current()
        if isinstance(e, Preset):
            self.ctl.load("cat", e.id)
            self.loaded.emit()


# ------------------------------------------------------------------ Τεκμηρίωση
class EvidencePage(Page):
    """Τι σημαίνει κάθε βαθμός, με παράδειγμα και σύνδεσμο στον κατάλογο."""
    showGrade = Signal(str)

    def __init__(self, ctl, theme):
        super().__init__(ctl, tr("Τεκμηρίωση", "Evidence"), theme)
        f, l = card()
        l.addWidget(label(tr("Τι σημαίνουν οι βαθμοί", "What the grades mean"), "H2"))
        l.addWidget(bullets([tr(*t) for t in INTRO]))
        self.lay.addWidget(f)
        self.cards, self.links = {}, {}
        for g, (title, wrong, entry, example, refs) in GRADE_INFO.items():
            f, l = card()
            r = QHBoxLayout()
            r.addWidget(label(g, "Grade"))
            r.addWidget(label(tr(*title), "H2", wrap=True), 1)
            l.addLayout(r)
            l.addWidget(label(tr(*GRADES[g]), wrap=True))
            self._part(l, tr("Τι δεν σημαίνει", "What it does not mean"), tr(*wrong))
            self._part(l, tr("Παράδειγμα", "Example"), self._example(entry, example))
            for n in refs:
                l.addWidget(source_link(n, theme))
            total, playable = grade_counts(g)
            b = button(tr(f"Άνοιγμα στον κατάλογο: {total} καταχωρίσεις", f"Open in the catalogue: {total} entries"),
                       icon="list", color=self.c("text"), on_click=lambda g=g: self.showGrade.emit(g))
            b.setAccessibleName(tr("Βαθμός ", "Grade ") + g + ". " + b.text().strip())
            b.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
            l.addWidget(b)
            l.addWidget(label(tr(f"Οι {playable} από αυτές παίζονται.", f"{playable} of them can be played."), muted=True))
            self.lay.addWidget(f)
            self.cards[g], self.links[g] = f, b

        f, l = card()
        l.addWidget(label(tr("Περισσότεροι βαθμοί μαζί", "More than one grade"), "H2"))
        l.addWidget(label(tr(*COMBINED_INTRO), wrap=True))
        for entry, text, refs in COMBINED:
            e = next(x for x in all_entries() if x.id == entry)
            self._part(l, " / ".join(e.grade),
                       self._example(entry, text) + " " + " ".join(f"[{n}]" for n in refs))
        self.lay.addWidget(f)

        f, l = card()
        l.addWidget(label(tr("Οι ενδείξεις στο πεδίο «Εφαρμογές»", "The labels in the “Uses” field"), "H2"))
        for name, text in USES_INFO:
            self._part(l, tr(*name), tr(*text))
        self.lay.addWidget(f)
        self.lay.addStretch(1)

    @staticmethod
    def _part(lay, title, text):
        lay.addWidget(label(title, wrap=True, muted=True))
        lay.addWidget(label(text, wrap=True))

    @staticmethod
    def _example(entry, text):
        e = next(x for x in all_entries() if x.id == entry)
        return f"{e.title()} · {CataloguePage._kind_text(e)}: {tr(*text)}"

    def open_grade(self, grade):
        """Φέρνει τον βαθμό στην κορυφή. Η εστίαση πάει στον σύνδεσμό του, για πληκτρολόγιο και αναγνώστη οθόνης."""
        self.links[grade].setFocus(Qt.OtherFocusReason)
        body = self.area.widget()

        def scroll():
            self.area.verticalScrollBar().setValue(max(0, self.cards[grade].y() - 16))
        # μια σελίδα που μόλις χτίστηκε παίρνει το τελικό της ύψος σε περισσότερα από ένα βήματα
        for ms in (0, 60, 250):
            t = QTimer(body)
            t.setSingleShot(True)
            t.timeout.connect(scroll)
            t.start(ms)


# ------------------------------------------------------------------ Οι ρυθμίσεις μου
class MinePage(Page):
    loaded = Signal()

    def __init__(self, ctl, theme):
        super().__init__(ctl, tr("Οι συχνότητές μου", "My frequencies"), theme)
        self.box = QVBoxLayout()
        self.box.setSpacing(10)
        self.lay.addLayout(self.box)
        self.lay.addStretch(1)
        self.fill()

    def fill(self):
        while self.box.count():
            w = self.box.takeAt(0).widget()
            w.hide()
            w.deleteLater()
        items = self.ctl.user_presets
        if not items:
            f, l = card()
            l.addWidget(label(tr("Δεν έχετε αποθηκεύσει συχνότητες", "You have no saved frequencies"), "H2"))
            l.addWidget(label(tr("Στην «Αναπαραγωγή» επιλέξτε συχνότητα και πατήστε «Αποθήκευση στις συχνότητές μου».",
                                 "In the Player, choose a frequency and press “Save to my frequencies”."), wrap=True,
                              muted=True))
            self.box.addWidget(f)
        for p in items:
            name, spec = p["name"], Spec.from_dict(p.get("spec"))
            f, l = card(margins=14, layout="h")
            l.addWidget(IconLabel(KIND_ICON[spec.kind], self.c("accent"), 24))
            col = QVBoxLayout()
            col.setSpacing(2)
            t = label(name, "H2", wrap=True)
            t.setTextFormat(Qt.PlainText)
            col.addWidget(t)
            col.addWidget(label(f"{headline(spec)} · {describe(spec)}", wrap=True, muted=True))
            l.addLayout(col, 1)
            l.addWidget(button(tr("Άνοιγμα", "Open"), icon="play", color=self.c("accent"),
                               on_click=lambda n=name: self._load(n)))
            l.addWidget(button(tr("Διαγραφή", "Delete"), "Danger", on_click=lambda n=name: self._delete(n)))
            self.box.addWidget(f)

    def _load(self, name):
        self.ctl.load("user", name)
        self.loaded.emit()

    def _delete(self, name):
        if ask(self, tr(f"Να διαγραφεί η ρύθμιση «{name}»;", f"Delete the setting “{name}”?"),
               tr("Διαγραφή", "Delete"), danger=True):
            self.ctl.delete_user(name)


# ------------------------------------------------------------------ Εξαγωγή WAV
class ExportPage(Page):
    def __init__(self, ctl, theme):
        super().__init__(ctl, tr("Εξαγωγή WAV", "WAV export"), theme)
        f, l = card()
        l.addWidget(label(tr("Τρέχουσα ρύθμιση", "Current setting"), muted=True))
        self.head = label("", "H2")
        self.desc = label("", wrap=True, muted=True)
        l.addWidget(self.head)
        l.addWidget(self.desc)
        self.lay.addWidget(f)
        f, l = card(spacing=2)
        self.minutes = IntSpin()
        self.minutes.setRange(1, 60)
        self.minutes.setSuffix(tr(" λεπτά", " min"))
        self.minutes.setValue(ctl.settings.get("export_minutes", 5) if isinstance(
            ctl.settings.get("export_minutes", 5), int) else 5)
        self.minutes.valueChanged.connect(self._size)
        l.addWidget(SettingRow(tr("Διάρκεια", "Duration"),
                               tr("Με ομαλή έναρξη και λήξη.", "With a smooth start and end."), self.minutes))
        l.addWidget(sep())
        self.level = Combo()
        for db in (-24, -18, -12):
            self.level.addItem(f"\u2212{-db} dBFS", db)
        self.level.setCurrentIndex(1)
        l.addWidget(SettingRow(tr("Μέγιστη στάθμη αρχείου", "Peak level of the file"),
                               tr("Δεν εξαρτάται από την ένταση της αναπαραγωγής. Χαμηλώστε τη συσκευή σας πριν το "
                                  "ανοίξετε αλλού.",
                                  "Independent of the playback volume. Turn your device down before opening it "
                                  "elsewhere."), self.level))
        self.limit = label("", "Warn", wrap=True)
        l.addWidget(self.limit)
        l.addWidget(sep())
        self.bits = Combo()
        self.bits.addItem("24 bit", 24)
        self.bits.addItem("16 bit", 16)
        self.bits.activated.connect(self._size)
        l.addWidget(SettingRow(tr("Ανάλυση", "Resolution"), tr("48 kHz, στερεοφωνικό.", "48 kHz, stereo."), self.bits))
        self.lay.addWidget(f)
        r = QHBoxLayout()
        self.go = button(tr("Αποθήκευση αρχείου…", "Save file…"), "Primary", icon="download",
                         color=self.c("accent_text"), on_click=self._export)
        self.cancel = button(tr("Ακύρωση", "Cancel"), "Danger", on_click=lambda: ctl.export and ctl.export.cancel())
        self.size = label("", muted=True)
        for w in (self.go, self.cancel, self.size):
            r.addWidget(w)
        r.addStretch(1)
        self.lay.addLayout(r)
        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setFixedHeight(10)
        self.lay.addWidget(self.bar)
        self.result = label("", wrap=True)
        self.lay.addWidget(self.result)
        self.folder = button(tr("Άνοιγμα φακέλου", "Open folder"), icon="folder", color=self.c("muted"),
                             on_click=self._open_folder)
        self.folder.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        self.lay.addWidget(self.folder)
        self.lay.addWidget(label(tr("Για διωτικά διακροτήματα κρατήστε το αρχείο στερεοφωνικό. Συμπίεση ή μετατροπή σε "
                                    "μονοφωνικό καταστρέφει τη διαφορά των καναλιών.",
                                    "For binaural beats keep the file in stereo. Compression or conversion to mono "
                                    "destroys the difference between channels."), wrap=True, muted=True))
        self.lay.addStretch(1)
        self._size()
        self.sync_export()

    def _size(self, *_):
        mb = self.minutes.value() * 60 * 48_000 * 2 * self.bits.currentData() / 8 / 1e6
        self.size.setText(tr(f"Περίπου {mb:.0f} MB", f"About {mb:.0f} MB"))

    def sync(self):
        s = self.ctl.spec
        self.head.setText(headline(s))
        self.desc.setText(describe(s))
        top = s.ceiling()
        self.limit.setVisible(top < 0)
        self.limit.setText(tr(f"Σε αυτή τη συχνότητα η στάθμη δεν ξεπερνά τα −{-top:.0f} dBFS. Μην ανεβάσετε την ένταση για να "
                              "την ακούσετε.",
                              f"At this frequency the level does not exceed −{-top:.0f} dBFS. Do not raise the volume to "
                              "hear it."))

    def _export(self):
        s, m = self.ctl.spec, self.minutes.value()
        self.ctl.settings.set("export_minutes", m)
        base = f"Tonos {s.kind}" + ("" if s.kind in NOISE_KINDS else f" {s.freq:g}Hz") + f" {m}min.wav"
        folder = self.ctl.settings.get("export_dir")
        if not isinstance(folder, str) or not os.path.isdir(folder):
            folder = QStandardPaths.writableLocation(QStandardPaths.MusicLocation)
            if not os.path.isdir(folder):
                folder = str(Path.home())
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση WAV", "Save WAV"), os.path.join(folder, base),
                                              "WAV (*.wav)")
        if not path:
            return
        if not path.lower().endswith(".wav"):
            path += ".wav"
            # Ο διάλογος ρώτησε για το όνομα χωρίς κατάληξη, όχι για αυτό.
            if os.path.exists(path) and not ask(
                    self, tr(f"Το αρχείο «{os.path.basename(path)}» υπάρχει ήδη. Να αντικατασταθεί;",
                             f"The file “{os.path.basename(path)}” already exists. Replace it?"),
                    tr("Αντικατάσταση", "Replace"), danger=True):
                return
        self.ctl.settings.set("export_dir", os.path.dirname(path))
        self.ctl.start_export(path, m, self.level.currentData(), self.bits.currentData())

    def _open_folder(self):
        kind, path = self.ctl.export_result
        if kind == "ok":
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(path)))

    def sync_export(self):
        busy = self.ctl.export is not None
        kind, detail = self.ctl.export_result
        self.go.setEnabled(not busy)
        self.cancel.setVisible(busy)
        self.bar.setVisible(busy)
        if busy:
            self.bar.setValue(int(self.ctl.export_progress * 1000))
        self.folder.setVisible(kind == "ok" and not busy)
        self.result.setVisible(bool(kind) and not busy)
        self.result.setObjectName("Warn" if kind == "error" else "")
        self.result.style().unpolish(self.result)
        self.result.style().polish(self.result)
        self.result.setText({"ok": tr("Αποθηκεύτηκε: ", "Saved: ") + detail,
                             "cancelled": tr("Η εξαγωγή ακυρώθηκε. Δεν έμεινε αρχείο.",
                                             "The export was cancelled. No file was left."),
                             "error": tr("Η εξαγωγή απέτυχε: ", "The export failed: ") + detail}.get(kind, ""))


# ------------------------------------------------------------------ Ρυθμίσεις
def not_saved_text():
    return tr("Σε αυτόν τον φάκελο δεν επιτρέπεται εγγραφή, οπότε οι ρυθμίσεις και οι συχνότητές σας δεν αποθηκεύονται. "
              "Για να αποθηκεύονται, μεταφέρετε το πρόγραμμα σε φάκελο όπου επιτρέπεται.",
              "This folder cannot be written to, so your settings and frequencies are not being saved. To save them, "
              "move the program to a folder that can be written to.")


def offer_import(settings, old) -> bool:
    """Μία φορά: ρυθμίσεις της 1.0.0 από το προφίλ των Windows. Το παλιό αρχείο δεν αλλάζει. False: δεν απαντήθηκε."""
    yes = ask(None, tr("Βρέθηκαν ρυθμίσεις από προηγούμενη έκδοση του Tonos σε αυτόν τον υπολογιστή. Να αντιγραφούν δίπλα "
                       "στο πρόγραμμα; Οι παλιές δεν θα σβηστούν.",
                       "Settings from an earlier version of Tonos were found on this computer. Copy them next to the "
                       "program? The old ones will not be deleted."),
              tr("Αντιγραφή", "Copy"), tr("Όχι", "No"))
    if yes is None:
        return False
    if yes:
        settings.data.update(old)
    settings.set("import_offered", True)
    return True


class SettingsPage(Page):
    appearanceChanged = Signal()

    def __init__(self, ctl, theme):
        super().__init__(ctl, tr("Ρυθμίσεις", "Settings"), theme)
        f, l = card(spacing=2)
        self.lang = Combo()
        for code, name in i18n.LANGUAGES.items():
            self.lang.addItem(name, code)
        self.lang.setCurrentIndex(self.lang.findData(i18n.language()))
        self.lang.activated.connect(self._language)
        l.addWidget(SettingRow(tr("Γλώσσα", "Language"),
                               tr("Αλλάζει αμέσως, χωρίς να διακόπτεται ο ήχος.",
                                  "Changes immediately, without interrupting the sound."), self.lang))
        l.addWidget(sep())
        self.theme_combo = Combo()
        self.theme_combo.addItem(tr("Σκούρο", "Dark"), "dark")
        self.theme_combo.addItem(tr("Φωτεινό", "Light"), "light")
        self.theme_combo.setCurrentIndex(self.theme_combo.findData(theme))
        self.theme_combo.activated.connect(self._theme)
        l.addWidget(SettingRow(tr("Θέμα", "Theme"), "", self.theme_combo))
        self.lay.addWidget(label(tr("Εμφάνιση", "Appearance"), "H2"))
        self.lay.addWidget(f)

        f, l = card(spacing=2)
        self.device = Combo()
        self.device.setMinimumContentsLength(24)
        self.device.setMaximumWidth(380)
        self.device.setSizeAdjustPolicy(Combo.AdjustToMinimumContentsLengthWithIcon)
        self.device.activated.connect(lambda _: ctl.set_device(self.device.currentData()))
        l.addWidget(SettingRow(tr("Έξοδος ήχου", "Audio output"),
                               tr("Για διωτικά διακροτήματα επιλέξτε στερεοφωνικά ακουστικά.",
                                  "For binaural beats choose stereo headphones."), self.device))
        l.addWidget(sep())
        self.ceiling = Combo()
        for db in CEILINGS:
            self.ceiling.addItem(f"\u2212{-db} dBFS", db)
        self.ceiling.setCurrentIndex(self.ceiling.findData(ctl.ceiling))
        self.ceiling.activated.connect(self._ceiling)
        l.addWidget(SettingRow(tr("Όριο εξόδου", "Output limit"),
                               tr("Η πραγματική στάθμη στο 100% της έντασης. Τα −12 dBFS είναι συντηρητική επιλογή.",
                                  "The actual level at 100% volume. −12 dBFS is a conservative choice."),
                               self.ceiling))
        self.lay.addWidget(label(tr("Ήχος", "Sound"), "H2"))
        self.lay.addWidget(f)
        self.lay.addWidget(label(tr("Η ένταση ξεκινά πάντα από χαμηλά και δεν αποθηκεύεται, για την προστασία της ακοής.",
                                    "The volume always starts low and is not saved, to protect your hearing."),
                                 wrap=True, muted=True))
        f, l = card(spacing=8)
        l.addWidget(label(tr("Οι ρυθμίσεις και οι συχνότητές σας αποθηκεύονται εδώ:",
                             "Your settings and frequencies are saved here:"), wrap=True))
        self.folder = QLineEdit(str(ctl.settings.path.parent))
        self.folder.setReadOnly(True)
        self.folder.setCursorPosition(0)
        l.addWidget(self.folder)
        if not can_save(ctl.settings.path.parent):
            l.addWidget(label(not_saved_text(), wrap=True))
        self.lay.addWidget(label(tr("Δεδομένα", "Data"), "H2"))
        self.lay.addWidget(f)
        self.lay.addStretch(1)

    def showEvent(self, e):
        super().showEvent(e)
        saved = self.ctl.settings.get("device", "")
        self.device.clear()
        self.device.addItem(tr("Προεπιλογή συστήματος", "System default"), "")
        names = [] if self.ctl.output.null else list_devices()
        for n in names:
            self.device.addItem(n, n)
        if saved and saved not in names:
            self.device.addItem(saved + tr(" (μη συνδεδεμένη)", " (not connected)"), saved)
        self.device.setCurrentIndex(max(0, self.device.findData(saved)))

    def _language(self, _):
        self.ctl.settings.set("language", self.lang.currentData())
        i18n.set_language(self.lang.currentData())
        self.appearanceChanged.emit()

    def _theme(self, _):
        self.ctl.settings.set("theme", self.theme_combo.currentData())
        self.appearanceChanged.emit()

    def _ceiling(self, _):
        db = self.ceiling.currentData()
        if db > -12 and self.ctl.ceiling <= -12 and not ask(
                self, tr("Με όριο −6 dBFS ο ήχος μπορεί να γίνει διπλάσιος σε πλάτος. Χαμηλώστε πρώτα την ένταση της "
                         "συσκευής σας.",
                         "With a −6 dBFS limit the sound can reach twice the amplitude. Turn down your device first."),
                tr("Αλλαγή ορίου", "Change limit"), danger=True):
            self.ceiling.setCurrentIndex(self.ceiling.findData(self.ctl.ceiling))
            return
        self.ctl.set_ceiling(db)


# ------------------------------------------------------------------ Ασφάλεια και πληροφορίες
def bullets(lines):
    w = QWidget()
    l = QVBoxLayout(w)
    l.setContentsMargins(0, 0, 0, 0)
    l.setSpacing(6)
    for t in lines:
        r = QHBoxLayout()
        r.setSpacing(8)
        r.addWidget(label("•"), 0, Qt.AlignTop)
        r.addWidget(label(t, wrap=True), 1)
        l.addLayout(r)
    return w


class InfoPage(Page):
    def __init__(self, ctl, theme):
        super().__init__(ctl, tr("Ασφάλεια και πληροφορίες", "Safety and information"), theme)
        f, l = card()
        l.addWidget(label(tr("Ασφαλής ακρόαση", "Safe listening"), "H2"))
        l.addWidget(bullets(safety_points()))
        l.addWidget(source_link(30, theme))
        self.lay.addWidget(f)

        f, l = card()
        l.addWidget(label(tr("Τύποι ήχου", "Sound types"), "H2"))
        g = QGridLayout()
        g.setHorizontalSpacing(18)
        g.setVerticalSpacing(8)
        g.setColumnStretch(1, 1)
        for i, k in enumerate(KINDS):
            g.addWidget(label(kind_name(k)), i, 0, Qt.AlignTop)
            g.addWidget(label(kind_help(k), wrap=True, muted=True), i, 1)
        l.addLayout(g)
        self.lay.addWidget(f)

        f, l = card()
        l.addWidget(label(tr("Όροι των μελετών", "Terms used in the studies"), "H2"))
        g = QGridLayout()
        g.setHorizontalSpacing(18)
        g.setVerticalSpacing(8)
        g.setColumnStretch(1, 1)
        for i, (k, t) in enumerate((
                ("EEG", tr("Ηλεκτροεγκεφαλογράφημα: καταγραφή των ηλεκτρικών ταλαντώσεων του εγκεφάλου.",
                           "Electroencephalogram: a recording of the brain's electrical oscillations.")),
                ("ASSR", tr("Μετρήσιμη απόκριση του εγκεφάλου σε ήχο που επαναλαμβάνεται ή πάλλεται.",
                            "Measurable brain response to a repeating or pulsating sound.")),
                ("ABR", tr("Απόκριση του εγκεφαλικού στελέχους σε σύντομους ήχους. Χρησιμοποιείται σε εξετάσεις ακοής.",
                           "Response of the brainstem to short sounds. It is used in hearing tests.")),
                ("EHFA", tr("Εξέταση ακοής πάνω από το σύνηθες όριο των 8 kHz.",
                            "Hearing test above the usual limit of 8 kHz.")),
                ("fMRI", tr("Απεικόνιση μεταβολών που σχετίζονται με τη δραστηριότητα του εγκεφάλου. Δεν είναι θεραπεία.",
                            "Imaging of changes related to brain activity. It is not a therapy.")))):
            g.addWidget(label(k), i, 0, Qt.AlignTop)
            g.addWidget(label(t, wrap=True, muted=True), i, 1)
        l.addLayout(g)
        self.lay.addWidget(f)

        f, l = card()
        l.addWidget(label(tr("Πηγές", "Sources"), "H2"))
        l.addWidget(label(tr(*SOURCES_NOTE), wrap=True, muted=True))
        for n in SOURCES:
            l.addWidget(source_link(n, theme))
        self.lay.addWidget(f)

        f, l = card()
        r = QHBoxLayout()
        ic = label("")
        ic.setPixmap(app_pixmap(48))
        r.addWidget(ic)
        c = QVBoxLayout()
        c.setSpacing(2)
        c.addWidget(label(f"{APP_NAME} {VERSION}", "H2"))
        c.addWidget(label(tr("Ελεύθερο λογισμικό με άδεια GPL-2.0, χωρίς καμία εγγύηση. Η εμφάνιση βασίζεται στο Linux "
                             "Defender. Χρησιμοποιεί Qt (PySide), NumPy και miniaudio. Δεν συνδέεται στο διαδίκτυο.",
                             "Free software under the GPL-2.0 licence, with no warranty. The look is based on Linux "
                             "Defender. It uses Qt (PySide), NumPy and miniaudio. It does not connect to the "
                             "internet."), wrap=True, muted=True))
        r.addLayout(c, 1)
        l.addLayout(r)
        self.lay.addWidget(f)
        self.lay.addStretch(1)


class Welcome(QDialog):
    """Πρώτη εκκίνηση: οδηγίες ασφαλείας."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(APP_NAME)
        self.setMinimumWidth(600)
        l = QVBoxLayout(self)
        l.setContentsMargins(32, 26, 32, 24)
        l.setSpacing(14)
        r = QHBoxLayout()
        ic = label("")
        ic.setPixmap(app_pixmap(52))
        r.addWidget(ic)
        r.addWidget(label(tr("Πριν ξεκινήσετε", "Before you start"), "Hero"), 1)
        l.addLayout(r)
        l.addWidget(bullets(safety_points()))
        l.addStretch(1)
        r = QHBoxLayout()
        r.addStretch(1)
        b = button(tr("Κατάλαβα", "I understand"), "Primary", on_click=self.accept)
        b.setDefault(True)
        r.addWidget(b)
        l.addLayout(r)


def fit_all(root):
    for sb in root.findChildren(QDoubleSpinBox) + root.findChildren(IntSpin):
        fit_field(sb)
