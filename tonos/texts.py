"""Κείμενα που χρησιμοποιούνται σε περισσότερες από μία σελίδες."""
from __future__ import annotations

from tonos.i18n import hz, num, tr
from tonos.presets import CHAKRA_MORE, CHAKRA_NOTE, USE_NAMES, USE_STATUS, USE_STIMULUS
from tonos.synth import (AM, AUDIBLE_MIN, BB, BEAT_KINDS, CARRIER_MIN, HIGH_TONE, MB, NOISE_KINDS, PN, PT, VERY_HIGH_TONE,
                         WN, Spec)


def kind_name(kind: str) -> str:
    return {
        PT: tr("Καθαρός τόνος", "Pure tone"),
        BB: tr("Διωτικό διακρότημα", "Binaural beat"),
        MB: tr("Μονοφωνικό διακρότημα", "Monaural beat"),
        AM: tr("Διαμόρφωση πλάτους", "Amplitude modulation"),
        WN: tr("Λευκός θόρυβος", "White noise"),
        PN: tr("Ροζ θόρυβος", "Pink noise"),
        # ερεθίσματα που δεν παίζει το πρόγραμμα
        "MT": tr("Μουσική", "Music"),
        "MTB": tr("Ζώνη πολλών τόνων", "Multi-tone band"),
        "MIX": tr("Σύνθετοι ήχοι", "Complex sounds"),
        "NM": tr("Φιλτραρισμένη μουσική", "Filtered music"),
        "SP": tr("Ομιλία", "Speech"),
        "HL": tr("Ακοόγραμμα, όχι ήχος", "Audiogram, not sound"),
        "RNG": tr("Ζώνη συχνοτήτων, όχι ένας τόνος", "Frequency band, not a single tone"),
        "EEG": tr("Ζώνη EEG, όχι ήχος", "EEG band, not sound"),
        "EM": tr("Ηλεκτρομαγνητική, όχι ήχος", "Electromagnetic, not sound"),
        "IF": tr("Υπόηχος", "Infrasound"),
        "CL": tr("Συγχρονισμένο με EEG", "EEG-synchronised"),
        "VAT": tr("Μηχανική δόνηση", "Mechanical vibration"),
        "GENUS": tr("Φως και ήχος μαζί", "Light and sound together"),
    }[kind]


def kind_help(kind: str) -> str:
    return {
        PT: tr("Η ίδια η ακουστική συχνότητα, ίδια και στα δύο αυτιά.",
               "The acoustic frequency itself, identical in both ears."),
        BB: tr("Διαφορετικός τόνος σε κάθε αυτί. Ο ρυθμός είναι η διαφορά τους και γίνεται αντιληπτός μόνο με "
               "στερεοφωνικά ακουστικά.",
               "A different tone in each ear. The rhythm is their difference and is perceived only with stereo "
               "headphones."),
        MB: tr("Δύο τόνοι αναμειγνύονται στο ίδιο σήμα και η ένταση πάλλεται πραγματικά. Ακούγεται και από ηχεία.",
               "Two tones are mixed into one signal and the loudness really pulsates. It also works on speakers."),
        AM: tr("Ένας ακουστός τόνος δυναμώνει και χαμηλώνει με τον ρυθμό που επιλέγετε. Ακούγεται και από ηχεία.",
               "An audible tone gets louder and softer at the rate you choose. It also works on speakers."),
        WN: tr("Ίση ισχύς σε όλες τις συχνότητες. Δεν έχει μία συγκεκριμένη συχνότητα.",
               "Equal power at all frequencies. It has no single frequency."),
        PN: tr("Ισχύς που μειώνεται όσο ανεβαίνει η συχνότητα. Δεν έχει μία συγκεκριμένη συχνότητα.",
               "Power decreases as frequency rises. It has no single frequency."),
    }[kind]


def headline(spec: Spec) -> str:
    return kind_name(spec.kind) if spec.kind in NOISE_KINDS else hz(spec.freq)


def describe(spec: Spec) -> str:
    """Τι ακριβώς φτάνει στα αυτιά."""
    low, high = spec.tones()
    if spec.kind == PT:
        t = tr("Καθαρός τόνος, ίδιος και στα δύο αυτιά", "Pure tone, identical in both ears")
    elif spec.kind == BB:
        t = tr(f"Διωτικό διακρότημα: αριστερά {hz(low)}, δεξιά {hz(high)}",
               f"Binaural beat: left {hz(low)}, right {hz(high)}")
    elif spec.kind == MB:
        t = tr(f"Μονοφωνικό διακρότημα: {hz(low)} και {hz(high)} μαζί",
               f"Monaural beat: {hz(low)} and {hz(high)} together")
    elif spec.kind == AM:
        t = tr(f"Τόνος {hz(low)} που πάλλεται {num(spec.freq)} φορές το δευτερόλεπτο",
               f"{hz(low)} tone pulsating {num(spec.freq)} times per second")
    else:
        return tr("Στερεοφωνικά ίδιος θόρυβος", "Identical noise in both ears")
    if spec.noise != "none" and spec.noise_level > 0:
        t += tr(", με ροζ θόρυβο", ", with pink noise") if spec.noise == "pink" else \
            tr(", με λευκό θόρυβο", ", with white noise")
    return t


