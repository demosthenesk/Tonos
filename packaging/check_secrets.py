"""Σταματά τη δημοσίευση αν ο φάκελος έχει κλειδί υπογραφής, κωδικό ή προσωρινή διατύπωση σε κείμενο .md:  check_secrets.py <φάκελος>

Κοιτάζει ονόματα, περιεχόμενο και, αν υπάρχει git, όλα τα αρχεία του ιστορικού.
"""
import re
import subprocess
import sys
from pathlib import Path

NAMES = re.compile(r"(\.(jks|keystore|p12|pfx|pem|key|pk8)$)|(^|/)(signing\.properties|password\.txt|keystore\.properties|\.env)$"
                   r"|(^|/)android-signing/", re.I)
CONTENT = re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|^\s*(store|key)Password\s*=\s*['\"]?\w", re.M)
PENDING = b"PENDING-" + b"CONFIRMATION"      # σημάδι για φράσεις που συμπληρώνονται πριν από την έκδοση
SKIP = {".git", ".venv", "build", "dist", "__pycache__", ".gradle", ".kotlin"}


def find(root: Path) -> list:
    out = []
    local = root.parent / "android-signing/password.txt"
    secret = local.read_bytes().strip() if local.is_file() else b""
    for p in root.rglob("*"):
        rel = p.relative_to(root).as_posix()
        if not p.is_file() or SKIP & set(p.relative_to(root).parts[:-1]):
            continue
        data = p.read_bytes()
        if NAMES.search(rel) or CONTENT.search(data) or (secret and secret in data):
            out.append(rel)
    if (root / ".git").exists():
        r = subprocess.run(["git", "-C", str(root), "log", "--all", "--name-only", "--format=", "-z"],
                           stdout=subprocess.PIPE, check=True)
        out += sorted({n + " (ιστορικό git)" for n in r.stdout.decode("utf-8", "replace").split("\0") if NAMES.search(n.strip())})
    return out


def pending(root: Path) -> list:
    """Κείμενα .md με φράσεις που περιμένουν επιβεβαίωση."""
    return [p.relative_to(root).as_posix() + " (προσωρινή διατύπωση)" for p in root.rglob("*.md")
            if not SKIP & set(p.relative_to(root).parts[:-1]) and PENDING in p.read_bytes()]


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    bad = find(folder) + pending(folder)
    for b in bad:
        print("ΠΡΟΒΛΗΜΑ:", b)
    print("Μη δημοσιεύσετε." if bad else "Κανένα κλειδί, κανένας κωδικός, καμία προσωρινή διατύπωση.")
    sys.exit(bool(bad))
