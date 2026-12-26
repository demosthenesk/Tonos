"""Κείμενα που χρησιμοποιούνται σε περισσότερες από μία σελίδες."""
from __future__ import annotations

from tonos.i18n import hz, num, tr
from tonos.synth import AM, AUDIBLE_MIN, BB, BEAT_KINDS, CARRIER_MIN, MB, NOISE_KINDS, PN, PT, WN, Spec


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


def advice(spec: Spec, auto: bool) -> tuple[str, bool]:
    """(εξήγηση, είναι προειδοποίηση) για την τρέχουσα ρύθμιση."""
    f, low = spec.freq, spec.tones()[0]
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


def safety_points() -> list[str]:
    return [
        tr("Ξεκινήστε με χαμηλή ένταση στη συσκευή σας και ανεβάστε τη σιγά σιγά.",
           "Start with a low volume on your device and raise it gradually."),
        tr("Μην ανεβάζετε την ένταση για να ακούσετε πολύ χαμηλές συχνότητες.",
           "Do not raise the volume to hear very low frequencies."),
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