def out_of_reach(rate: int) -> str:
    return tr(f"Η έξοδος ήχου δουλεύει στα {num(rate)} Hz και δεν μπορεί να αποδώσει αυτόν τον τόνο. Δεν παίζει τίποτε, "
              "για να μην ακουστεί λάθος συχνότητα. Επιλέξτε άλλη έξοδο ή ρυθμίστε τη συσκευή στα 48000 Hz.",
              f"The audio output runs at {num(rate)} Hz and cannot reproduce this tone. Nothing is played, so that you do "
              "not hear a wrong frequency. Choose another output or set the device to 48000 Hz.")


def high_tone_question() -> str:
    return tr("Πάνω από 8000 Hz ένας τόνος μπορεί να παίζει δυνατά χωρίς να τον ακούτε, ιδίως μετά τα 40.\n\n"
              "• Μην ανεβάσετε την ένταση για να τον ακούσετε.\n"
              "• Δεν είναι εξέταση ακοής: πολλά ηχεία και ακουστικά δεν τον αποδίδουν.\n"
              "• Μπορεί να ενοχλεί παιδιά και ζώα που τον ακούν.\n"
              "• Σταματήστε αν νιώσετε ενόχληση, πονοκέφαλο ή εμβοές.\n\n"
              "Η στάθμη αυτών των τόνων περιορίζεται αυτόματα.",
              "Above 8000 Hz a tone can be playing loudly without you hearing it, especially after the age of 40.\n\n"
              "• Do not raise the volume to hear it.\n"
              "• It is not a hearing test: many speakers and headphones do not reproduce it.\n"
              "• It may disturb children and animals that can hear it.\n"
              "• Stop if you feel discomfort, a headache or tinnitus.\n\n"
              "The level of these tones is limited automatically.")


def advice(spec: Spec, auto: bool) -> tuple[str, bool]:
    """(εξήγηση, είναι προειδοποίηση) για την τρέχουσα ρύθμιση."""
    f, low = spec.freq, spec.tones()[0]
    if spec.kind == PT and f >= VERY_HIGH_TONE:
        return tr("Οι περισσότεροι ενήλικες δεν ακούν τόσο ψηλά, και πολλά ηχεία δεν το αποδίδουν. Ο τόνος παίζει ακόμη κι "
                  "αν δεν τον ακούτε. Μην ανεβάσετε την ένταση. Η στάθμη περιορίζεται στα −30 dBFS.",
                  "Most adults cannot hear this high, and many speakers do not reproduce it. The tone is playing even if "
                  "you do not hear it. Do not raise the volume. The level is limited to −30 dBFS."), True
    if spec.kind == PT and f >= HIGH_TONE:
        return tr("Τόσο υψηλοί τόνοι ακούγονται λιγότερο όσο μεγαλώνουμε. Ο τόνος παίζει ακόμη κι αν δεν τον ακούτε. Μην "
                  "ανεβάσετε την ένταση. Η στάθμη περιορίζεται στα −18 dBFS.",
                  "Tones this high become harder to hear as we age. The tone is playing even if you do not hear it. Do "
                  "not raise the volume. The level is limited to −18 dBFS."), True
    if spec.kind == PT and f < AUDIBLE_MIN:
        return tr(f"Κάτω από περίπου 20 Hz ένας καθαρός τόνος δεν ακούγεται και τα ηχεία δεν τον αποδίδουν. Μην "
                  f"ανεβάσετε την ένταση. Για να ακούσετε ρυθμό {hz(f)}, χρησιμοποιήστε διαμόρφωση ή διακρότημα.",
                  f"Below about 20 Hz a pure tone is not audible and speakers cannot reproduce it. Do not raise the "
                  f"volume. To hear a {hz(f)} rhythm, use modulation or a beat."), True
    if spec.kind in BEAT_KINDS and auto:
        return tr(f"Τα {hz(f)} δεν ακούγονται ως τόνος. Γι’ αυτό παίζει ένας ακουστός τόνος {hz(low)} που πάλλεται με "
                  f"ρυθμό {hz(f)}. Δεν είναι το ίδιο ερέθισμα με υπόηχο {hz(f)}.",
                  f"{hz(f)} cannot be heard as a tone. An audible {hz(low)} tone pulsating at {hz(f)} is played "
                  f"instead. It is not the same stimulus as {hz(f)} infrasound."), False
    if spec.kind == AM and low > spec.carrier:
        return tr(f"Ο φορέας ανέβηκε στα {hz(low)}, γιατί πρέπει να είναι τουλάχιστον διπλάσιος από τον ρυθμό.",
                  f"The carrier was raised to {hz(low)}, because it must be at least twice the rate."), True
    if spec.kind in (BB, MB) and spec.centered and spec.carrier - f / 2 < CARRIER_MIN:
        return tr("Ο χαμηλός τόνος κρατήθηκε στα 20 Hz, ώστε να μην πέσει κάτω από το όριο ακοής.",
                  "The low tone was kept at 20 Hz so that it does not fall below the limit of hearing."), True
    if spec.kind == BB and f > 40:
        return tr("Χρειάζονται στερεοφωνικά ακουστικά. Με τόσο μεγάλη διαφορά ακούγονται δύο χωριστοί τόνοι και όχι "
                  "διακρότημα.",
                  "Stereo headphones are required. With such a large difference you hear two separate tones, not a "
                  "beat."), True
    return kind_help(spec.kind), False


