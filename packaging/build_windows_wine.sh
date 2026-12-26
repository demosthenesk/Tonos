#!/usr/bin/env bash
# Χτίζει το ../Releases/<έκδοση>/Tonos-<έκδοση>-win-x64-portable.zip ή win-x86-portable.zip από Linux, με το PyInstaller των Windows σε Wine.
#   packaging/build_windows_wine.sh [x64|x86]        Python 3.8 και Qt 5, ώστε να τρέχει και σε Windows 7
# Το Wine τρέχει σε δικό του, απομονωμένο prefix: το ~/.wine δεν αγγίζεται. Δεν χρειάζεται sudo.
# Θέλει: wine (και wine32 για το x86), curl, unzip, διαδίκτυο. Η δοκιμή σε Wine δεν αντικαθιστά δοκιμή σε πραγματικά Windows.
set -euo pipefail
ARCH="${1:-x64}"
case "$ARCH" in
  x64) NUGET=python; WARCH=win64 ;;
  x86) NUGET=pythonx86; WARCH=win32 ;;
  *) echo "Χρήση: $0 [x64|x86]" >&2; exit 1 ;;
esac
PYVER=3.8.10
SRC="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${WORK:-$SRC/build/wine-$ARCH}"
VERSION="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$SRC/tonos/__init__.py")"
OUT="${OUT:-$SRC/../Releases/$VERSION}"
NAME="Tonos-$VERSION-win-$ARCH-portable.zip"
if [ -e "$OUT/$NAME" ]; then
  echo "Υπάρχει ήδη: $OUT/$NAME. Αλλάξτε το VERSION ή μετακινήστε το αρχείο." >&2
  exit 1
fi
mkdir -p "$WORK" "$OUT"
export WINEPREFIX="$WORK/prefix" WINEARCH="$WARCH" WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml,winemenubuilder.exe="
# Η Python των Windows δεν ξεκινά στο Wine όταν η έξοδος είναι αρχείο («init_sys_streams»), οπότε περνά από σωλήνα.
exec </dev/null > >(cat) 2>&1
trap 'wineserver -k 2>/dev/null || true' EXIT

echo ">> Python $PYVER για Windows $ARCH"
PY="$WORK/python/tools/python.exe"
if [ ! -f "$PY" ]; then
  curl -fsSL -o "$WORK/python.zip" "https://api.nuget.org/v3-flatcontainer/$NUGET/$PYVER/$NUGET.$PYVER.nupkg"
  mkdir -p "$WORK/python"
  unzip -q -o "$WORK/python.zip" -d "$WORK/python"
fi
wineboot -i
wine "$PY" -m ensurepip
wine "$PY" -m pip install -q -r "$(winepath -w "$SRC/requirements-windows.txt")" pyinstaller==6.22.3

echo ">> PyInstaller"
# Αντίγραφο σε διαδρομή χωρίς ελληνικά: ορισμένα εργαλεία των Windows δεν τα χειρίζονται σωστά.
BUILD="$WINEPREFIX/drive_c/tonos"
rm -rf "$BUILD"
mkdir -p "$BUILD"
cp -a "$SRC/tonos" "$SRC/packaging" "$SRC/LICENSE" "$BUILD/"
python3 "$SRC/packaging/get_ucrt.py" "$ARCH" "$WORK/ucrt"
export TONOS_UCRT="$(winepath -w "$WORK/ucrt")"
( cd "$BUILD" && wine "$PY" 'packaging\make_icons.py' && \
  wine "$PY" -m PyInstaller --noconfirm --distpath dist --workpath pyi 'packaging\tonos.spec' )
python3 "$SRC/packaging/check_arch.py" "$BUILD/dist/Tonos/Tonos.exe" "win-$ARCH"
wine "$PY" "$(winepath -w "$SRC/packaging/check_dlls.py")" 'C:\tonos\dist\Tonos' "win-$ARCH"
python3 "$SRC/packaging/make_zip.py" "$BUILD/dist/Tonos" "$WORK/$NAME"

echo ">> αυτοέλεγχος του zip σε Wine (σιωπηλή εικονική έξοδος)"
rm -rf "$WORK/report" "$WORK/unzipped"
unzip -q "$WORK/$NAME" -d "$WORK/unzipped"
# Το όριο χρόνου υπάρχει γιατί ένα σφάλμα εκκίνησης ανοίγει παράθυρο και θα περίμενε για πάντα.
timeout 120 wine "$WORK/unzipped/${NAME%.zip}/Tonos.exe" --self-test --report "$(winepath -w "$WORK")\\report"
cat "$WORK/report/report.json"; echo
mv -n "$WORK/$NAME" "$OUT/$NAME"
python3 "$SRC/packaging/checksums.py" "$OUT/$NAME"
