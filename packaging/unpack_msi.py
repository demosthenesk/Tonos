"""Ξεδιπλώνει τον επίσημο εγκαταστάτη .msi της Python σε φάκελο, χωρίς εγκατάσταση. Χρειάζεται 7z και cabextract.

    python3 unpack_msi.py ΑΡΧΕΙΟ.msi ΦΑΚΕΛΟΣ

Ο εγκαταστάτης είναι βάση δεδομένων: οι πίνακες File, Component και Directory λένε πού πάει κάθε αρχείο του cab.
"""
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

msi, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    subprocess.run(["7z", "x", "-y", "-tCompound", f"-o{t / 'db'}", str(msi)], check=True, stdout=subprocess.DEVNULL)
    db = t / "db"
    pool, data = (db / "!_StringPool").read_bytes(), (db / "!_StringData").read_bytes()
    assert not struct.unpack_from("<H", pool, 2)[0] & 0x8000, "3-byte string references are not supported"
    strings, pos, i = [""], 0, 4
    while i < len(pool):
        size, refs = struct.unpack_from("<HH", pool, i)
        i += 4
        if size == 0 and refs:
            size = struct.unpack_from("<I", pool, i)[0]
            i += 4
        strings.append(data[pos:pos + size].decode("cp1252"))
        pos += size

    def table(name, kinds):
        """Οι πίνακες αποθηκεύονται κατά στήλες. s: κείμενο, 2 και 4: ακέραιος με τόσα byte."""
        raw = (db / f"!{name}").read_bytes()
        width = [4 if k == "4" else 2 for k in kinds]
        rows, columns, at = len(raw) // sum(width), [], 0
        assert rows * sum(width) == len(raw), name
        for k, w in zip(kinds, width):
            values = struct.unpack_from(f"<{rows}{'I' if w == 4 else 'H'}", raw, at)
            columns.append([strings[v] for v in values] if k == "s" else values)
            at += rows * w
        return list(zip(*columns))

    parents = {d: (p, name.split(":")[0].split("|")[-1]) for d, p, name in table("Directory", "sss")}

    def folder(d):
        parent, name = parents[d]
        if d == "TARGETDIR" or not parent or parent == d:
            return Path()
        return folder(parent) / ("" if name == "." else name)

    where = {row[0]: row[2] for row in table("Component", "sss2ss")}
    (t / "cab").mkdir()
    for cab in db.iterdir():
        if cab.read_bytes()[:4] == b"MSCF":
            subprocess.run(["cabextract", "-q", "-d", str(t / "cab"), str(cab)], check=True)
    count = 0
    for key, component, name, *_ in table("File", "sss4ss22"):
        target = out / folder(where[component]) / name.split("|")[-1]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(t / "cab" / key), str(target))
        count += 1
print(f"{msi.name}: {count} files")
