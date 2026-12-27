"""Ένα σημείο εισόδου για τη Qt: PySide6 (προεπιλογή) ή PySide2.

Η Qt 6 δεν διατίθεται για Windows 32-bit. Εκεί, και μόνο εκεί, χρησιμοποιείται η Qt 5 μέσω PySide2 με Python 3.10. Ο
υπόλοιπος κώδικας εισάγει τα πάντα από εδώ και είναι κοινός. Για δοκιμή της Qt 5 αλλού αρκεί περιβάλλον χωρίς PySide6.
"""
try:
    import shiboken6 as shiboken
    from PySide6 import QtCore, QtGui, QtSvg, QtWidgets
    QShortcut = QtGui.QShortcut
    QT6 = True
except ImportError:
    import shiboken2 as shiboken
    from PySide2 import QtCore, QtGui, QtSvg, QtWidgets
    QShortcut = QtWidgets.QShortcut
    QT6 = False
    for _c in (QtCore.QEventLoop, QtWidgets.QDialog, QtWidgets.QMessageBox, QtWidgets.QApplication):
        if not hasattr(_c, "exec"):
            _c.exec = _c.exec_
    if not hasattr(QtCore.QSignalBlocker, "__enter__"):
        QtCore.QSignalBlocker.__enter__ = lambda self: self
        QtCore.QSignalBlocker.__exit__ = lambda self, *exc: self.unblock()

BINDING = "PySide6" if QT6 else "PySide2"


def before_app():
    """Καλείται πριν δημιουργηθεί η QApplication. Στη Qt 6 η υψηλή ανάλυση είναι πάντα ενεργή, στη Qt 5 όχι."""
    if not QT6:
        QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling)
        QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps)
        QtGui.QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
            QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)


QBuffer, QByteArray, QEventLoop, QIODevice = QtCore.QBuffer, QtCore.QByteArray, QtCore.QEventLoop, QtCore.QIODevice
QLocale, QObject, QPointF, QRect = QtCore.QLocale, QtCore.QObject, QtCore.QPointF, QtCore.QRect
QSignalBlocker, QSize, QStandardPaths = QtCore.QSignalBlocker, QtCore.QSize, QtCore.QStandardPaths
QThread, QTimer, QUrl, Qt, Signal = QtCore.QThread, QtCore.QTimer, QtCore.QUrl, QtCore.Qt, QtCore.Signal

QColor, QDesktopServices, QIcon, QKeySequence = QtGui.QColor, QtGui.QDesktopServices, QtGui.QIcon, QtGui.QKeySequence
QPainter, QPen, QPixmap, QValidator = QtGui.QPainter, QtGui.QPen, QtGui.QPixmap, QtGui.QValidator
QFont, QFontDatabase, QFontInfo, QFontMetrics = QtGui.QFont, QtGui.QFontDatabase, QtGui.QFontInfo, QtGui.QFontMetrics
QSvgRenderer = QtSvg.QSvgRenderer

QAbstractSpinBox, QApplication, QComboBox = QtWidgets.QAbstractSpinBox, QtWidgets.QApplication, QtWidgets.QComboBox
QDialog, QDoubleSpinBox, QFileDialog = QtWidgets.QDialog, QtWidgets.QDoubleSpinBox, QtWidgets.QFileDialog
QFrame, QGridLayout, QHBoxLayout, QLabel = QtWidgets.QFrame, QtWidgets.QGridLayout, QtWidgets.QHBoxLayout, QtWidgets.QLabel
QLineEdit, QListWidget, QListWidgetItem = QtWidgets.QLineEdit, QtWidgets.QListWidget, QtWidgets.QListWidgetItem
QMainWindow, QMessageBox, QProgressBar = QtWidgets.QMainWindow, QtWidgets.QMessageBox, QtWidgets.QProgressBar
QPushButton, QScrollArea, QSizePolicy = QtWidgets.QPushButton, QtWidgets.QScrollArea, QtWidgets.QSizePolicy
QSlider, QSpinBox, QStackedWidget, QStyle = QtWidgets.QSlider, QtWidgets.QSpinBox, QtWidgets.QStackedWidget, QtWidgets.QStyle
QStyleOptionSpinBox, QVBoxLayout, QWidget = QtWidgets.QStyleOptionSpinBox, QtWidgets.QVBoxLayout, QtWidgets.QWidget
