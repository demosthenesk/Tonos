"""Χρώματα και Qt stylesheet (σκούρο και φωτεινό). Προσαρμογή από το Linux Defender (GPL-2.0)."""
import sys
from pathlib import Path

from tonos.controller import config_dir, portable_dir
from tonos.qt import QFont, QFontDatabase, QFontInfo, QFontMetrics

THEMES = {
    "dark": {
        "bg": "#14171c", "side": "#0e1014", "card": "#1c2027", "card2": "#232832", "line": "#2b313b",
        "text": "#e6eaef", "muted": "#8d97a3", "accent": "#2fd38a", "accent_text": "#062016",
        "blue": "#4c9dff", "warn": "#ffc24b", "risk": "#ff6a6a", "hover": "#262c36", "sel": "#1f3a2e",
        "input": "#11141a",
    },
    "light": {
        "bg": "#f3f5f8", "side": "#ffffff", "card": "#ffffff", "card2": "#f6f8fb", "line": "#e1e6ec",
        "text": "#16202b", "muted": "#5f6b78", "accent": "#16a56b", "accent_text": "#ffffff",
        "blue": "#1f6fe0", "warn": "#c77a00", "risk": "#d42e37", "hover": "#eef2f6", "sel": "#dff4ea",
        "input": "#ffffff",
    },
}

# Η γραμματοσειρά έρχεται μαζί με το πρόγραμμα: σε σύστημα χωρίς ελληνικά γράμματα θα φαίνονταν κουτάκια.
FONT = "Liberation Sans"
FONT_FILES = ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")
# Κάθε χαρακτήρας των κειμένων του προγράμματος πέρα από το ASCII. Το tests/test_fonts.py βρίσκει όποιον λείπει από εδώ.
CHARS = ("ΆΈΉΊΌΎΏΐΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩΪΫάέήίΰαβγδεζηθικλμνξοπρςστυφχψωϊϋόύώ"
         "§«±²·»ØóÓ–—’“”•…−\u00a0")
_loaded = []


def load_fonts():
    """Μία φορά, αφού υπάρχει QApplication. Επιστρέφει τις οικογένειες που φορτώθηκαν."""
    if not _loaded:
        folder = Path(sys._MEIPASS) / "fonts" if getattr(sys, "frozen", False) else Path(__file__).parent.parent / "fonts"
        for name in FONT_FILES:
            _loaded.extend(QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(str(folder / name))))
    return _loaded


def missing_chars():
    """Χαρακτήρες που δεν μπορεί να δείξει η γραμματοσειρά του προγράμματος, σε κανονικά και έντονα."""
    out = []
    for bold in (False, True):
        f = QFont(FONT)
        f.setBold(bold)
        if QFontInfo(f).family() != FONT:
            return [QFontInfo(f).family()]
        m = QFontMetrics(f)
        out += [c for c in CHARS + "".join(map(chr, range(33, 127))) if not m.inFont(c)]
    return out


ASSETS = None                                # το ορίζει μόνο το πακετάρισμα


def _asset(name: str, body: str) -> str:
    """Γράφει ένα μικρό SVG και επιστρέφει διαδρομή κατάλληλη για Qt stylesheet."""
    # Στο portable υπάρχουν ήδη μέσα στο πακέτο (packaging/tonos.spec), ώστε να φαίνονται και σε φάκελο χωρίς εγγραφή.
    d = ASSETS or (Path(sys._MEIPASS) if portable_dir() else config_dir()) / "theme"
    p = d / f"{name}.svg"
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{body}</svg>'
    try:
        if not p.exists() or p.read_text(encoding="utf-8") != svg:
            d.mkdir(parents=True, exist_ok=True)
            p.write_text(svg, encoding="utf-8")
    except OSError:
        pass                                 # χωρίς εικονίδιο βέλους, η εφαρμογή λειτουργεί κανονικά
    return p.as_posix()


def _arrow_svg(direction: str, color: str) -> str:
    path = "M3 10l5-5 5 5" if direction == "up" else "M3 6l5 5 5-5"
    return _asset(f"arrow-{direction}-{color.strip('#')}",
                  f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" '
                  'stroke-linejoin="round"/>')


# width reserved on the right of number/time fields for the up/down buttons (also used by fit_field)
SPIN_BUTTON_W = 22


