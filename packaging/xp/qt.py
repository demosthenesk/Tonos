"""Αντικαθιστά το tonos/qt.py στο πακέτο για Windows XP: Qt 4.8 μέσω PySide 1.2.4, με όσα της λείπουν από τη Qt 5."""
from PySide import QtCore, QtGui, QtSvg, shiboken

QT6 = False
BINDING = "PySide"
QtWidgets = QtGui
if not hasattr(QtCore, "qVersion"):
    QtCore.qVersion = lambda: QtCore.__version__


def before_app():
    pass


def _add(cls, name, function):
    if not hasattr(cls, name):
        setattr(cls, name, function)


for _c in (QtCore.QEventLoop, QtGui.QDialog, QtGui.QMessageBox):
    _add(_c, "exec", _c.exec_)
_add(QtGui.QFontMetrics, "horizontalAdvance", lambda self, text: self.width(text))
_add(QtGui.QComboBox, "currentData", lambda self: self.itemData(self.currentIndex()))
_add(QtGui.QLineEdit, "setClearButtonEnabled", lambda self, on: None)
_add(QtGui.QWidget, "grab", lambda self: QtGui.QPixmap.grabWidget(self))


def _take_central(self):
    w = self.centralWidget()
    if w is not None:
        w.setParent(None)
    return w


_add(QtGui.QMainWindow, "takeCentralWidget", _take_central)


class QApplication(QtGui.QApplication):
    def setStyle(self, style):
        QtGui.QApplication.setStyle("Plastique" if style == "Fusion" else style)

    def setDesktopFileName(self, name):
        pass

    def exec(self):
        return self.exec_()


class QSignalBlocker:
    def __init__(self, obj):
        self._obj, self._before = obj, obj.blockSignals(True)

    def unblock(self):
        if self._obj is not None:
            self._obj.blockSignals(self._before)
            self._obj = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.unblock()

    def __del__(self):
        self.unblock()


class QStandardPaths:
    MusicLocation = QtGui.QDesktopServices.MusicLocation

    @staticmethod
    def writableLocation(kind):
        return QtGui.QDesktopServices.storageLocation(kind)


QBuffer, QByteArray, QEventLoop, QIODevice = QtCore.QBuffer, QtCore.QByteArray, QtCore.QEventLoop, QtCore.QIODevice
QLocale, QObject, QPointF, QRect = QtCore.QLocale, QtCore.QObject, QtCore.QPointF, QtCore.QRect
QSize, QThread, QTimer, QUrl = QtCore.QSize, QtCore.QThread, QtCore.QTimer, QtCore.QUrl
Qt, Signal = QtCore.Qt, QtCore.Signal
QSvgRenderer = QtSvg.QSvgRenderer
for _name in ("QColor QDesktopServices QFont QFontDatabase QFontInfo QFontMetrics QIcon QKeySequence QPainter QPen "
              "QPixmap QValidator QShortcut QAbstractSpinBox "
              "QComboBox QDialog QDoubleSpinBox QFileDialog QFrame QGridLayout QHBoxLayout QLabel QLineEdit QListWidget "
              "QListWidgetItem QMainWindow QMessageBox QProgressBar QPushButton QScrollArea QSizePolicy QSlider QSpinBox "
              "QStackedWidget QStyle QStyleOptionSpinBox QVBoxLayout QWidget").split():
    globals()[_name] = getattr(QtGui, _name)
