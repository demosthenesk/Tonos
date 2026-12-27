"""Κύριο παράθυρο: πλαϊνή μπάρα και σελίδες. Η διάταξη ακολουθεί το Linux Defender (GPL-2.0)."""
from tonos.qt import (QApplication, QHBoxLayout, QKeySequence, QLabel, QMainWindow, QPushButton, QShortcut,
                      QStackedWidget, QTimer, QVBoxLayout, QWidget, Qt, shiboken)

from tonos import APP_NAME, VERSION
from tonos.i18n import tr
from tonos.texts import headline, high_tone_question
from tonos.ui.icons import app_icon, app_pixmap, svg_icon
from tonos.ui.pages import (CataloguePage, EvidencePage, ExportPage, InfoPage, MinePage, PlayerPage,
                            SettingsPage, ask, fit_all, tell)
from tonos.ui.style import THEMES, color, load_fonts, stylesheet
from tonos.ui.widgets import label


def nav_items():
    return [("player", tr("Αναπαραγωγή", "Player"), "wave"), ("catalogue", tr("Κατάλογος", "Catalogue"), "list"),
            ("evidence", tr("Τεκμηρίωση", "Evidence"), "evidence"),
            ("mine", tr("Οι συχνότητές μου", "My frequencies"), "star"), ("export", tr("Εξαγωγή WAV", "WAV export"),
                                                                       "download"),
            ("settings", tr("Ρυθμίσεις", "Settings"), "settings"),
            ("info", tr("Ασφάλεια", "Safety"), "ear")]


class _Pages(dict):
    """Κάθε σελίδα χτίζεται όταν ζητηθεί πρώτη φορά. Έτσι η αλλαγή γλώσσας είναι άμεση και η διεπαφή δεν κρατά
    απασχολημένη την Python τόσο ώστε να καθυστερήσει το νήμα του ήχου."""

    def __init__(self, make):
        super().__init__()
        self._make = make

    def __missing__(self, key):
        page = self[key] = self._make(key)
        return page


