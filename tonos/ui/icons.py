"""Εικονίδια γραμμής. Τα περισσότερα προέρχονται από το Linux Defender (GPL-2.0), τα υπόλοιπα σχεδιάστηκαν εδώ."""
from tonos.qt import QByteArray, QIcon, QPainter, QPixmap, QSize, QSvgRenderer, Qt

_S = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{b}</svg>'

PATHS = {
    "wave": '<path d="M2.5 12c1.6-8 3.2-8 4.8 0s3.2 8 4.7 0 3.2-8 4.8 0 3.1 8 4.7 0"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>',
    "evidence": '<path d="M7 3.5h7l4 4V20a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4.5a1 1 0 0 1 1-1Z"/><path d="M14 3.5V8h4M9 14.5l2.2 2.2L15 12.8"/>',
    "star": '<path d="m12 3.2 2.7 5.6 6.1.8-4.5 4.2 1.1 6-5.4-2.9-5.4 2.9 1.1-6L3.2 9.6l6.1-.8Z"/>',
    "download": '<path d="M12 3.5v11.5M7.5 11 12 15.5 16.5 11"/><path d="M4 17v2a1.5 1.5 0 0 0 1.5 1.5h13A1.5 1.5 0 0 0 20 19v-2"/>',
    "headphones": '<path d="M4 15v-2.5a8 8 0 0 1 16 0V15"/><rect x="3.2" y="14" width="4.3" height="6.5" rx="1.6"/><rect x="16.5" y="14" width="4.3" height="6.5" rx="1.6"/>',
    "volume": '<path d="M4 9.5v5h3.5L12.5 19V5L7.5 9.5Z"/><path d="M16 9a4.2 4.2 0 0 1 0 6M18.6 6.5a8 8 0 0 1 0 11"/>',
    "ear": '<path d="M6.5 9.5a5.5 5.5 0 1 1 11 0c0 3.4-3 4.3-3.6 7-.4 2-1.5 4-3.7 4a3.4 3.4 0 0 1-3.2-2.4"/><path d="M9.7 10a2.4 2.4 0 1 1 3.9 1.9c-1 .8-1.6 1.2-1.6 2.3"/>',
    "settings": '<circle cx="12" cy="12" r="3.1"/><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.5 5.5l1.7 1.7M16.8 16.8l1.7 1.7M5.5 18.5l1.7-1.7M16.8 7.2l1.7-1.7"/>',
    "quick": '<path d="M13 2.5 5 13.5h6.2L10.5 21.5 19 10.2h-6.4Z"/>',
    "update": '<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20 4v4.3h-4.3"/>',
    "schedule": '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 9.5h17M8 3v4M16 3v4"/><path d="M12 12.5v3l2 1.2"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "folder": '<path d="M3.5 6.5a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2Z"/>',
    "file": '<path d="M7 3.5h7l4 4V20a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4.5a1 1 0 0 1 1-1Z"/><path d="M14 3.5V8h4"/>',
    "trash": '<path d="M4.5 6.5h15M9.5 6.5V4h5v2.5M6.5 6.5l1 14h9l1-14"/>',
    "restore": '<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4.3h4.3"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "play": '<path d="M7 4.5 19 12 7 19.5Z"/>',
    "stop": '<rect x="6" y="6" width="12" height="12" rx="1.5"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.8h.01"/>',
    "warning": '<path d="M12 3.5 21.5 20h-19Z"/><path d="M12 10v4.5M12 17.3h.01"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
}


def svg_icon(name: str, color: str = "#c9d1d9", size: int = 24) -> QIcon:
    return QIcon(svg_pixmap(name, color, size))


def svg_pixmap(name: str, color: str = "#c9d1d9", size: int = 24, scale: float = 2.0) -> QPixmap:
    data = _S.format(c=color, b=PATHS.get(name, PATHS["info"]))
    r = QSvgRenderer(QByteArray(data.encode()))
    px = QPixmap(QSize(int(size * scale), int(size * scale)))
    px.fill(Qt.transparent)
    p = QPainter(px)
    r.render(p)
    p.end()
    px.setDevicePixelRatio(scale)
    return px


APP_ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#2fd38a"/><stop offset="1" stop-color="#118a58"/></linearGradient></defs>
<circle cx="128" cy="128" r="116" fill="url(#g)"/>
<path d="M44 128c14-74 28-74 42 0s28 74 42 0 28-74 42 0 28 74 42 0" fill="none" stroke="#ffffff" stroke-width="17"
 stroke-linecap="round"/>
</svg>"""


def _render_app(size: int) -> QPixmap:
    r = QSvgRenderer(QByteArray(APP_ICON_SVG.encode()))
    px = QPixmap(size, size)
    px.fill(Qt.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing)
    r.render(p)
    p.end()
    return px


def app_icon() -> QIcon:
    ic = QIcon()
    for s in (16, 22, 24, 32, 48, 64, 128, 256):
        ic.addPixmap(_render_app(s))
    return ic


def app_pixmap(size=96) -> QPixmap:
    px = _render_app(size * 2)
    px.setDevicePixelRatio(2)
    return px
