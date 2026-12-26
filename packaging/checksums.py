"""Γράφει το SHA-256 ενός αρχείου έκδοσης στο SHA256SUMS.txt του φακέλου του. Οι γραμμές των άλλων αρχείων μένουν.

    python checksums.py ΑΡΧΕΙΟ
"""
import hashlib
import sys
from pathlib import Path

f = Path(sys.argv[1])
sums = f.parent / "SHA256SUMS.txt"
lines = sums.read_text(encoding="utf-8").splitlines() if sums.exists() else []
line = f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}"
lines = sorted([x for x in lines if x and x.split("  ", 1)[-1] != f.name] + [line], key=lambda x: x.split("  ", 1)[-1])
sums.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
print(line)
