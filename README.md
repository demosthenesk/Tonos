# Tonos

[English](#english) | [Ελληνικά](#ελληνικά)

---

## English

Tonos plays acoustic frequencies from 0.1 to 1000 Hz on Linux and Windows. The interface is in English and Greek.

![The Tonos player in English](docs/screenshots/player-en-dark.png)

### Features

- **Presets**: 55 sounds from a catalogue of acoustic frequencies, with search and filters. Each one shows what has been
  reported, the source and the evidence grade. Another 11 entries (EEG bands, electromagnetic, vibration) are for
  information only, because they are not sound or need other equipment.
- **Custom frequency**: 0.1 to 1000 Hz with up to three decimals, typed with a point or a comma. Save it under your own name.
- **Timer**, smooth start and stop, and changes without clicks.
- **WAV export**: 16 or 24 bit, 48 kHz, stereo.
- **Language** (English or Greek) and **theme** (dark or light), changed in Settings without stopping the sound.

Shortcuts: Ctrl+Space plays or stops, Esc stops.

### Possible uses

- **Learning and demonstration**: hear what 100 or 1000 Hz sounds like, how a beat forms from two tones, and how a binaural
  beat differs from a monaural one.
- **Music**: a reference tone for tuning, such as 440 Hz, or a comparison between tunings such as 440 and 432 Hz.
- **Exploring the research**: listen to sounds similar to those used in published studies, next to what each study found and
  how strong the evidence is (see [Evidence grades](#evidence-grades)).
- **Personal experimenting** with binaural beats, through stereo headphones.
- **Background sound**: white or pink noise to cover distracting sounds, or a steady sound during rest, reading or meditation.
  The effect differs from person to person and is not guaranteed.
- **Checking equipment**: see whether headphones play left and right correctly, or how low a speaker can go. Keep the volume
  low.
- **Sound files**: export tones, beats and noise as WAV for music, video, teaching or your own experiments.

Tonos is not suitable for hearing tests, because its loudness is not calibrated, or for diagnosing or treating any condition. Do not
use it while driving or operating machinery.

### Sound types

| Type | What you hear |
|---|---|
| Pure tone | One steady frequency, identical in both ears |
| Binaural beat | A different tone in each ear. Needs stereo headphones |
| Monaural beat | Two tones mixed before they reach the ears |
| Amplitude modulation | An audible tone that pulses at the rate you choose |
| White and pink noise | On its own or behind another sound |

A pure tone below about 20 Hz cannot be heard as a tone. At those values Tonos plays an audible 250 Hz carrier that pulses at
the rate you asked for, and says so on the screen. This is not the same stimulus as infrasound.

### Evidence grades

| Grade | Meaning |
|---|---|
| A | Established measurement or strongly documented phenomenon. It does not mean therapeutic efficacy |
| B | Controlled studies or converging data, with significant limits on generalisation |
| C | Preliminary, small or heterogeneous study |
| N | A study that found no significant result for the specific outcome |
| D | Claim, testimony or theoretical model without sufficient independent confirmation |
| Ø | No suitable specific publication was found |

### Safe listening

- Playback always starts at 20% volume, with an output limit that is −12 dBFS by default. The real loudness depends on your
  device and headphones, so start low.
- Loud or long listening can damage hearing. Stop if you feel dizziness, discomfort or ringing in the ears.
- Do not listen while driving or operating machinery.
- **Tonos is not a medical device.** No frequency replaces medical assessment or treatment.

### Run from source

Requires Python 3.12 or newer, 64-bit. On Linux, inside the source folder:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m tonos
```

On 64-bit Windows:

```bat
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m tonos
```

On 32-bit Windows or on Windows 7 and 8, use Python 3.8 and `requirements-windows.txt` instead, because Qt 6 does not run there. The code
is the same: `tonos/qt.py` picks PySide6 (Qt 6), or PySide2 (Qt 5) if PySide6 is missing.

Settings are stored in `~/.config/tonos` or `%APPDATA%\Tonos`. The portable Windows packages keep them in their own
folder.

### Release files

Download the files from the [Releases page](https://github.com/demosthenesk/Tonos/releases/tag/v1.0.3). Each release has the files below and a `SHA256SUMS.txt`. Nothing needs to be
installed. The build scripts write them to `../Releases/<version>`, beside the source folder.

| File | Needs | How to build it |
|---|---|---|
| `Tonos-<version>-win-x64-portable.zip` | 64-bit Windows 7 SP1 or newer | `packaging\build_windows.bat` |
| `Tonos-<version>-win-x86-portable.zip` | 32-bit Windows 7 SP1 or newer | `packaging\build_windows.bat x86` |
| `Tonos-<version>-winxp-x86-portable.zip` | 32-bit Windows XP SP3 | `packaging/build_windows_xp.sh`, on Linux with Wine |
| `Tonos-<version>-linux-x86_64.AppImage` | 64-bit Linux, glibc 2.39 or newer (Ubuntu 24.04 and later) | `packaging/build_appimage.sh` |

- **Linux**: run `chmod +x Tonos-*.AppImage` once, then open the file. If it does not start because FUSE is missing, add
  `--appimage-extract-and-run`.
- **Windows**: extract the whole zip, then open `Tonos.exe` in the extracted folder. Do not open it from inside the zip. Python
  and every library are already in the `_internal` folder, so nothing has to be installed. If it does not start, run
  `Tonos-debug.bat`: it writes the reason to `Tonos-log.txt`.
- **Copy the extracted folder to a local drive**, such as `C:`, or a USB stick. Do not open Tonos from a shared or network folder,
  such as a VirtualBox shared folder: it may never open from there.
- Settings and saved frequencies go into the `Tonos-data` folder next to `Tonos.exe`. To move Tonos, for example to a USB stick,
  move the whole folder. If it is read-only, the program opens normally and tells you that nothing is saved.
- The first message, about safe listening, appears at every start until you accept it with “I understand”.
- Versions 1.0.0 and 1.0.1 were single .exe files that do not run on Windows 7: the 64-bit one
  needs Windows 10 and the 32-bit one Windows 8.1. Version 1.0.0 kept its settings in
  `%APPDATA%\Tonos`; later versions offer once to copy them.
- The .exe files are not signed, so SmartScreen may show a warning. They were built and checked in Wine 9.
  The packages of version 1.0.2 also ran in VirtualBox machines with Windows 7 32-bit, Windows 7 SP1 64-bit and Windows XP SP3.
  Version 1.0.3 was also tried by its owner before publication. No version has been tried on Windows 8, 10 or 11.
- The .exe files can also be built on Linux with Wine: `packaging/build_windows_wine.sh` or
  `packaging/build_windows_wine.sh x86`. Trying them in Wine does not replace a test on real Windows.
- The AppImage runs on distributions with the same or a newer glibc than the system it was built on.
- The Windows packages are built with Python 3.8 and Qt 5, the last ones that run on Windows 7, and contain the Microsoft
  C runtime. The build stops if any DLL is missing from the package.
- The Windows XP package has the same functions, but uses Python 3.4 and Qt 4.8, the last ones for XP, so fonts and some controls
  look slightly different. `packaging/xp/convert.py` converts the same code during the build. The build stops if a file asks for
  a newer Windows or for a Windows function that is not in
  `packaging/xp/functions.txt`.
- Python 3.8, Python 3.4, Qt 5.15.2 and Qt 4.8 no longer get security updates. Tonos needs no network connection.
- `packaging/BUILDS.md` records how each file of version 1.0.3 was built.
- Every script checks the architecture in the file header, runs a silent self-test and refuses to replace an existing release.
- The version number is in `tonos/__init__.py`.

### Tests

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests
.venv/bin/python tests/screenshots.py /tmp/tonos-shots
```

They all use a silent virtual output. They measure the frequency of each channel spectrally, check that there is no clipping
and that transitions are smooth, and check that no text is missing in either language.

### Licence

GPL-2.0, see [LICENSE](LICENSE). The look, some of the interface components and most of the icons come from
[Linux Defender](https://github.com/demosthenesk/Linux-Defender), under the same licence. Tonos uses Qt through PySide, NumPy
(BSD) and miniaudio (MIT).

---

## Ελληνικά

Το Tonos παίζει ακουστικές συχνότητες από 0,1 έως 1000 Hz σε Linux και Windows. Η διεπαφή είναι στα αγγλικά και στα ελληνικά.

![Η αναπαραγωγή του Tonos στα ελληνικά](docs/screenshots/player-el-dark.png)

### Λειτουργίες

- **Προεπιλογές**: 55 ήχοι από έναν κατάλογο ακουστικών συχνοτήτων, με αναζήτηση και φίλτρα. Ο καθένας δείχνει τι έχει
  αναφερθεί, την πηγή και τον βαθμό τεκμηρίωσης. Άλλες 11 καταχωρίσεις (ζώνες EEG, ηλεκτρομαγνητικές, δόνηση) είναι μόνο για
  ενημέρωση, γιατί δεν είναι ήχος ή θέλουν άλλον εξοπλισμό.
- **Custom συχνότητα**: 0,1 έως 1000 Hz με έως τρία δεκαδικά, με τελεία ή κόμμα. Αποθηκεύεται με δικό σας όνομα.
- **Χρονοδιακόπτης**, ομαλή έναρξη και λήξη, και αλλαγές χωρίς «κλικ».
- **Εξαγωγή WAV**: 16 ή 24 bit, 48 kHz, στερεοφωνικά.
- **Γλώσσα** (αγγλικά ή ελληνικά) και **θέμα** (σκούρο ή φωτεινό), που αλλάζουν στις Ρυθμίσεις χωρίς να σταματά ο ήχος.

Συντομεύσεις: Ctrl+Space για έναρξη ή διακοπή, Esc για διακοπή.

### Πιθανή χρήση

- **Εκμάθηση και επίδειξη**: ακούτε πώς είναι τα 100 ή τα 1000 Hz, πώς σχηματίζεται ένα διακρότημα από δύο τόνους και σε τι
  διαφέρει το διωτικό από το μονοφωνικό.
- **Μουσική**: τόνος αναφοράς για κούρδισμα, όπως τα 440 Hz, ή σύγκριση κουρδισμάτων, όπως 440 και 432 Hz.
- **Γνωριμία με την έρευνα**: ακούτε ήχους παρόμοιους με εκείνους δημοσιευμένων μελετών, δίπλα στο τι βρήκε η καθεμία και
  πόσο ισχυρή είναι η τεκμηρίωση (βλ. [Κλίμακα τεκμηρίωσης](#κλίμακα-τεκμηρίωσης)).
- **Προσωπικός πειραματισμός** με διωτικά διακροτήματα, με στερεοφωνικά ακουστικά.
- **Ήχος φόντου**: λευκός ή ροζ θόρυβος για να καλύπτει ενοχλητικούς ήχους, ή ένας σταθερός ήχος σε ξεκούραση, διάβασμα ή
  διαλογισμό. Το αποτέλεσμα διαφέρει από άνθρωπο σε άνθρωπο και δεν είναι εγγυημένο.
- **Έλεγχος εξοπλισμού**: βλέπετε αν τα ακουστικά παίζουν σωστά αριστερά και δεξιά, ή πόσο χαμηλά φτάνει ένα ηχείο. Κρατήστε
  χαμηλή την ένταση.
- **Αρχεία ήχου**: εξαγωγή τόνων, διακροτημάτων και θορύβου σε WAV για μουσική, βίντεο, διδασκαλία ή δικά σας πειράματα.

Το Tonos δεν είναι κατάλληλο για έλεγχο ακοής, γιατί η έντασή του δεν είναι βαθμονομημένη, ούτε για διάγνωση ή θεραπεία
οποιασδήποτε πάθησης. Μην το χρησιμοποιείτε ενώ οδηγείτε ή χειρίζεστε μηχανήματα.

### Τύποι ήχου

| Τύπος | Τι ακούτε |
|---|---|
| Καθαρός τόνος | Μία σταθερή συχνότητα, ίδια και στα δύο αυτιά |
| Διωτικό διακρότημα | Διαφορετικός τόνος σε κάθε αυτί. Χρειάζεται στερεοφωνικά ακουστικά |
| Μονοφωνικό διακρότημα | Δύο τόνοι που αναμειγνύονται πριν φτάσουν στα αυτιά |
| Διαμόρφωση πλάτους | Ένας ακουστός τόνος που πάλλεται με τον ρυθμό που επιλέγετε |
| Λευκός και ροζ θόρυβος | Μόνος του ή πίσω από άλλον ήχο |

Κάτω από περίπου 20 Hz ένας καθαρός τόνος δεν ακούγεται ως τόνος. Σε τέτοιες τιμές το Tonos παίζει έναν ακουστό φορέα 250 Hz
που πάλλεται με τον ρυθμό που ζητήσατε, και το γράφει στην οθόνη. Δεν είναι το ίδιο ερέθισμα με τον υπόηχο.

### Κλίμακα τεκμηρίωσης

| Βαθμός | Σημασία |
|---|---|
| A | Καθιερωμένη μέτρηση ή ισχυρά τεκμηριωμένο φαινόμενο. Δεν σημαίνει θεραπευτική αποτελεσματικότητα |
| B | Ελεγχόμενες μελέτες ή σύγκλιση δεδομένων, με σημαντικούς περιορισμούς γενίκευσης |
| C | Προκαταρκτική, μικρή ή ετερογενής μελέτη |
| N | Μελέτη που δεν βρήκε σημαντικό αποτέλεσμα για το συγκεκριμένο μέτρο |
| D | Ισχυρισμός, μαρτυρία ή θεωρητικό μοντέλο χωρίς επαρκή ανεξάρτητη επιβεβαίωση |
| Ø | Δεν εντοπίστηκε κατάλληλη ειδική δημοσίευση |

### Ασφαλής ακρόαση

- Η αναπαραγωγή ξεκινά πάντα με ένταση 20%, και η έξοδος έχει όριο, αρχικά −12 dBFS. Η πραγματική ένταση εξαρτάται από τη
  συσκευή και τα ακουστικά σας, οπότε ξεκινήστε χαμηλά.
- Η δυνατή ή πολύωρη ακρόαση μπορεί να βλάψει την ακοή. Σταματήστε αν νιώσετε ζάλη, ενόχληση ή εμβοές.
- Μην ακούτε ενώ οδηγείτε ή χειρίζεστε μηχανήματα.
- **Το Tonos δεν είναι ιατρικό προϊόν.** Καμία συχνότητα δεν αντικαθιστά ιατρική αξιολόγηση ή θεραπεία.

### Εκτέλεση από τον κώδικα

Χρειάζεται Python 3.12 ή νεότερη, 64-bit. Στο Linux, μέσα στον φάκελο `source`:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m tonos
```

Σε Windows 64-bit:

```bat
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m tonos
```

Σε Windows 32-bit ή σε Windows 7 και 8, χρησιμοποιήστε Python 3.8 και το `requirements-windows.txt`, γιατί η Qt 6 δεν τρέχει εκεί. Ο
κώδικας είναι ο ίδιος: το `tonos/qt.py` διαλέγει PySide6 (Qt 6), ή PySide2 (Qt 5) αν λείπει το PySide6.

Οι ρυθμίσεις αποθηκεύονται στο `~/.config/tonos` ή στο `%APPDATA%\Tonos`. Τα portable πακέτα των Windows τις κρατούν στον
δικό τους φάκελο.

### Αρχεία έκδοσης

Κατεβάστε τα αρχεία από τη [σελίδα Releases](https://github.com/demosthenesk/Tonos/releases/tag/v1.0.3). Κάθε έκδοση έχει τα παρακάτω αρχεία και ένα `SHA256SUMS.txt`. Δεν χρειάζεται
εγκατάσταση. Τα script του χτισίματος τα γράφουν στο `../Releases/<έκδοση>`, δίπλα στον φάκελο του κώδικα.

| Αρχείο | Χρειάζεται | Πώς χτίζεται |
|---|---|---|
| `Tonos-<έκδοση>-win-x64-portable.zip` | Windows 7 SP1 ή νεότερα, 64-bit | `packaging\build_windows.bat` |
| `Tonos-<έκδοση>-win-x86-portable.zip` | Windows 7 SP1 ή νεότερα, 32-bit | `packaging\build_windows.bat x86` |
| `Tonos-<έκδοση>-winxp-x86-portable.zip` | Windows XP SP3, 32-bit | `packaging/build_windows_xp.sh`, σε Linux με Wine |
| `Tonos-<έκδοση>-linux-x86_64.AppImage` | Linux 64-bit, glibc 2.39 ή νεότερη (Ubuntu 24.04 και μετά) | `packaging/build_appimage.sh` |

- **Linux**: τρέξτε μία φορά `chmod +x Tonos-*.AppImage` και ανοίξτε το αρχείο. Αν δεν ξεκινά επειδή λείπει το FUSE,
  προσθέστε `--appimage-extract-and-run`.
- **Windows**: αποσυμπιέστε ολόκληρο το zip και ανοίξτε το `Tonos.exe` στον φάκελο που δημιουργήθηκε. Μην το ανοίγετε μέσα από
  το zip. Η Python και όλες οι βιβλιοθήκες είναι ήδη στον φάκελο `_internal`, οπότε δεν χρειάζεται καμία εγκατάσταση. Αν δεν
  ξεκινά, τρέξτε το `Tonos-debug.bat`: γράφει την αιτία στο `Tonos-log.txt`.
- **Αντιγράψτε τον φάκελο σε τοπικό δίσκο**, π.χ. στον `C:`, ή σε USB. Μην ανοίγετε το Tonos από κοινόχρηστο φάκελο ή φάκελο
  δικτύου, π.χ. τον κοινόχρηστο φάκελο του VirtualBox: από εκεί μπορεί να μην ανοίξει ποτέ.
- Οι ρυθμίσεις και οι αποθηκευμένες συχνότητες μπαίνουν στον φάκελο `Tonos-data`, δίπλα στο `Tonos.exe`. Για να μεταφέρετε το
  Tonos, π.χ. σε USB, μεταφέρετε ολόκληρο τον φάκελο. Αν εκεί δεν επιτρέπεται εγγραφή, το πρόγραμμα ανοίγει κανονικά και σας
  λέει ότι δεν αποθηκεύεται τίποτα.
- Το πρώτο μήνυμα, για την ασφαλή ακρόαση, εμφανίζεται σε κάθε εκκίνηση μέχρι να πατήσετε «Κατάλαβα».
- Οι εκδόσεις 1.0.0 και 1.0.1 ήταν ένα μόνο .exe και δεν τρέχουν σε Windows 7: το 64-bit χρειάζεται Windows 10 και το
  32-bit Windows 8.1. Η 1.0.0 κρατούσε τις ρυθμίσεις στο
  `%APPDATA%\Tonos`. Οι επόμενες προτείνουν μία φορά την αντιγραφή τους.
- Τα .exe δεν έχουν ψηφιακή υπογραφή, οπότε το SmartScreen μπορεί να δείξει προειδοποίηση. Χτίστηκαν και ελέγχθηκαν σε Wine 9.
  Τα πακέτα της 1.0.2 έτρεξαν και σε μηχανές VirtualBox με Windows 7 32-bit, Windows 7 SP1 64-bit και Windows XP SP3.
  Και την 1.0.3 τη δοκίμασε ο δημιουργός της πριν δημοσιευτεί. Σε Windows 8, 10 και 11 δεν έχει δοκιμαστεί καμία έκδοση.
- Τα .exe χτίζονται και από Linux με Wine: `packaging/build_windows_wine.sh` ή `packaging/build_windows_wine.sh x86`. Η δοκιμή
  τους σε Wine δεν αντικαθιστά δοκιμή σε πραγματικά Windows.
- Το AppImage τρέχει σε διανομές με glibc ίδια ή νεότερη από του συστήματος όπου χτίστηκε.
- Τα πακέτα των Windows χτίζονται με Python 3.8 και Qt 5, τις τελευταίες που τρέχουν σε Windows 7, και περιέχουν το C runtime
  της Microsoft. Το χτίσιμο σταματά αν λείπει κάποιο DLL από το πακέτο.
- Το πακέτο για Windows XP έχει τις ίδιες λειτουργίες, αλλά χρησιμοποιεί Python 3.4 και Qt 4.8, τις τελευταίες για XP, οπότε τα
  γράμματα και μερικά στοιχεία διαφέρουν λίγο. Τον ίδιο κώδικα τον μετατρέπει το `packaging/xp/convert.py` στο χτίσιμο. Το
  χτίσιμο σταματά αν κάποιο αρχείο ζητά νεότερα Windows ή συνάρτηση των Windows που δεν είναι στο `packaging/xp/functions.txt`.
- Οι Python 3.8, Python 3.4, Qt 5.15.2 και Qt 4.8 δεν παίρνουν πια ενημερώσεις ασφαλείας. Το Tonos δεν χρειάζεται σύνδεση στο
  διαδίκτυο.
- Το `packaging/BUILDS.md` καταγράφει πώς χτίστηκε κάθε αρχείο της 1.0.3.
- Κάθε script ελέγχει την αρχιτεκτονική στην κεφαλίδα του αρχείου, κάνει σιωπηλό αυτοέλεγχο και αρνείται να αντικαταστήσει
  υπάρχουσα έκδοση.
- Ο αριθμός έκδοσης βρίσκεται στο `tonos/__init__.py`.

### Δοκιμές

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests
.venv/bin/python tests/screenshots.py /tmp/tonos-shots
```

Όλες χρησιμοποιούν σιωπηλή εικονική έξοδο. Μετρούν φασματικά τη συχνότητα κάθε καναλιού, ελέγχουν ότι δεν υπάρχει ψαλιδισμός
και ότι οι μεταβάσεις είναι ομαλές, και ότι κανένα κείμενο δεν λείπει από κάποια γλώσσα.

### Άδεια

GPL-2.0, βλ. [LICENSE](LICENSE). Το στυλ, μέρος των στοιχείων της διεπαφής και τα περισσότερα εικονίδια προέρχονται από το
[Linux Defender](https://github.com/demosthenesk/Linux-Defender), με την ίδια άδεια. Το Tonos χρησιμοποιεί Qt μέσω PySide,
NumPy (BSD) και miniaudio (MIT).
