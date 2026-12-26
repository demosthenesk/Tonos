"""Στατικός έλεγχος ενός πακέτου Windows: κάθε DLL που ζητά κάποιο αρχείο πρέπει να είναι μέσα στο πακέτο ή στα Windows 7.

    python check_dlls.py ΦΑΚΕΛΟΣ win-x64|win-x86|win-xp

Με win-xp το όριο είναι τα Windows XP SP3: κανένα αρχείο για νεότερα Windows (subsystem πάνω από 5.1), και κάθε συνάρτηση
των Windows που ζητείται πρέπει να υπάρχει στο xp/functions.txt, τη λίστα όσων έχουν ελεγχθεί.

Χρειάζεται γιατί το Wine έχει δικά του DLL και κρύβει ό,τι λείπει. Αποτυγχάνει και αν ένα DLL του πακέτου δεν έχει μια
συνάρτηση που του ζητείται (λάθος έκδοση), αν κάποιο αρχείο έχει άλλη αρχιτεκτονική, ή αν ζητείται γνωστή συνάρτηση
νεότερων Windows. Οι βιβλιοθήκες που φορτώνονται προαιρετικά (delay load) δεν μετρούν.
"""
import struct
import sys
from pathlib import Path

import pefile

WINDOWS7 = set("""advapi32 authz bcrypt comctl32 comdlg32 crypt32 d2d1 d3d11 d3d9 dnsapi dwmapi dwrite dxgi gdi32 imagehlp
imm32 iphlpapi kernel32 mpr msvcrt ncrypt netapi32 ole32 oleaut32 opengl32 propsys psapi rpcrt4 secur32 setupapi shell32
shlwapi user32 userenv uxtheme version winhttp winmm winspool.drv ws2_32 wtsapi32""".split())
NEWER = set("""AddDllDirectory RemoveDllDirectory SetDefaultDllDirectories GetSystemTimePreciseAsFileTime CreateFile2
WaitOnAddress WakeByAddressSingle WakeByAddressAll GetProcessMitigationPolicy SetProcessMitigationPolicy SetThreadDescription
GetThreadDescription GetHostNameW GetDpiForWindow GetDpiForSystem SetProcessDpiAwarenessContext GetCurrentPackageId
PrefetchVirtualMemory GetOverlappedResultEx CopyFile2 PathCchCombineEx PathCchSkipRoot PathCchCanonicalizeEx
IsWow64Process2 VirtualAlloc2 MapViewOfFile3 DiscardVirtualMemory GetFirmwareType""".split())
MACHINE = {"win-x64": 0x8664, "win-x86": 0x014C, "win-xp": 0x014C}


def exported(pe):
    """Όλα τα ονόματα. Ο αναλυτής της pefile κόβει τους πίνακες με πολλές χιλιάδες ονόματα, όπως της Qt."""
    rva = pe.OPTIONAL_HEADER.DATA_DIRECTORY[0].VirtualAddress
    if not rva:
        return set()
    image = pe.get_memory_mapped_image()
    count, = struct.unpack_from("<I", image, rva + 24)
    table, = struct.unpack_from("<I", image, rva + 32)
    starts = struct.unpack_from(f"<{count}I", image, table)
    return {image[a:image.index(b"\0", a)] for a in starts}


root, arch = Path(sys.argv[1]), sys.argv[2]
files = [p for p in root.rglob("*") if p.suffix.lower() in (".exe", ".dll", ".pyd")]
exports, imports, problems = {}, {}, []
xp = arch == "win-xp"
system, known = ("Windows XP" if xp else "Windows 7"), {}
if xp:
    for line in (Path(__file__).parent / "xp/functions.txt").read_text().splitlines():
        dll, *names = line.split()
        known[dll] = set(names)
for p in files:
    pe = pefile.PE(str(p), fast_load=True)
    if pe.FILE_HEADER.Machine != MACHINE[arch]:
        problems.append(f"{p.name}: wrong architecture 0x{pe.FILE_HEADER.Machine:04x}")
    version = pe.OPTIONAL_HEADER.MajorSubsystemVersion, pe.OPTIONAL_HEADER.MinorSubsystemVersion
    if xp and version > (5, 1):
        problems.append(f"{p.name}: built for Windows {version[0]}.{version[1]}")
    pe.parse_data_directories([1])
    exports.setdefault(p.name.lower(), []).append(exported(pe))
    imports[p] = [(d.dll.decode().lower(), {i.name for i in d.imports if i.name})
                  for d in getattr(pe, "DIRECTORY_ENTRY_IMPORT", [])]
    pe.close()
for p, wanted in imports.items():
    for dll, names in wanted:
        if dll in exports:
            for have in exports[dll]:
                if names - have:
                    problems.append(f"{p.name}: {dll} lacks {sorted(names - have)[:3]}")
        elif (dll not in known) if xp else (dll[:-4] if dll.endswith(".dll") else dll) not in WINDOWS7:
            problems.append(f"{p.name}: needs {dll}, which is neither in the package nor in {system}")
        elif xp:
            for n in sorted(x.decode() for x in names if x.decode() not in known[dll]):
                problems.append(f"{p.name}: {dll} function not checked for Windows XP: {n}")
        else:
            for n in sorted(x.decode() for x in names if x.decode() in NEWER):
                problems.append(f"{p.name}: needs {n} from {dll}, newer than Windows 7")
print(f"{len(files)} binaries checked, {len(problems)} problems")
if problems:
    sys.exit("\n".join(problems))
