#!/usr/bin/env bash
# Χτίζει το ../Releases/<έκδοση>/Tonos-<έκδοση>-winxp-x86-portable.zip, για Windows XP SP3, από Linux με Wine.
# Χρησιμοποιεί Python 3.4 και Qt 4.8, τις τελευταίες για XP. Ο κώδικας είναι ο ίδιος: τον μετατρέπει το xp/convert.py.
# Το Wine τρέχει σε δικό του, απομονωμένο prefix. Δεν χρειάζεται sudo.
# Θέλει: wine32, 7z, cabextract, curl, unzip, python3 με το pefile (ή PEFILE_PYTHON=/διαδρομή/python).
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${WORK:-$SRC/build/wine-xp}"
VERSION="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$SRC/tonos/__init__.py")"
OUT="${OUT:-$SRC/../Releases/$VERSION}"
NAME="Tonos-$VERSION-winxp-x86-portable.zip"
if [ -e "$OUT/$NAME" ]; then
  echo "Υπάρχει ήδη: $OUT/$NAME. Αλλάξτε το VERSION ή μετακινήστε το αρχείο." >&2
  exit 1
fi
mkdir -p "$WORK/dl" "$OUT"
export WINEPREFIX="$WORK/prefix" WINEARCH=win32 WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml,winemenubuilder.exe="
exec </dev/null > >(cat) 2>&1
trap 'wineserver -k 2>/dev/null || true' EXIT

# όνομα, sha256, διεύθυνση
fetch() {
  [ -f "$WORK/dl/$1" ] || curl -fsSL -o "$WORK/dl/$1" "$3"
  echo "$2  $WORK/dl/$1" | sha256sum -c --quiet -
}
while read -r file sum url; do
  [ -n "$file" ] && fetch "$file" "$sum" "$url"
done < "$SRC/packaging/xp/downloads.txt"

PYDIR="$WORK/python"
if [ ! -f "$PYDIR/ready" ]; then
  rm -rf "$PYDIR"
  python3 "$SRC/packaging/unpack_msi.py" "$WORK/dl/python-3.4.4.msi" "$PYDIR"
  cp "$PYDIR"/Win/System/msvc?100.dll "$PYDIR/"
  for w in "$WORK"/dl/*.whl; do unzip -qo "$w" -d "$PYDIR/Lib/site-packages"; done
  for t in "$WORK"/dl/*.tar.gz; do
    rm -rf "$WORK/sdist"; mkdir "$WORK/sdist"; tar xzf "$t" -C "$WORK/sdist"
    case "$t" in
      *future*) cp -r "$WORK"/sdist/*/src/future "$WORK"/sdist/*/src/past "$PYDIR/Lib/site-packages/" ;;
      *pefile*) cp -r "$WORK"/sdist/*/pefile.py "$WORK"/sdist/*/peutils.py "$WORK"/sdist/*/ordlookup "$PYDIR/Lib/site-packages/" ;;
      *PyInstaller*) cp -r "$WORK"/sdist/*/PyInstaller "$WORK"/sdist/*/PyInstaller.egg-info "$PYDIR/Lib/site-packages/" ;;
      *pycparser*) cp -r "$WORK"/sdist/*/pycparser "$PYDIR/Lib/site-packages/" ;;
    esac
  done
  touch "$PYDIR/ready"
fi
wineboot -i
wine winecfg -v winxp

echo ">> μετατροπή σε Python 3.4 και PyInstaller"
BUILD="$WINEPREFIX/drive_c/tonos"
rm -rf "$BUILD"
mkdir -p "$BUILD"
python3 "$SRC/packaging/xp/convert.py" "$SRC" "$BUILD"
cp "$SRC/packaging/xp/tonos_xp.spec" "$SRC/packaging/tonos.ico" "$SRC/LICENSE" "$BUILD/"
( cd "$BUILD" && wine "$PYDIR/python.exe" -m compileall -q . && \
  wine "$PYDIR/python.exe" -m PyInstaller --noconfirm --distpath dist --workpath pyi tonos_xp.spec )
python3 "$SRC/packaging/check_arch.py" "$BUILD/dist/Tonos/Tonos.exe" win-x86
"${PEFILE_PYTHON:-python3}" "$SRC/packaging/check_dlls.py" "$BUILD/dist/Tonos" win-xp
python3 "$SRC/packaging/make_zip.py" "$BUILD/dist/Tonos" "$WORK/$NAME" xp

echo ">> αυτοέλεγχος του zip σε Wine, ρυθμισμένο ως Windows XP"
rm -rf "$WORK/report" "$WORK/unzipped"
unzip -q "$WORK/$NAME" -d "$WORK/unzipped"
# Όπως με διπλό κλικ: μέσω του start και χωρίς κανάλια εξόδου. Από τερματικό κρύβονται σφάλματα του παραθυρικού .exe.
timeout 90 wine start /wait "$(winepath -w "$WORK/unzipped/${NAME%.zip}/Tonos.exe")" \
  --self-test --report "$(winepath -w "$WORK")\\report" <&- >&- 2>&- || true
if ! grep -q '^ "ok": true' "$WORK/report/report.json"; then
  cat "$WORK/unzipped/${NAME%.zip}/Tonos-error.txt" "$WORK/report/report.json" || true
  exit 1
fi
cat "$WORK/report/report.json"; echo
mv -n "$WORK/$NAME" "$OUT/$NAME"
python3 "$SRC/packaging/checksums.py" "$OUT/$NAME"
