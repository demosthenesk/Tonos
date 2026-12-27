# Tonos

[English](#english) | [Ελληνικά](#ελληνικά)

---

## English

Tonos plays acoustic frequencies from 0.1 to 22000 Hz on Linux, Windows and Android. The interface is in English and Greek.

![The Tonos player in English](docs/screenshots/player-en-dark.png)

![The Tonos catalogue in English, light theme](docs/screenshots/catalogue-en-light.png)

### Features

- **Catalogue**: 85 sounds you can play, with search and filters by use, type, range and evidence.
  Each one shows what has been reported, the source and the evidence grade. Another 20 entries (EEG bands, electromagnetic,
  vibration, speech, whole ranges) are for information only, because they are not a single sound or need other equipment.
- **Uses**: the player shows what each sound has been used or studied for, for example sleep or hearing tests, with the source.
  Every use says in words whether it was studied, is an established use or is an unproven claim. It also says when a study found
  no effect. For your own frequency it shows uses only if the catalogue has exactly the same frequency and sound type.
- **Chakras**: the seven Solfeggio tones 396, 417, 528, 639, 741, 852 and 963 Hz also show the chakra that modern writers pair with
  them, from the 1st (root) to the 7th (crown). This is an unproven claim. No reliable study was found, and other scales give
  different Hz. The two sources for it ([55] and [56]) were added to the program and are not in the original catalogue.
- **Evidence page**: what each evidence grade means and does not mean, with an example and a link to its entries.
- **Custom frequency**: 0.1 to 22000 Hz for a pure tone and 0.1 to 1000 Hz for the rate of a beat, with up to three decimals, typed
  with a point or a comma. `12.500` and `12,500` are read as 12500. Save it under your own name.
- **Headphone label**: the program says when a sound needs headphones (see [Headphones](#headphones)).
- **Timer**, smooth start and stop, and changes without clicks.
- **WAV export**: 16 or 24 bit, 48 kHz, stereo.
- **Language** (English or Greek) and **theme** (dark or light), changed in Settings without stopping the sound.

Shortcuts on a computer: Ctrl+Space plays or stops, Esc stops.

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

### Headphones

- **Stereo headphones required**: every binaural beat (23 sounds of the catalogue). Without them the binaural effect does not occur.
- **Headphones recommended**: when all you hear is below 150 Hz (11 sounds), because small speakers barely reproduce it.
- The other 51 sounds have no label. Your own frequencies follow the same rule.

### Low and high tones

- Small speakers may barely play a low tone. **Do not raise the volume to hear it.**
- Above 8000 Hz a tone may be playing without you hearing it, depending on your age, speakers and headphones. **Do not raise
  the volume to hear it.** It may also disturb children and animals.
- From 8000 Hz the level never exceeds −18 dBFS, and from 16000 Hz −30 dBFS, in playback and in WAV files, whatever the settings.
- The first time you play such a tone, Tonos asks you to read a warning. When you go from a tone you may not hear to one you
  do, a volume above 20% returns to 20%.
- The sound is made at the sample rate of your device, so that no false lower tones appear. If the device cannot reach a
  frequency, Tonos stays silent and says so. On Windows XP the rate is always 48 kHz and Windows does any conversion.
- This is not a hearing test. Hearing nothing may be due to the equipment.

### Evidence grades

| Grade | Meaning |
|---|---|
| A | Established measurement or strongly documented phenomenon. It does not mean therapeutic efficacy |
| B | Controlled studies or converging data, with significant limits on generalisation |
| C | Preliminary, small or heterogeneous study |
| N | A study that found no significant result for the specific outcome |
| D | Claim, testimony or theoretical model without sufficient independent confirmation |
| Ø | No suitable specific publication was found |

A grade is about the result described, not about the frequency in general. The *Evidence* page of the program explains each grade.

### Safe listening

- Playback always starts at 20% volume, with an output limit that is −12 dBFS by default. The real loudness depends on your
  device and headphones, so start low.
- Loud or long listening can damage hearing. Stop if you feel dizziness, discomfort or ringing in the ears.
- Do not listen while driving or operating machinery.
- **Tonos is not a medical device.** No frequency replaces medical assessment or treatment.

### Android

From version 1.1.0 there is also an app for phones and tablets with **Android 7 or newer**. It has the same catalogue, sound types,
limits, languages and themes, and its tests compare its sound with that of the computer version, sample by sample.

<p>
  <img src="docs/screenshots/android-player-en.png" width="240" alt="Tonos on Android: a binaural beat with the headphone label">
  <img src="docs/screenshots/android-catalogue-en.png" width="240" alt="Tonos on Android: the catalogue">
  <img src="docs/screenshots/android-evidence-en.png" width="240" alt="Tonos on Android: what the evidence grades mean">
</p>

**To install it**, download `Tonos-<version>-android.apk` on the phone and open it.

1. Android asks you to allow installation from the app you opened the file with, such as the browser or the file manager. Allow it once.
   You can turn it off again afterwards in the phone's settings.
2. If you had installed an early test APK of Tonos and Android refuses the new one, uninstall the old one first. It was signed with a
   different key. Uninstalling also deletes your saved frequencies.
3. The app is not on Google Play, so Android may show a warning. Compare the file with `SHA256SUMS.txt` if in doubt.

- It plays with the screen off, with a notification and a stop button. It stops for calls, when another app takes the sound and
  when headphones are disconnected, and does not start again by itself.
- If you refuse the notification permission, the sound plays normally. There is no internet permission, no advertising and no tracking.
- Binaural beats need stereo headphones. Phone speakers do not reproduce low tones. Turn off the equaliser, sound effects and mono audio.
- The *Player* screen also has a slider for the phone's own volume. If you hear nothing, check this one first.
- On a phone, the *Evidence* page opens from the catalogue, from the settings or by tapping a grade. On a wide screen it is also in the menu.
- Android chooses the sound output. WAV files are saved where you choose.

To build it you need JDK 21 and the Android SDK (platform 37.0, build tools 37.0.0). In the `android` folder, with Gradle 9.9.4:

```bash
gradle assembleDebug testDebugUnitTest
```

`packaging/build_apk.sh <folder>` makes the signed release APK. It needs your own signing key, which is not in this repository.

When the catalogue or the shared texts change, run `python3 android/export_data.py`.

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

Download the files from the [Releases page](https://github.com/demosthenesk/Tonos/releases/latest). Each release has the files below
and a `SHA256SUMS.txt`. The app for Android and frequencies above 1000 Hz exist from version 1.1.0. On a computer nothing needs to be
installed. The build scripts write them to `../Releases/<version>`, beside the source folder.

| File | Needs | How to build it |
|---|---|---|
| `Tonos-<version>-win-x64-portable.zip` | 64-bit Windows 7 SP1 or newer | `packaging\build_windows.bat` |
| `Tonos-<version>-win-x86-portable.zip` | 32-bit Windows 7 SP1 or newer | `packaging\build_windows.bat x86` |
| `Tonos-<version>-winxp-x86-portable.zip` | 32-bit Windows XP SP3 | `packaging/build_windows_xp.sh`, on Linux with Wine |
| `Tonos-<version>-linux-x86_64.AppImage` | 64-bit Linux, glibc 2.39 or newer (Ubuntu 24.04 and later) | `packaging/build_appimage.sh` |
| `Tonos-<version>-android.apk` | Android 7 or newer | `packaging/build_apk.sh`, with your own key |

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
  Version 1.0.3 was also tried by its owner before publication. The packages of version 1.1.0 ran in the same three virtual
  machines. No version has been tried on Windows 8, 10 or 11.
- The APK was tested on virtual phones (Android emulator) with Android 7, 13 and 17. It has not been tried on a real phone.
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
- `packaging/BUILDS.md` records how each file of version 1.1.0 was built.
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
(BSD) and miniaudio (MIT). The computer version carries its own text font, Liberation Sans, so that Greek letters show on every system.
The font is under the SIL Open Font License ([OFL.txt](tonos/fonts/OFL.txt)). On Android the phone's own font is used.

---

## Ελληνικά

Το Tonos παίζει ακουστικές συχνότητες από 0,1 έως 22000 Hz σε Linux, Windows και Android. Η διεπαφή είναι στα αγγλικά και στα ελληνικά.

![Η αναπαραγωγή του Tonos στα ελληνικά](docs/screenshots/player-el-dark.png)

![Ο κατάλογος του Tonos στα ελληνικά, φωτεινό θέμα](docs/screenshots/catalogue-el-light.png)

### Λειτουργίες

- **Κατάλογος**: 85 ήχοι που παίζουν, με αναζήτηση και φίλτρα ανά εφαρμογή, τύπο, εύρος και
  τεκμηρίωση.
  Ο καθένας δείχνει τι έχει αναφερθεί, την πηγή και τον βαθμό τεκμηρίωσης. Άλλες 20 καταχωρίσεις (ζώνες EEG,
  ηλεκτρομαγνητικές, δόνηση, ομιλία, ολόκληρα εύρη) είναι μόνο για ενημέρωση, γιατί δεν είναι ένας ήχος ή θέλουν άλλον
  εξοπλισμό.
- **Εφαρμογές**: η *Αναπαραγωγή* δείχνει για τι έχει χρησιμοποιηθεί ή μελετηθεί κάθε ήχος, για παράδειγμα ύπνος ή έλεγχος ακοής,
  με την πηγή. Κάθε εφαρμογή γράφει αν μελετήθηκε, αν είναι καθιερωμένη χρήση ή αν είναι ισχυρισμός χωρίς απόδειξη. Γράφει
  επίσης πότε μια μελέτη δεν βρήκε αποτέλεσμα. Για δική σας συχνότητα δείχνει εφαρμογές μόνο αν ο κατάλογος έχει ακριβώς την
  ίδια συχνότητα και τον ίδιο τύπο ήχου.
- **Τσάκρα**: οι επτά τόνοι Solfeggio 396, 417, 528, 639, 741, 852 και 963 Hz δείχνουν και το τσάκρα με το οποίο τους
  αντιστοιχίζουν σύγχρονα κείμενα, από το 1ο (ρίζας) έως το 7ο (κορυφής). Είναι ισχυρισμός χωρίς απόδειξη. Δεν βρέθηκε αξιόπιστη
  μελέτη, και άλλες κλίμακες δίνουν διαφορετικά Hz. Οι δύο πηγές ([55] και [56]) προστέθηκαν στο πρόγραμμα και δεν υπάρχουν στον
  αρχικό κατάλογο.
- **Σελίδα «Τεκμηρίωση»**: τι σημαίνει και τι δεν σημαίνει κάθε βαθμός, με παράδειγμα και σύνδεσμο στις καταχωρίσεις του.
- **Custom συχνότητα**: 0,1 έως 22000 Hz για καθαρό τόνο και 0,1 έως 1000 Hz για ρυθμό διακροτήματος, με έως τρία δεκαδικά, με
  τελεία ή κόμμα. Τα `12.500` και `12,500` διαβάζονται ως 12500. Αποθηκεύεται με δικό σας όνομα.
- **Επισήμανση ακουστικών**: το πρόγραμμα γράφει πότε ένας ήχος θέλει ακουστικά (βλ. [Ακουστικά](#ακουστικά)).
- **Χρονοδιακόπτης**, ομαλή έναρξη και λήξη, και αλλαγές χωρίς «κλικ».
- **Εξαγωγή WAV**: 16 ή 24 bit, 48 kHz, στερεοφωνικά.
- **Γλώσσα** (αγγλικά ή ελληνικά) και **θέμα** (σκούρο ή φωτεινό), που αλλάζουν στις Ρυθμίσεις χωρίς να σταματά ο ήχος.

Συντομεύσεις στον υπολογιστή: Ctrl+Space για έναρξη ή διακοπή, Esc για διακοπή.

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

### Ακουστικά

- **Απαραίτητα στερεοφωνικά ακουστικά**: κάθε διωτικό διακρότημα (23 ήχοι του καταλόγου). Χωρίς αυτά δεν γίνεται το διωτικό φαινόμενο.
- **Συνιστώνται ακουστικά**: όταν ό,τι ακούγεται είναι κάτω από 150 Hz (11 ήχοι), γιατί τα μικρά ηχεία σχεδόν δεν το αποδίδουν.
- Οι άλλοι 51 ήχοι δεν έχουν επισήμανση. Οι δικές σας συχνότητες ακολουθούν τον ίδιο κανόνα.

### Χαμηλοί και υψηλοί τόνοι

- Τα μικρά ηχεία μπορεί να μην αποδίδουν σχεδόν καθόλου έναν χαμηλό τόνο. **Μην ανεβάζετε την ένταση για να τον ακούσετε.**
- Πάνω από τα 8000 Hz ένας τόνος μπορεί να παίζει χωρίς να τον ακούτε, ανάλογα με την ηλικία, τα ηχεία και τα ακουστικά. **Μην
  ανεβάζετε την ένταση για να τον ακούσετε.** Μπορεί επίσης να ενοχλεί παιδιά και ζώα.
- Από τα 8000 Hz η στάθμη δεν ξεπερνά ποτέ τα −18 dBFS, και από τα 16000 Hz τα −30 dBFS, στην αναπαραγωγή και στα WAV, όποιες
  κι αν είναι οι ρυθμίσεις.
- Την πρώτη φορά που παίζετε τέτοιον τόνο, το Tonos ζητά να διαβάσετε μια προειδοποίηση. Όταν περνάτε από τόνο που ίσως δεν
  ακούτε σε τόνο που ακούτε, ένταση πάνω από 20% επιστρέφει στο 20%.
- Ο ήχος παράγεται στον ρυθμό δειγματοληψίας της συσκευής σας, για να μην εμφανίζονται ψεύτικοι χαμηλότεροι τόνοι. Αν η συσκευή
  δεν φτάνει μια συχνότητα, το Tonos μένει σιωπηλό και το γράφει. Στα Windows XP ο ρυθμός είναι πάντα 48 kHz και την όποια
  μετατροπή την κάνουν τα Windows.
- Δεν είναι εξέταση ακοής. Αν δεν ακούτε τίποτε, μπορεί να φταίει ο εξοπλισμός.

### Κλίμακα τεκμηρίωσης

| Βαθμός | Σημασία |
|---|---|
| A | Καθιερωμένη μέτρηση ή ισχυρά τεκμηριωμένο φαινόμενο. Δεν σημαίνει θεραπευτική αποτελεσματικότητα |
| B | Ελεγχόμενες μελέτες ή σύγκλιση δεδομένων, με σημαντικούς περιορισμούς γενίκευσης |
| C | Προκαταρκτική, μικρή ή ετερογενής μελέτη |
| N | Μελέτη που δεν βρήκε σημαντικό αποτέλεσμα για το συγκεκριμένο μέτρο |
| D | Ισχυρισμός, μαρτυρία ή θεωρητικό μοντέλο χωρίς επαρκή ανεξάρτητη επιβεβαίωση |
| Ø | Δεν εντοπίστηκε κατάλληλη ειδική δημοσίευση |

Ο βαθμός αφορά το αποτέλεσμα που περιγράφεται, όχι τη συχνότητα γενικά. Η σελίδα *Τεκμηρίωση* του προγράμματος εξηγεί κάθε βαθμό.

### Ασφαλής ακρόαση

- Η αναπαραγωγή ξεκινά πάντα με ένταση 20%, και η έξοδος έχει όριο, αρχικά −12 dBFS. Η πραγματική ένταση εξαρτάται από τη
  συσκευή και τα ακουστικά σας, οπότε ξεκινήστε χαμηλά.
- Η δυνατή ή πολύωρη ακρόαση μπορεί να βλάψει την ακοή. Σταματήστε αν νιώσετε ζάλη, ενόχληση ή εμβοές.
- Μην ακούτε ενώ οδηγείτε ή χειρίζεστε μηχανήματα.
- **Το Tonos δεν είναι ιατρικό προϊόν.** Καμία συχνότητα δεν αντικαθιστά ιατρική αξιολόγηση ή θεραπεία.

### Android

Από την έκδοση 1.1.0 υπάρχει και εφαρμογή για κινητά και tablet με **Android 7 ή νεότερο**. Έχει τον ίδιο κατάλογο, τους ίδιους
τύπους ήχου, τα ίδια όρια, γλώσσες και θέματα, και τα τεστ της συγκρίνουν τον ήχο της με του υπολογιστή, δείγμα προς δείγμα.

<p>
  <img src="docs/screenshots/android-player-el.png" width="240" alt="Το Tonos σε Android: διωτικό διακρότημα με την επισήμανση ακουστικών">
  <img src="docs/screenshots/android-catalogue-el.png" width="240" alt="Το Tonos σε Android: ο κατάλογος">
  <img src="docs/screenshots/android-evidence-el.png" width="240" alt="Το Tonos σε Android: τι σημαίνουν οι βαθμοί τεκμηρίωσης">
</p>

**Για εγκατάσταση**, κατεβάστε στο κινητό το `Tonos-<έκδοση>-android.apk` και ανοίξτε το.

1. Το Android ζητά να επιτρέψετε εγκατάσταση από την εφαρμογή με την οποία ανοίξατε το αρχείο, π.χ. τον browser ή τη διαχείριση
   αρχείων. Επιτρέψτε το μία φορά. Μετά μπορείτε να το κλείσετε ξανά από τις ρυθμίσεις του κινητού.
2. Αν είχατε εγκαταστήσει παλιό δοκιμαστικό APK του Tonos και το Android δεν δέχεται το νέο, απεγκαταστήστε πρώτα το παλιό. Είχε
   υπογραφεί με άλλο κλειδί. Με την απεγκατάσταση σβήνονται και οι αποθηκευμένες συχνότητές σας.
3. Η εφαρμογή δεν είναι στο Google Play, οπότε το Android μπορεί να δείξει προειδοποίηση. Αν αμφιβάλλετε, συγκρίνετε το αρχείο με το
   `SHA256SUMS.txt`.

- Παίζει με κλειστή οθόνη, με ειδοποίηση και κουμπί διακοπής. Σταματά σε κλήση, όταν άλλη εφαρμογή παίρνει τον ήχο και όταν
  αποσυνδέονται τα ακουστικά, και δεν ξαναρχίζει μόνη της.
- Αν αρνηθείτε την άδεια ειδοποιήσεων, ο ήχος παίζει κανονικά. Δεν υπάρχει άδεια διαδικτύου, διαφήμιση ή παρακολούθηση.
- Τα διωτικά διακροτήματα θέλουν στερεοφωνικά ακουστικά. Τα ηχεία των κινητών δεν αποδίδουν χαμηλούς τόνους. Κλείστε τον
  ισοσταθμιστή, τα εφέ και τον μονοφωνικό ήχο.
- Η οθόνη *Αναπαραγωγή* έχει και ρυθμιστικό για την ένταση του ίδιου του κινητού. Αν δεν ακούτε τίποτα, δείτε πρώτα αυτό.
- Στο κινητό η σελίδα *Τεκμηρίωση* ανοίγει από τον κατάλογο, από τις ρυθμίσεις ή πατώντας έναν βαθμό. Σε πλατιά οθόνη είναι και στο
  μενού.
- Την έξοδο ήχου την επιλέγει το Android. Τα αρχεία WAV αποθηκεύονται όπου διαλέξετε.

Για να τη χτίσετε χρειάζονται JDK 21 και Android SDK (platform 37.0, build tools 37.0.0). Στον φάκελο `android`, με Gradle 9.9.4:

```bash
gradle assembleDebug testDebugUnitTest
```

Το `packaging/build_apk.sh <φάκελος>` βγάζει το υπογεγραμμένο APK της έκδοσης. Θέλει δικό σας κλειδί υπογραφής, που δεν υπάρχει σε αυτό το
αποθετήριο.

Όταν αλλάζει ο κατάλογος ή τα κοινά κείμενα, τρέξτε `python3 android/export_data.py`.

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

Κατεβάστε τα αρχεία από τη [σελίδα Releases](https://github.com/demosthenesk/Tonos/releases/latest). Κάθε έκδοση έχει τα παρακάτω αρχεία
και ένα `SHA256SUMS.txt`. Η εφαρμογή για Android και οι συχνότητες πάνω από τα 1000 Hz υπάρχουν από την έκδοση 1.1.0. Στον υπολογιστή δεν
χρειάζεται εγκατάσταση. Τα script του χτισίματος τα γράφουν στο `../Releases/<έκδοση>`, δίπλα στον φάκελο του κώδικα.

| Αρχείο | Χρειάζεται | Πώς χτίζεται |
|---|---|---|
| `Tonos-<έκδοση>-win-x64-portable.zip` | Windows 7 SP1 ή νεότερα, 64-bit | `packaging\build_windows.bat` |
| `Tonos-<έκδοση>-win-x86-portable.zip` | Windows 7 SP1 ή νεότερα, 32-bit | `packaging\build_windows.bat x86` |
| `Tonos-<έκδοση>-winxp-x86-portable.zip` | Windows XP SP3, 32-bit | `packaging/build_windows_xp.sh`, σε Linux με Wine |
| `Tonos-<έκδοση>-linux-x86_64.AppImage` | Linux 64-bit, glibc 2.39 ή νεότερη (Ubuntu 24.04 και μετά) | `packaging/build_appimage.sh` |
| `Tonos-<έκδοση>-android.apk` | Android 7 ή νεότερο | `packaging/build_apk.sh`, με δικό σας κλειδί |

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
  Και την 1.0.3 τη δοκίμασε ο δημιουργός της πριν δημοσιευτεί. Τα πακέτα της 1.1.0 έτρεξαν στις ίδιες τρεις
  εικονικές μηχανές. Σε Windows 8, 10 και 11 δεν έχει δοκιμαστεί καμία έκδοση.
- Το APK δοκιμάστηκε σε εικονικά κινητά (Android emulator) με Android 7, 13 και 17. Σε πραγματικό κινητό δεν έχει δοκιμαστεί.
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
- Το `packaging/BUILDS.md` καταγράφει πώς χτίστηκε κάθε αρχείο της 1.1.0.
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
NumPy (BSD) και miniaudio (MIT). Η έκδοση για υπολογιστή έχει μέσα τη δική της γραμματοσειρά, τη Liberation Sans, ώστε τα ελληνικά να
φαίνονται σε κάθε σύστημα. Η γραμματοσειρά έχει άδεια SIL Open Font License ([OFL.txt](tonos/fonts/OFL.txt)). Στο Android
χρησιμοποιείται η γραμματοσειρά του κινητού.