def headphone_note(spec: Spec) -> tuple[str, str] | None:
    """(επισήμανση, εξήγηση) για τα ακουστικά, ή None όταν δεν χρειάζεται."""
    return {
        2: (tr("Απαραίτητα στερεοφωνικά ακουστικά", "Stereo headphones required"),
            tr("Χωρίς αυτά δεν δημιουργείται το διωτικό φαινόμενο.",
               "Without them the binaural effect does not occur.")),
        1: (tr("Συνιστώνται ακουστικά", "Headphones recommended"),
            tr("Τα μικρά ηχεία σχεδόν δεν αποδίδουν τόσο χαμηλούς τόνους. Μην ανεβάζετε την ένταση.",
               "Small speakers barely reproduce tones this low. Do not raise the volume.")),
    }.get(spec.headphones())


def safety_points() -> list[str]:
    return [
        tr("Ξεκινήστε με χαμηλή ένταση στη συσκευή σας και ανεβάστε τη σιγά σιγά.",
           "Start with a low volume on your device and raise it gradually."),
        tr("Μην ανεβάζετε την ένταση για να ακούσετε πολύ χαμηλές ή πολύ υψηλές συχνότητες. Μπορεί να παίζουν "
           "δυνατά χωρίς να τις ακούτε.",
           "Do not raise the volume to hear very low or very high frequencies. They may be playing loudly without you "
           "hearing them."),
        tr("Η δυνατή ή πολύωρη ακρόαση μπορεί να βλάψει μόνιμα την ακοή. Κάνετε διαλείμματα.",
           "Loud or prolonged listening can permanently damage hearing. Take breaks."),
        tr("Σταματήστε αμέσως αν νιώσετε ζάλη, ενόχληση ή εμβοές.",
           "Stop immediately if you feel dizziness, discomfort or tinnitus."),
        tr("Μην ακούτε όταν οδηγείτε ή χειρίζεστε μηχανήματα.",
           "Do not listen while driving or operating machinery."),
        tr("Αν έχετε επιληψία ή άλλη πάθηση, ρωτήστε πρώτα τον γιατρό σας.",
           "If you have epilepsy or another condition, ask your doctor first."),
        tr("Καμία συχνότητα δεν αντικαθιστά ιατρική αξιολόγηση ή θεραπεία.",
           "No frequency replaces medical assessment or treatment."),
    ]


def use_line(use, studied="") -> tuple:
    """(ετικέτα, είδος και πηγή), π.χ. («Ύπνος», «Μελετήθηκε [1]»)."""
    tag, status, refs = use
    text = tr(*USE_STATUS[status])
    if studied in USE_STIMULUS and status in "SUNW":
        text += " (" + tr(*USE_STIMULUS[studied]) + ")"
    return tr(*USE_NAMES[tag]), text + " " + " ".join(f"[{n}]" for n in refs)


def uses_note(uses, found) -> str:
    if not uses:
        return tr("Ο κατάλογος δεν αναφέρει εφαρμογή.", "The catalogue reports no use.") if found else \
            tr("Δεν υπάρχει καταγεγραμμένη εφαρμογή στον κατάλογο.", "No use is recorded in the catalogue.")
    out = []
    if any(status in "SU" for _, status, _ in uses):
        out.append(tr("«Μελετήθηκε» δεν σημαίνει ότι αποδείχθηκε.", "“Studied” does not mean proven."))
    chakras = [tag for tag, _, _ in uses if tag.startswith("chakra")]
    if chakras:
        out.append(tr(*CHAKRA_NOTE))
        out += [tr(*CHAKRA_MORE[tag]) for tag in chakras if tag in CHAKRA_MORE]
    return " ".join(out)