class MainWindow(QMainWindow):
    def __init__(self, ctl):
        super().__init__()
        self.ctl = ctl
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(app_icon())
        self.setMinimumSize(960, 640)
        self.resize(1180, 780)
        self.memory = {}
        self.current = "player"
        self.build()
        ctl.specChanged.connect(self._spec)
        ctl.stateChanged.connect(self._state)
        ctl.tick.connect(self._tick)
        ctl.volumeChanged.connect(lambda: [p._sync_volume() for p in self._built("player")])
        ctl.userPresetsChanged.connect(self._user_presets)
        ctl.exportChanged.connect(lambda: [p.sync_export() for p in self._built("export")])
        ctl.confirm_high = lambda: ask(self, high_tone_question(), tr("Κατάλαβα", "I understand"), danger=True)
        ctl.failed.connect(lambda m: tell(self, m))
        QShortcut(QKeySequence("Ctrl+Space"), self).activated.connect(ctl.toggle)
        QShortcut(QKeySequence("Escape"), self).activated.connect(ctl.stop)

    @property
    def theme(self):
        t = self.ctl.settings.get("theme", "dark")
        return t if t in THEMES else "dark"

    def build(self):
        """Χτίζει όλη τη διεπαφή στην τρέχουσα γλώσσα και θέμα. Ο ήχος ζει στον Controller και δεν αγγίζεται."""
        load_fonts()
        theme = self.theme
        old = self.takeCentralWidget()
        if old is not None:
            # Διαγράφεται πρώτα: αλλιώς η Qt εφαρμόζει το νέο stylesheet και σε όσα στοιχεία πρόκειται να χαθούν.
            shiboken.delete(old)
        app, css = QApplication.instance(), stylesheet(theme)
        if app.styleSheet() != css:
            app.setStyleSheet(css)
        root = QWidget()
        h = QHBoxLayout(root)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        side = QWidget()
        side.setObjectName("Sidebar")
        side.setFixedWidth(232)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 18, 14, 14)
        sl.setSpacing(4)
        brand = QHBoxLayout()
        ic = QLabel()
        ic.setPixmap(app_pixmap(36))
        brand.addWidget(ic)
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(label(APP_NAME, "Brand"))
        col.addWidget(label(tr("Ακουστικές συχνότητες", "Acoustic frequencies"), "BrandSub"))
        brand.addLayout(col, 1)
        sl.addLayout(brand)
        sl.addSpacing(20)
        self.nav = {}
        for key, text, icon in nav_items():
            b = QPushButton("   " + text)
            b.setObjectName("Nav")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=key: self.go(k))
            sl.addWidget(b)
            self.nav[key] = (b, icon)
        sl.addStretch(1)
        self.side_status = label("", "BrandSub", wrap=True)
        sl.addWidget(self.side_status)
        sl.addWidget(label(tr("Έκδοση ", "Version ") + VERSION, "BrandSub"))
        h.addWidget(side)

        self.stack = QStackedWidget()
        self.stack.setObjectName("Content")
        h.addWidget(self.stack, 1)
        self.pages = _Pages(self._make_page)
        self.setCentralWidget(root)
        self._side()
        self.go(self.current)

    def _make_page(self, key):
        ctl, theme = self.ctl, self.theme
        if key == "player":
            page = PlayerPage(ctl, theme)
            page.openCatalogue.connect(lambda: self.go("catalogue"))
            page.evidence.gradeClicked.connect(self.explain)
            page.fill_presets()
        elif key == "catalogue":
            page = CataloguePage(ctl, theme, self.memory)
            page.evidence.gradeClicked.connect(self.explain)
            page.loaded.connect(lambda: self.go("player"))
        elif key == "evidence":
            page = EvidencePage(ctl, theme)
            page.showGrade.connect(self.show_grade)
        elif key == "mine":
            page = MinePage(ctl, theme)
            page.loaded.connect(lambda: self.go("player"))
        elif key == "export":
            page = ExportPage(ctl, theme)
        elif key == "settings":
            page = SettingsPage(ctl, theme)
            # Αναβολή: το ξαναχτίσιμο διαγράφει τη σελίδα που στέλνει το σήμα.
            page.appearanceChanged.connect(lambda: QTimer.singleShot(0, self.build))
        else:
            page = InfoPage(ctl, theme)
        self.stack.addWidget(page)
        fit_all(page)
        page.sync()
        return page

    def _built(self, *keys):
        return [self.pages[k] for k in keys if k in self.pages]

    def go(self, key):
        self.current = key
        self.stack.setCurrentWidget(self.pages[key])
        for k, (b, icon) in self.nav.items():
            b.setChecked(k == key)
            b.setIcon(svg_icon(icon, color(self.theme, "accent" if k == key else "muted")))

    def explain(self, grade):
        """Από το σήμα ενός βαθμού στην εξήγησή του."""
        self.go("evidence")
        self.pages["evidence"].open_grade(grade)

    def show_grade(self, grade):
        self.go("catalogue")
        self.pages["catalogue"].show_grade(grade)

    def _spec(self):
        for p in self._built("player", "export"):
            p.sync()
        self._side()

    def _state(self):
        for p in self._built("player"):
            p.sync_state()
        self._side()

    def _tick(self):
        for p in self._built("player"):
            p.tick()

    def _user_presets(self):
        for p in self._built("player"):
            p.fill_presets()
            p.sync()
        for p in self._built("mine"):
            p.fill()

    def _side(self):
        self.side_status.setText(tr("Παίζει: ", "Playing: ") + headline(self.ctl.spec)
                                 if self.ctl.state == "playing" else "")

    def closeEvent(self, e):
        if self.ctl.export and not ask(self, tr("Η εξαγωγή WAV δεν έχει τελειώσει. Να ακυρωθεί και να κλείσει το "
                                                "πρόγραμμα;",
                                                "The WAV export has not finished. Cancel it and close the program?"),
                                       tr("Κλείσιμο", "Close"), tr("Συνέχεια εξαγωγής", "Keep exporting"), danger=True):
            e.ignore()
            return
        self.ctl.shutdown()
        e.accept()
