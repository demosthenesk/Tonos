#!/usr/bin/env bash
# Χτίζει το ../Releases/<έκδοση>/Tonos-<έκδοση>-linux-x86_64.AppImage. Δεν χρειάζεται sudo και δεν εγκαθιστά τίποτε στο σύστημα.
# Θέλει: python3 με venv, curl, διαδίκτυο, και τη βιβλιοθήκη libxcb-cursor0 στο σύστημα που χτίζει.
# Το AppImage τρέχει σε διανομές με glibc ίση ή νεότερη από του συστήματος που το χτίζει. Για παλαιότερες:
#   PYTHON=/διαδρομή/python3 packaging/build_appimage.sh   (σε παλαιότερο σύστημα ή container)
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${WORK:-$SRC/build/linux}"
PYTHON="${PYTHON:-python3}"
PYINSTALLER="${PYINSTALLER:-pyinstaller==6.22.3}"
VERSION="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$SRC/tonos/__init__.py")"
OUT="${OUT:-$SRC/../Releases/$VERSION}"
TARGET="$OUT/Tonos-$VERSION-linux-x86_64.AppImage"
if [ -e "$TARGET" ]; then
  echo "Υπάρχει ήδη: $TARGET. Αλλάξτε το VERSION ή μετακινήστε το αρχείο." >&2
  exit 1
fi
mkdir -p "$WORK" "$OUT"

echo ">> περιβάλλον Python"
[ -x "$WORK/venv/bin/python" ] || "$PYTHON" -m venv "$WORK/venv"
"$WORK/venv/bin/python" -m pip install -q -r "$SRC/requirements-dev.txt" "$PYINSTALLER"

echo ">> δοκιμές"
( cd "$SRC" && "$WORK/venv/bin/python" -m pytest -q -p no:cacheprovider tests )

echo ">> PyInstaller"
"$WORK/venv/bin/python" "$SRC/packaging/make_icons.py"
"$WORK/venv/bin/python" -m PyInstaller --noconfirm --distpath "$WORK/dist" --workpath "$WORK/pyi" "$SRC/packaging/tonos.spec"
if ! find "$WORK/dist/tonos" -name 'libxcb-cursor.so*' | grep -q .; then
  echo "Λείπει η libxcb-cursor από το πακέτο: το πρόγραμμα δεν θα άνοιγε σε συστήματα χωρίς αυτήν." >&2
  exit 1
fi

echo ">> AppDir"
APPDIR="$WORK/AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/lib" "$APPDIR/usr/share/icons/hicolor/scalable/apps"
cp -a "$WORK/dist/tonos" "$APPDIR/usr/lib/tonos"
install -m755 "$SRC/packaging/AppRun" "$APPDIR/AppRun"
cp "$SRC/packaging/tonos.desktop" "$SRC/packaging/tonos.png" "$APPDIR/"
cp "$SRC/packaging/tonos.svg" "$APPDIR/usr/share/icons/hicolor/scalable/apps/"
ln -sf tonos.png "$APPDIR/.DirIcon"

echo ">> AppImage"
TOOL="$WORK/appimagetool-x86_64.AppImage"
if [ ! -x "$TOOL" ]; then
  curl -fsSL -o "$TOOL.part" https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
  chmod +x "$TOOL.part"
  mv "$TOOL.part" "$TOOL"
fi
ARCH=x86_64 "$TOOL" --appimage-extract-and-run --no-appstream "$APPDIR" "$WORK/out.AppImage"

echo ">> αυτοέλεγχος (σιωπηλή εικονική έξοδος)"
TONOS_CONFIG_DIR="$(mktemp -d)" QT_QPA_PLATFORM=offscreen "$WORK/out.AppImage" --appimage-extract-and-run --self-test --report "$WORK/report"
cat "$WORK/report/report.json"; echo
python3 "$SRC/packaging/check_arch.py" "$WORK/out.AppImage" linux-x86_64
mv -n "$WORK/out.AppImage" "$TARGET"
python3 "$SRC/packaging/checksums.py" "$TARGET"
