# Tonos 1.1.0

[English](#english) | [Ελληνικά](#ελληνικά)

## English

Tonos plays acoustic frequencies from 0.1 to 22000 Hz. It does not replace medical care.

This version adds an Android app and frequencies up to 22000 Hz.

### What is new since 1.0.3

- **Android app** for Android 7 or newer, with the same catalogue, sound types, limits, languages and themes. It plays with the screen off
  and stops for calls. It has no internet permission, no advertising and no tracking.
- **Range up to 22000 Hz** for pure tones, instead of 1000 Hz. The rate of a beat still goes up to 1000 Hz.
- **Larger catalogue**: 85 sounds (55 before) and 20 entries for information only (11 before), with 56 sources. New filters by use and by
  frequency range.
- **Uses**: the player and the catalogue show what each sound has been used or studied for, for example sleep or hearing tests, with the
  source, and whether it was studied, is an established use or is an unproven claim.
- **Chakras**: 396, 417, 528, 639, 741, 852 and 963 Hz also show the chakra that modern writers pair with them. This is an unproven claim.
  Its two sources, [55] and [56], were added to the program and are not in the original catalogue.
- **Evidence page**: what each evidence grade means and does not mean.
- **Headphone label**: stereo headphones required for every binaural beat, recommended when all you hear is below 150 Hz.
- **Protection for low and high tones**: from 8000 Hz the level never exceeds −18 dBFS, and from 16000 Hz −30 dBFS. Tonos warns you before
  the first tone you may not hear. When you go from such a tone, or from a low one, to one you hear better, a volume above 20% returns to 20%.

### Fixes

- Greek letters could appear as boxes on Windows XP and on Linux systems without a Greek font. The computer version now carries its own font.
- The sound is now made at the sample rate of your device. If the device cannot reach a frequency, Tonos stays silent and says so.

### Which file to download

| File | System |
|---|---|
| `Tonos-1.1.0-win-x64-portable.zip` | 64-bit Windows 7 SP1 or newer |
| `Tonos-1.1.0-win-x86-portable.zip` | 32-bit Windows 7 SP1 or newer |
| `Tonos-1.1.0-winxp-x86-portable.zip` | 32-bit Windows XP SP3 |
| `Tonos-1.1.0-linux-x86_64.AppImage` | 64-bit Linux, glibc 2.39 or newer (Ubuntu 24.04 and later) |
| `Tonos-1.1.0-android.apk` | Android 7 or newer |

**Windows**: extract the whole zip to a local drive, such as `C:`, and open `Tonos.exe`. Tonos may not open from a shared or network
folder. The files are not signed, so SmartScreen may show a warning.

**Linux**: run `chmod +x Tonos-1.1.0-linux-x86_64.AppImage` once, then open the file.

**Android**: open the APK on the phone and allow installation from the app you opened it with. If you had an early test APK and Android
refuses the new one, uninstall the old one first. Uninstalling also deletes your saved frequencies.

### What was tested

- The three Windows packages were opened, played and closed in Wine. The owner then ran them in VirtualBox machines
  with Windows 7 32-bit, Windows 7 SP1 64-bit and Windows XP SP3.
- The AppImage was tested on one Linux computer.
- The APK was tested on virtual phones (Android emulator) with Android 7, 13 and 17, and its owner tried it on the one with Android 17.

### Known limits

- Windows 8, 10 and 11, other Linux distributions and real phones have not been tried.
- On Windows XP the sound is always made at 48 kHz. If the sound card does not support that rate, Windows converts the sound, and at very high
  frequencies you may hear a wrong tone.
- On Windows XP, `taskkill` without `/F` closes the window but the process may remain. Closing with the X button works.
- Python 3.8, Python 3.4, Qt 5.15.2 and Qt 4.8, used in the Windows packages, no longer get security updates.

### SHA-256

```
e3e70d8195194e5aa996c199d18534039699c67b8f6a844a4523dd92a124ade3  Tonos-1.1.0-android.apk
d0acb1580810ed25b0f241227d3032a672ac0ac7f2df2c0301694e2eba8c5abc  Tonos-1.1.0-linux-x86_64.AppImage
d23a23ec0f1b3a25a84de6b34b716d8482790efa2cd8265f409986f5c47bba5a  Tonos-1.1.0-win-x64-portable.zip
180c2a70ed2e57d52c0203e8941bdee2918bcd4cac8a57bd99c1534fd90e7fb2  Tonos-1.1.0-win-x86-portable.zip
ec356788d065b3047027398abd12f72015f8679e053df305912f433fb5106315  Tonos-1.1.0-winxp-x86-portable.zip
```

## Ελληνικά

Το Tonos παίζει ακουστικές συχνότητες από 0,1 έως 22000 Hz. Δεν αντικαθιστά ιατρική φροντίδα.

Αυτή η έκδοση προσθέτει εφαρμογή για Android και συχνότητες έως τα 22000 Hz.

### Τι νέο υπάρχει από την 1.0.3

- **Εφαρμογή για Android** 7 ή νεότερο, με τον ίδιο κατάλογο, τους ίδιους τύπους ήχου, τα ίδια όρια, γλώσσες και θέματα. Παίζει με κλειστή
  οθόνη και σταματά σε κλήση. Δεν έχει άδεια διαδικτύου, διαφήμιση ή παρακολούθηση.
- **Εύρος έως τα 22000 Hz** για καθαρούς τόνους, αντί για 1000 Hz. Ο ρυθμός ενός διακροτήματος φτάνει όπως πριν έως τα 1000 Hz.
- **Μεγαλύτερος κατάλογος**: 85 ήχοι (πριν 55) και 20 καταχωρίσεις μόνο για ενημέρωση (πριν 11), με 56 πηγές. Νέα φίλτρα ανά εφαρμογή και
  ανά εύρος συχνοτήτων.
- **Εφαρμογές**: η αναπαραγωγή και ο κατάλογος δείχνουν για τι έχει χρησιμοποιηθεί ή μελετηθεί κάθε ήχος, για παράδειγμα ύπνος ή έλεγχος
  ακοής, με την πηγή, και αν μελετήθηκε, είναι καθιερωμένη χρήση ή είναι ισχυρισμός χωρίς απόδειξη.
- **Τσάκρα**: τα 396, 417, 528, 639, 741, 852 και 963 Hz δείχνουν και το τσάκρα με το οποίο τα αντιστοιχίζουν σύγχρονα κείμενα. Είναι
  ισχυρισμός χωρίς απόδειξη. Οι δύο πηγές του, [55] και [56], προστέθηκαν στο πρόγραμμα και δεν υπάρχουν στον αρχικό κατάλογο.
- **Σελίδα «Τεκμηρίωση»**: τι σημαίνει και τι δεν σημαίνει κάθε βαθμός τεκμηρίωσης.
- **Επισήμανση ακουστικών**: απαραίτητα στερεοφωνικά σε κάθε διωτικό διακρότημα, συνιστώνται όταν ό,τι ακούγεται είναι κάτω από 150 Hz.
- **Προστασία σε χαμηλούς και υψηλούς τόνους**: από τα 8000 Hz η στάθμη δεν ξεπερνά ποτέ τα −18 dBFS, και από τα 16000 Hz τα −30 dBFS. Το
  Tonos προειδοποιεί πριν από τον πρώτο τόνο που ίσως δεν ακούτε. Όταν περνάτε από τέτοιον ή από χαμηλό τόνο σε έναν που ακούγεται
  καλύτερα, ένταση πάνω από 20% επιστρέφει στο 20%.

### Διορθώσεις

- Τα ελληνικά μπορούσαν να εμφανίζονται ως κουτάκια στα Windows XP και σε Linux χωρίς ελληνική γραμματοσειρά. Η έκδοση για υπολογιστή έχει
  πλέον μέσα τη δική της γραμματοσειρά.
- Ο ήχος παράγεται πλέον στον ρυθμό δειγματοληψίας της συσκευής σας. Αν η συσκευή δεν φτάνει μια συχνότητα, το Tonos μένει σιωπηλό και το γράφει.

### Ποιο αρχείο να κατεβάσετε

| Αρχείο | Σύστημα |
|---|---|
| `Tonos-1.1.0-win-x64-portable.zip` | Windows 7 SP1 ή νεότερα, 64-bit |
| `Tonos-1.1.0-win-x86-portable.zip` | Windows 7 SP1 ή νεότερα, 32-bit |
| `Tonos-1.1.0-winxp-x86-portable.zip` | Windows XP SP3, 32-bit |
| `Tonos-1.1.0-linux-x86_64.AppImage` | Linux 64-bit, glibc 2.39 ή νεότερη (Ubuntu 24.04 και μετά) |
| `Tonos-1.1.0-android.apk` | Android 7 ή νεότερο |

**Windows**: αποσυμπιέστε ολόκληρο το zip σε τοπικό δίσκο, π.χ. στον `C:`, και ανοίξτε το `Tonos.exe`. Από κοινόχρηστο φάκελο ή
φάκελο δικτύου μπορεί να μην ανοίξει. Τα αρχεία δεν έχουν ψηφιακή υπογραφή, οπότε το SmartScreen μπορεί να δείξει προειδοποίηση.

**Linux**: τρέξτε μία φορά `chmod +x Tonos-1.1.0-linux-x86_64.AppImage` και ανοίξτε το αρχείο.

**Android**: ανοίξτε το APK στο κινητό και επιτρέψτε την εγκατάσταση από την εφαρμογή με την οποία το ανοίξατε. Αν είχατε παλιό δοκιμαστικό
APK και το Android δεν δέχεται το νέο, απεγκαταστήστε πρώτα το παλιό. Με την απεγκατάσταση σβήνονται και οι αποθηκευμένες συχνότητές σας.

### Τι δοκιμάστηκε

- Τα τρία πακέτα για Windows άνοιξαν, έπαιξαν και έκλεισαν σε Wine. Μετά ο δημιουργός τα έτρεξε σε μηχανές VirtualBox
  με Windows 7 32-bit, Windows 7 SP1 64-bit και Windows XP SP3.
- Το AppImage δοκιμάστηκε σε έναν υπολογιστή με Linux.
- Το APK δοκιμάστηκε σε εικονικά κινητά (Android emulator) με Android 7, 13 και 17, και ο δημιουργός το δοκίμασε σε εκείνο με Android 17.

### Γνωστά όρια

- Σε Windows 8, 10 και 11, σε άλλες διανομές Linux και σε πραγματικό κινητό δεν έχει δοκιμαστεί.
- Στα Windows XP ο ήχος παράγεται πάντα στα 48 kHz. Αν η κάρτα ήχου δεν υποστηρίζει αυτόν τον ρυθμό, τον μετατρέπουν τα Windows, και σε πολύ
  υψηλές συχνότητες μπορεί να ακουστεί λάθος τόνος.
- Στα Windows XP, το `taskkill` χωρίς `/F` κλείνει το παράθυρο αλλά μπορεί να μείνει η διεργασία. Με το X κλείνει κανονικά.
- Οι Python 3.8, Python 3.4, Qt 5.15.2 και Qt 4.8 των πακέτων για Windows δεν παίρνουν πια ενημερώσεις ασφαλείας.

### SHA-256

```
e3e70d8195194e5aa996c199d18534039699c67b8f6a844a4523dd92a124ade3  Tonos-1.1.0-android.apk
d0acb1580810ed25b0f241227d3032a672ac0ac7f2df2c0301694e2eba8c5abc  Tonos-1.1.0-linux-x86_64.AppImage
d23a23ec0f1b3a25a84de6b34b716d8482790efa2cd8265f409986f5c47bba5a  Tonos-1.1.0-win-x64-portable.zip
180c2a70ed2e57d52c0203e8941bdee2918bcd4cac8a57bd99c1534fd90e7fb2  Tonos-1.1.0-win-x86-portable.zip
ec356788d065b3047027398abd12f72015f8679e053df305912f433fb5106315  Tonos-1.1.0-winxp-x86-portable.zip
```
