#!/usr/bin/env bash
# Τελικό, υπογεγραμμένο APK:  build_apk.sh <φάκελος εξόδου>
# Το Gradle βγάζει ανυπόγραφο APK και υπογράφει το apksigner, ώστε ο κωδικός να μη μένει στον φάκελο του χτισίματος.
# Το κλειδί διαβάζεται από το android-signing/signing.properties δίπλα στο source, ή από το TONOS_SIGNING.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; ROOT="$HERE/.."
SIGN="${TONOS_SIGNING:-$ROOT/../android-signing}"
OUT="$(cd "${1:?δώστε φάκελο εξόδου}" && pwd)"
get() { sed -n "s/^$1=//p" "$SIGN/signing.properties"; }
[ -f "$SIGN/signing.properties" ] || { echo "Δεν βρέθηκε κλειδί στο $SIGN" >&2; exit 1; }
: "${ANDROID_HOME:?ορίστε το ANDROID_HOME, π.χ. source android-sdk/env.sh}"
V="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$ROOT/tonos/__init__.py")"
APK="$OUT/Tonos-$V-android.apk"
[ ! -e "$APK" ] || { echo "Υπάρχει ήδη: $APK" >&2; exit 1; }
BT="$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1)"
GRADLE="${GRADLE:-$(ls -d "$ANDROID_HOME"/gradle-*/bin/gradle | sort -V | tail -1)}"
(cd "$ROOT/android" && "$GRADLE" --console=plain -q -Duser.home="${ANDROID_USER_HOME:-$HOME}" :app:lintRelease :app:assembleRelease)
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
"$BT/zipalign" -P 16 -f 4 "$ROOT/android/app/build/outputs/apk/release/app-release-unsigned.apk" "$T/a.apk"
"$BT/apksigner" sign --ks "$SIGN/$(get storeFile)" --ks-key-alias "$(get keyAlias)" --ks-pass "file:$SIGN/$(get passwordFile)" \
  --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled true --v4-signing-enabled false --out "$T/b.apk" "$T/a.apk"
"$BT/apksigner" verify --min-sdk-version 24 --print-certs -v "$T/b.apk"
if "$BT/aapt2" dump badging "$T/b.apk" | grep -q application-debuggable; then echo "Το APK είναι debuggable" >&2; exit 1; fi
cp "$T/b.apk" "$APK"; echo "$APK"
