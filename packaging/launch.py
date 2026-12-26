"""Σημείο εισόδου για το PyInstaller. Αν η εκκίνηση αποτύχει, γράφει την αιτία δίπλα στο πρόγραμμα και τη δείχνει."""
import os
import sys


def report(text):
    path = os.path.join(os.path.dirname(sys.executable), "Tonos-error.txt")
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{sys.version}\n{sys.platform} {getattr(sys, 'getwindowsversion', str)()}\n\n{text}")
        note = path
    except OSError:
        note = ""
    try:
        print(text, file=sys.stderr)
    except Exception:
        pass                                    # χωρίς κονσόλα
    if sys.platform == "win32" and "--self-test" not in sys.argv:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, f"Tonos could not start.\nΤο Tonos δεν μπόρεσε να ξεκινήσει.\n\n"
                                               f"{text[-900:]}\n\n{note}", "Tonos", 0x10)



def trace_crashes():
    """Με διπλό κλικ δεν υπάρχει κονσόλα: το sys.stderr είναι None ή, σε παλιά PyInstaller, αντικείμενο χωρίς fileno."""
    try:
        import faulthandler
        faulthandler.enable()
    except Exception:
        pass


def on_network():
    """Από κοινόχρηστο φάκελο (δίκτυο, VirtualBox) το πρόγραμμα μπορεί να μην ανοίγει ποτέ. True: ο χρήστης θέλει να βγει."""
    if sys.platform != "win32" or "--self-test" in sys.argv:
        return False
    try:
        import ctypes
        folder = os.path.dirname(sys.executable)
        if not folder.startswith("\\\\") and ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(folder[:3])) != 4:
            return False
        text = ("Tonos is in a shared or network folder and may not open from there.\n"
                "Copy the whole folder to a local drive, for example C:, and open it from there.\n\n"
                "Το Tonos βρίσκεται σε κοινόχρηστο φάκελο ή φάκελο δικτύου και μπορεί να μην ανοίξει από εκεί.\n"
                "Αντιγράψτε ολόκληρο τον φάκελο σε τοπικό δίσκο, π.χ. στον C:, και ανοίξτε το από εκεί.\n\n"
                "OK: try anyway / δοκιμή έτσι κι αλλιώς")
        return ctypes.windll.user32.MessageBoxW(None, text, "Tonos", 0x31) == 2
    except Exception:
        return False


if on_network():
    sys.exit(0)
try:
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(sys._MEIPASS)     # το C runtime του πακέτου, για τις βιβλιοθήκες σε υποφακέλους
    trace_crashes()
    from tonos.app import main
    code = main()
except Exception:
    import traceback
    report(traceback.format_exc())
    code = 1
sys.exit(code)
