"""Φέρνει το Universal C Runtime (αναδιανεμόμενα DLL) από το επίσημο πακέτο NuGet του Windows SDK της Microsoft.

    python get_ucrt.py x64|x86 ΦΑΚΕΛΟΣ

Τα Windows 10 το έχουν ήδη και αγνοούν αυτό το αντίγραφο. Τα Windows 7 και 8 μπορεί να μην το έχουν. Από το μεγάλο πακέτο
κατεβαίνουν μόνο τα αρχεία που χρειάζονται.
"""
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

VERSION, SDK = "10.0.17763.4", "10.0.17763.0"
URL = f"https://api.nuget.org/v3-flatcontainer/microsoft.windows.sdk.cpp/{VERSION}/microsoft.windows.sdk.cpp.{VERSION}.nupkg"


class Remote(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos = url, 0
        with self._get(0, 0) as r:
            self.size = int(r.headers["Content-Range"].split("/")[1])

    def _get(self, a, b):
        return urllib.request.urlopen(urllib.request.Request(self.url, headers={"Range": f"bytes={a}-{b}"}), timeout=60)

    def readable(self):
        return True

    seekable = readable

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, b):
        end = min(self.pos + len(b), self.size) - 1
        if end < self.pos:
            return 0
        with self._get(self.pos, end) as r:
            data = r.read()
        b[:len(data)] = data
        self.pos += len(data)
        return len(data)


arch, out = sys.argv[1], Path(sys.argv[2])
if (out / "ucrtbase.dll").exists():
    sys.exit()
out.mkdir(parents=True, exist_ok=True)
prefix = f"c/Redist/{SDK}/ucrt/DLLs/{arch}/"
with zipfile.ZipFile(io.BufferedReader(Remote(URL), 1 << 18)) as z:
    names = [n for n in z.namelist() if n.startswith(prefix) and n.lower().endswith(".dll")]
    for n in sorted(names, key=lambda n: n.endswith("ucrtbase.dll")):      # το ucrtbase τελευταίο = ολοκληρώθηκε
        (out / Path(n).name).write_bytes(z.read(n))
print(f"UCRT {SDK} {arch}: {len(names)} DLL")
assert len(names) > 15