def stylesheet(name: str) -> str:
    t = THEMES.get(name, THEMES["dark"])
    up, down = _arrow_svg("up", t["muted"]), _arrow_svg("down", t["muted"])
    up_h, down_h = _arrow_svg("up", t["text"]), _arrow_svg("down", t["text"])
    bw = SPIN_BUTTON_W
    return f"""
* {{ font-family: "{FONT}", "Segoe UI", "Tahoma", sans-serif; font-size: 10pt; color: {t['text']}; }}
QMainWindow, QDialog, #Content {{ background: {t['bg']}; }}
QWidget#Sidebar {{ background: {t['side']}; border-right: 1px solid {t['line']}; }}
QLabel#Brand {{ font-size: 15pt; font-weight: 700; letter-spacing: .5px; }}
QLabel#BrandSub {{ color: {t['muted']}; font-size: 8pt; }}
QPushButton#Nav {{ text-align: left; padding: 10px 14px; border: none; border-radius: 8px;
    background: transparent; color: {t['muted']}; font-weight: 600; }}
QPushButton#Nav:hover {{ background: {t['hover']}; color: {t['text']}; }}
QPushButton#Nav:checked {{ background: {t['sel']}; color: {t['text']}; }}
QLabel#Badge {{ background: {t['risk']}; color: white; border-radius: 8px; padding: 0 5px;
    font-size: 8pt; font-weight: 700; min-width: 8px; }}
QLabel#PageTitle {{ font-size: 18pt; font-weight: 700; }}
QLabel#H2 {{ font-size: 12.5pt; font-weight: 700; }}
QLabel#Muted, QLabel[muted="true"] {{ color: {t['muted']}; }}
QLabel#Hero {{ font-size: 20pt; font-weight: 800; }}
QFrame#Card {{ background: {t['card']}; border: 1px solid {t['line']}; border-radius: 12px; }}
QFrame#Card2 {{ background: {t['card2']}; border: 1px solid {t['line']}; border-radius: 10px; }}
QFrame#Tile {{ background: {t['card']}; border: 1px solid {t['line']}; border-radius: 12px; }}
QFrame#Tile:hover {{ border-color: {t['accent']}; }}
QFrame#Sep {{ background: {t['line']}; max-height: 1px; min-height: 1px; }}
QPushButton {{ background: {t['card2']}; border: 1px solid {t['line']}; border-radius: 8px;
    padding: 7px 14px; font-weight: 600; }}
QPushButton:hover {{ background: {t['hover']}; }}
QPushButton:disabled {{ color: {t['muted']}; }}
QPushButton#Primary {{ background: {t['accent']}; color: {t['accent_text']}; border: none; }}
QPushButton#Primary:hover {{ background: {t['accent']}; border: 1px solid {t['text']}; }}
QPushButton#Danger {{ background: transparent; color: {t['risk']}; border: 1px solid {t['risk']}; }}
QPushButton#Link {{ background: transparent; border: none; color: {t['blue']}; padding: 2px 0; text-align: left; }}
QPushButton#Link:hover {{ text-decoration: underline; }}
QLineEdit, QSpinBox, QComboBox, QDoubleSpinBox, QPlainTextEdit {{ background: {t['input']}; border: 1px solid {t['line']};
    border-radius: 7px; padding: 5px 8px; selection-background-color: {t['accent']}; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-origin: border; subcontrol-position: top right; width: {bw}px;
    border: none; border-left: 1px solid {t['line']}; border-top-right-radius: 7px; background: transparent; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-origin: border; subcontrol-position: bottom right;
    width: {bw}px; border: none; border-left: 1px solid {t['line']}; border-bottom-right-radius: 7px;
    background: transparent; }}
QSpinBox::up-button:hover, QSpinBox::down-button:hover, QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {{
    background: {t['card2']}; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{up}"); width: 10px; height: 10px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{down}"); width: 10px; height: 10px; }}
QSpinBox::up-arrow:hover, QDoubleSpinBox::up-arrow:hover {{ image: url("{up_h}"); }}
QSpinBox::down-arrow:hover, QDoubleSpinBox::down-arrow:hover {{ image: url("{down_h}"); }}
QSpinBox::up-arrow:off, QSpinBox::down-arrow:off, QDoubleSpinBox::up-arrow:off, QDoubleSpinBox::down-arrow:off,
QSpinBox::up-arrow:disabled, QSpinBox::down-arrow:disabled {{ image: none; }}
QComboBox {{ padding-right: {bw + 6}px; }}
QComboBox::drop-down {{ subcontrol-origin: border; subcontrol-position: center right; width: {bw}px; border: none;
    border-left: 1px solid {t['line']}; border-top-right-radius: 7px; border-bottom-right-radius: 7px;
    background: transparent; }}
QComboBox::drop-down:hover {{ background: {t['card2']}; }}
QComboBox::down-arrow {{ image: url("{down}"); width: 10px; height: 10px; }}
QComboBox::down-arrow:hover, QComboBox::down-arrow:on {{ image: url("{down_h}"); }}
QComboBox::down-arrow:disabled {{ image: url("{down}"); }}
QComboBox QAbstractItemView {{ background: {t['card']}; border: 1px solid {t['line']}; selection-background-color: {t['sel']}; }}
QSlider::groove:horizontal {{ height: 6px; background: {t['line']}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {t['accent']}; border-radius: 3px; }}
QSlider::sub-page:horizontal:disabled {{ background: {t['muted']}; }}
QSlider::handle:horizontal {{ width: 18px; height: 18px; margin: -6px 0; border-radius: 9px; background: #ffffff;
    border: 1px solid {t['muted']}; }}
QSlider::handle:horizontal:hover, QSlider::handle:horizontal:focus {{ border: 2px solid {t['accent']}; }}
QPushButton:focus, QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QListWidget:focus {{
    border: 1px solid {t['accent']}; }}
QPushButton#Play {{ background: {t['accent']}; color: {t['accent_text']}; border: none; border-radius: 10px;
    font-size: 12pt; font-weight: 700; padding: 12px 22px; }}
QPushButton#Play:hover, QPushButton#Play:focus {{ border: 2px solid {t['text']}; padding: 10px 20px; }}
QPushButton#Halt {{ background: transparent; color: {t['risk']}; border: 2px solid {t['risk']}; border-radius: 10px;
    font-size: 12pt; font-weight: 700; padding: 10px 20px; }}
QPushButton#Halt:hover {{ background: {t['hover']}; }}
QLabel#Freq {{ font-size: 30pt; font-weight: 800; color: {t['accent']}; }}
QLabel#Warn {{ color: {t['warn']}; }}
QLabel#Grade {{ background: {t['card2']}; border: 1px solid {t['line']}; border-radius: 7px; padding: 3px 9px;
    font-weight: 700; }}
QPushButton#Grade {{ background: {t['card2']}; border: 1px solid {t['line']}; border-radius: 7px; padding: 3px 11px;
    font-weight: 700; }}
QPushButton#Grade:hover {{ background: {t['hover']}; }}
QPushButton#Grade:focus {{ border: 1px solid {t['accent']}; }}
QProgressBar {{ background: {t['card2']}; border: none; border-radius: 5px; height: 10px; text-align: center; color: transparent; }}
QProgressBar::chunk {{ background: {t['accent']}; border-radius: 5px; }}
QTabWidget::pane {{ border: none; }}
QTabBar::tab {{ background: transparent; color: {t['muted']}; padding: 9px 16px; border: none;
    border-bottom: 2px solid transparent; font-weight: 600; }}
QTabBar::tab:selected {{ color: {t['text']}; border-bottom: 2px solid {t['accent']}; }}
QTabBar::tab:hover {{ color: {t['text']}; }}
QTreeWidget, QListWidget, QTableWidget {{ background: {t['card']}; border: 1px solid {t['line']}; border-radius: 10px;
    alternate-background-color: {t['card2']}; outline: 0; }}
QListWidget::item {{ padding: 6px 4px; margin: 2px 4px; border: none; border-radius: 7px; }}
QTreeWidget::item:selected, QListWidget::item:selected, QTableWidget::item:selected {{ background: {t['sel']}; color: {t['text']}; }}
QHeaderView::section {{ background: {t['card2']}; color: {t['muted']}; border: none; border-bottom: 1px solid {t['line']};
    padding: 6px; font-weight: 600; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {t['line']}; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QToolTip {{ background: {t['card']}; color: {t['text']}; border: 1px solid {t['line']}; padding: 6px; }}
QMenu {{ background: {t['card']}; border: 1px solid {t['line']}; padding: 4px; }}
QMenu::item {{ padding: 6px 18px; border-radius: 5px; }}
QMenu::item:selected {{ background: {t['sel']}; }}
"""


def color(theme: str, key: str) -> str:
    return THEMES.get(theme, THEMES["dark"])[key]
