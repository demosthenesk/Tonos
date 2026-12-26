"""Ελέγχει από την κεφαλίδα του αρχείου ότι ένα εκτελέσιμο έχει τη σωστή αρχιτεκτονική.

    python check_arch.py ΑΡΧΕΙΟ win-x64|win-x86|linux-x86_64
"""
import struct
import sys

PE = {0x8664: "win-x64", 0x014C: "win-x86"}


def arch(path):
    with open(path, "rb") as f:
        head = f.read(64)
        if len(head) == 64 and head[:2] == b"MZ":
            f.seek(struct.unpack_from("<I", head, 0x3C)[0])
            pe = f.read(6)
            if len(pe) == 6 and pe[:4] == b"PE\0\0":
                machine = struct.unpack_from("<H", pe, 4)[0]
                return PE.get(machine, f"PE 0x{machine:04x}")
        if len(head) == 64 and head[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", head, 18)[0] == 62:
            return "linux-x86_64"
    return "unknown"


if __name__ == "__main__":
    found = arch(sys.argv[1])
    print(f"architecture: {found}")
    if found != sys.argv[2]:
        sys.exit(f"expected {sys.argv[2]}, found {found}: {sys.argv[1]}")
