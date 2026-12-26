"""Φτιάχνει το portable .zip: ένας φάκελος με το Tonos.exe, την Python και όλες τις βιβλιοθήκες ήδη ξεδιπλωμένες.

    python make_zip.py ΦΑΚΕΛΟΣ_PYINSTALLER ΑΡΧΕΙΟ.zip [xp]
"""
import sys
import zipfile
from pathlib import Path

NOTE = """Tonos - portable

ENGLISH
1. Extract the whole zip first. Do not open Tonos.exe from inside the zip.
   The folder must be on a local drive, such as C:, or a USB stick. Tonos may not open from a shared or network folder.
2. Open Tonos.exe in the extracted folder.
If it does not start, run Tonos-debug.bat. It writes the reason to Tonos-log.txt.
Python and every library it needs are in the _internal folder. Keep it next to Tonos.exe.
Your settings and frequencies are saved in the Tonos-data folder. To move Tonos, move the whole folder.

ΕΛΛΗΝΙΚΑ
1. Αποσυμπιέστε πρώτα ολόκληρο το zip. Μην ανοίγετε το Tonos.exe μέσα από το zip.
   Ο φάκελος πρέπει να είναι σε τοπικό δίσκο, π.χ. στον C:, ή σε USB. Από κοινόχρηστο φάκελο ή φάκελο δικτύου μπορεί να
   μην ανοίξει.
2. Ανοίξτε το Tonos.exe στον φάκελο που δημιουργήθηκε.
Αν δεν ξεκινά, τρέξτε το Tonos-debug.bat. Γράφει την αιτία στο Tonos-log.txt.
Η Python και όλες οι βιβλιοθήκες που χρειάζεται είναι στον φάκελο _internal. Κρατήστε τον δίπλα στο Tonos.exe.
Οι ρυθμίσεις και οι συχνότητές σας αποθηκεύονται στον φάκελο Tonos-data. Για να μεταφέρετε το Tonos, μεταφέρετε ολόκληρο
τον φάκελο.
"""

XP = (("Tonos - portable\n", "Tonos - portable, Windows XP SP3 (32-bit)\n"),
      ("Python and every library it needs are in the _internal folder. Keep it next to Tonos.exe.",
       "Python and every library it needs are next to Tonos.exe. Keep all the files together."),
      ("Η Python και όλες οι βιβλιοθήκες που χρειάζεται είναι στον φάκελο _internal. Κρατήστε τον δίπλα στο Tonos.exe.",
       "Η Python και όλες οι βιβλιοθήκες που χρειάζεται είναι δίπλα στο Tonos.exe. Κρατήστε όλα τα αρχεία μαζί."))

src, out = Path(sys.argv[1]), Path(sys.argv[2])
if sys.argv[3:] == ["xp"]:
    for old, new in XP:
        assert NOTE.count(old) == 1, old
        NOTE = NOTE.replace(old, new)
assert (src / "Tonos.exe").is_file() and list(src.rglob("python3?*.dll")), f"incomplete: {src}"
assert not (src / "Tonos-data").exists(), "Tonos-data from a test run must not be shipped"
tmp = out.with_suffix(".part")
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.writestr(f"{out.stem}/README.txt", ("\ufeff" + NOTE).replace("\n", "\r\n").encode("utf-8"))
    z.write(Path(__file__).with_name("Tonos-debug.bat"), f"{out.stem}/Tonos-debug.bat")
    for f in sorted(src.rglob("*")):
        if f.is_file() and f.name not in ("Tonos-log.txt", "Tonos-error.txt"):
            z.write(f, f"{out.stem}/{f.relative_to(src).as_posix()}")
with zipfile.ZipFile(tmp) as z:
    assert z.testzip() is None
    print(f"{out.name}: {len(z.namelist())} files")
tmp.replace(out)
