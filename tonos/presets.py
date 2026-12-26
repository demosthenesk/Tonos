"""Προεπιλογές από τον «Κατάλογο ακουστικών συχνοτήτων 0,1–1.000 Hz» (26/12/2026).

Κάθε κείμενο είναι ζεύγος (ελληνικά, αγγλικά). Οι τίτλοι των πηγών μένουν στην αρχική τους γλώσσα.
Το carrier δηλώνει από πού προέρχεται ο φορέας: "source" (τον δίνει η μελέτη), "app" (επιλογή του προγράμματος)
ή "" (δεν υπάρχει φορέας).
"""
from dataclasses import dataclass, field

from tonos.i18n import hz, tr
from tonos.synth import AM, BB, MB, PT, Spec

GRADES = {
    "A": ("Καθιερωμένη μέτρηση ή ισχυρά τεκμηριωμένο φυσικό ή νευροφυσιολογικό φαινόμενο. Δεν σημαίνει θεραπευτική "
          "αποτελεσματικότητα.",
          "Established measurement or strongly documented physical or neurophysiological phenomenon. It does not mean "
          "therapeutic efficacy."),
    "B": ("Ελεγχόμενες μελέτες ή σύγκλιση δεδομένων, με σημαντικούς περιορισμούς γενίκευσης.",
          "Controlled studies or converging data, with significant limits on generalisation."),
    "C": ("Προκαταρκτική, μικρή ή ετερογενής μελέτη.",
          "Preliminary, small or heterogeneous study."),
    "N": ("Μελέτη που δεν βρήκε σημαντικό αποτέλεσμα για το συγκεκριμένο μέτρο. Δεν αποδεικνύει απόλυτη απουσία "
          "επίδρασης.",
          "A study that found no significant result for the specific outcome. It does not prove a complete absence of "
          "effect."),
    "D": ("Ισχυρισμός, μαρτυρία ή θεωρητικό μοντέλο χωρίς επαρκή ανεξάρτητη επιβεβαίωση.",
          "Claim, testimony or theoretical model without sufficient independent confirmation."),
    "Ø": ("Δεν εντοπίστηκε κατάλληλη ειδική δημοσίευση στην έρευνα του καταλόγου.",
          "No suitable specific publication was found in the catalogue's search."),
}

SOURCES = {
    1: ("Binaural beats at 0.25 Hz shorten the latency to slow-wave sleep during daytime naps (2024). Scientific "
        "Reports.", "https://pubmed.ncbi.nlm.nih.gov/39478090/"),
    2: ("Ngo et al. (2013). Auditory Closed-Loop Stimulation of the Sleep Slow Oscillation Enhances Memory. Neuron.",
        "https://doi.org/10.1016/j.neuron.2013.03.006"),
    3: ("Ngo et al. (2013). Induction of slow oscillations by rhythmic acoustic stimulation. Journal of Sleep "
        "Research.", "https://doi.org/10.1111/j.1365-2869.2012.01039.x"),
    4: ("Lane et al. (1998). Binaural auditory beats affect vigilance performance and mood. Physiology & Behavior.",
        "https://pubmed.ncbi.nlm.nih.gov/9423966/"),
    5: ("The Health Effects of 72 Hours of Simulated Wind Turbine Infrasound (2023). Environmental Health "
        "Perspectives.", "https://doi.org/10.1289/EHP10757"),
    6: ("Jirakittayakorn & Wongsawat (2018). A Novel Insight of Effects of a 3-Hz Binaural Beat on Sleep Stages "
        "During Sleep. Frontiers in Human Neuroscience.", "https://doi.org/10.3389/fnhum.2018.00387"),
    7: ("The effect of auditory stimulation using delta binaural beat for a better sleep and post-sleep mood: A pilot "
        "study (2022).", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9125055/"),
    8: ("López-Caballero & Escera (2017). Binaural Beat: A Failure to Enhance EEG Power and Emotional Arousal. "
        "Frontiers in Human Neuroscience.", "https://doi.org/10.3389/fnhum.2017.00557"),
    9: ("Jirakittayakorn & Wongsawat (2017). Brain Responses to a 6-Hz Binaural Beat. Frontiers in Neuroscience.",
        "https://doi.org/10.3389/fnins.2017.00365"),
    10: ("Chaieb et al. (2017). The Impact of Monaural Beat Stimulation on Anxiety and Cognition. Frontiers in Human "
         "Neuroscience.", "https://doi.org/10.3389/fnhum.2017.00251"),
    11: ("Effect of Binaural Beats on Affective Symptoms and Performance on the Digit Span Test (2025).",
         "https://pubmed.ncbi.nlm.nih.gov/41216069/"),
    12: ("The Impact of the Schumann Resonances on Human and Mammalian Physiology (NASA-hosted document).",
         "https://science.nasa.gov/wp-content/uploads/2023/05/"
         "154_48a5766284d47dc2523cb38d856654f6_STOLCVIKTOR.pdf"),
    13: ("Reedijk, Bolders & Hommel (2013). The impact of binaural beats on creativity. Frontiers in Human "
         "Neuroscience.", "https://doi.org/10.3389/fnhum.2013.00786"),
    14: ("Auditory Steady-State Response. StatPearls, NCBI Bookshelf.",
         "https://www.ncbi.nlm.nih.gov/books/NBK597346/"),
    15: ("Effects of gamma frequency binaural beats on attention and anxiety (2023).",
         "https://pubmed.ncbi.nlm.nih.gov/37359672/"),
    16: ("MIT (2022). Small studies of 40-hertz sensory stimulation confirm safety, suggest Alzheimer's benefits.",
         "https://news.mit.edu/2022/"
         "small-studies-40hz-sensory-stimulation-confirm-safety-suggest-alzheimers-benefits-1213"),
    17: ("Exploring vibroacoustic therapy in adults experiencing pain: a scoping review (2022). BMJ Open.",
         "https://doi.org/10.1136/bmjopen-2020-046591"),
    18: ("Cook, Pajot & Leuchter (2008). Ancient Architectural Acoustic Resonance Patterns and Regional Brain "
         "Activity. Time and Mind.", "https://doi.org/10.2752/175169608783489099"),
    19: ("Monroe Institute. The History of Sound at the Monroe Institute.",
         "https://www.monroeinstitute.org/pages/the-history-of-sound-at-the-monroe-institute"),
    21: ("Ingendoh, Posny & Heine (2023). Binaural beats to entrain the brain? PLOS ONE.",
         "https://doi.org/10.1371/journal.pone.0286023"),
    22: ("Psi Encyclopedia, Society for Psychical Research. Ganzfeld ESP.",
         "https://open-data.spr.ac.uk/articles/ganzfeld-esp/"),
    23: ("Meditative Mind (2017). All 9 Solfeggio Frequencies.", "https://www.youtube.com/watch?v=goyZbut_KFY"),
    24: ("ASHA. Guidelines for Manual Pure-Tone Threshold Audiometry.", "https://www.asha.org/policy/gl2005-00014/"),
    25: ("Calamassi & Pomponi (2019). Music Tuned to 440 Hz Versus 432 Hz and the Health Effects. Explore.",
         "https://pubmed.ncbi.nlm.nih.gov/31031095/"),
    26: ("Aravena, Almonacid & Mancilla (2020). Effect of music at 432 Hz and 440 Hz on dental anxiety and salivary "
         "cortisol levels. Journal of Applied Oral Science.", "https://doi.org/10.1590/1678-7757-2019-0601"),
    27: ("Bozok et al. (2026). Acute Music-Frequency Exposure Modulates Salivary Stress and Neurotrophic Markers in "
         "Young Adults. Brain and Behavior.", "https://doi.org/10.1002/brb3.71452"),
    28: ("Akimoto et al. (2018). Effect of 528 Hz Music on the Endocrine System and Autonomic Nervous System. Health.",
         "https://doi.org/10.4236/health.2018.109088"),
    30: ("World Health Organization. Deafness and hearing loss: Safe listening.",
         "https://www.who.int/news-room/questions-and-answers/item/deafness-and-hearing-loss-safe-listening"),
}

# Ευρέως διαδεδομένοι ισχυρισμοί: καταγράφονται ως ισχυρισμοί, με σταθερή επισήμανση.
SOLFEGGIO = (
    "Η πηγή [23] καταγράφει δημοφιλείς ισχυρισμούς, όχι την αλήθεια τους. Δεν τεκμηριώνεται ότι αυτές οι τιμές "
    "αποτελούσαν το ιστορικό γρηγοριανό σύστημα.",
    "Source [23] records popular claims, not their truth. There is no evidence that these values were part of the "
    "historical Gregorian system.")
MUSIC = (
    "Οι μελέτες αφορούσαν μουσική σε αυτό το κούρδισμα, όχι καθαρό τόνο. Ο τόνος που παίζει το πρόγραμμα δεν είναι το "
    "ερέθισμα που μελετήθηκε.",
    "The studies used music in this tuning, not a pure tone. The tone played by the program is not the stimulus that "
    "was studied.")
LOPEZ = (
    "Στη μελέτη ο ένας τόνος ήταν σταθερός στα 373 Hz. Ποιο αυτί τον δεχόταν δεν αναφέρεται. Ροζ θόρυβος ακουγόταν "
    "πριν και μετά, όχι μαζί με το διακρότημα.",
    "In the study one tone was fixed at 373 Hz. Which ear received it is not stated. Pink noise was played before and "
    "after the beat, not together with it.")
STUDY11 = (
    "Πρωτόκολλο μελέτης: {} Hz με ροζ θόρυβο, 15 λεπτά. Η στάθμη του θορύβου και η αντιστοίχιση των τόνων στα αυτιά "
    "είναι επιλογές του προγράμματος.",
    "Study protocol: {} Hz with pink noise, 15 minutes. The noise level and which ear gets which tone are choices made "
    "by the program.")
CHAIEB = (
    "Στη μελέτη οι δύο τόνοι ξεκινούσαν από {} Hz και ανέβαιναν σταδιακά. Εδώ μένουν σταθεροί στο αρχικό ζεύγος.",
    "In the study the two tones started at {} Hz and gradually rose. Here they stay fixed at the starting pair.")
REEDIJK = (
    "Στη μελέτη: αριστερά {} Hz, δεξιά {} Hz, με λευκό θόρυβο, 3 λεπτά. Η στάθμη του θορύβου είναι επιλογή του "
    "προγράμματος.",
    "In the study: left {} Hz, right {} Hz, with white noise, 3 minutes. The noise level is a choice made by the "
    "program.")


def _fmt(pair, *a):
    return pair[0].format(*a), pair[1].format(*a)


@dataclass(frozen=True)
class Preset:
    id: str
    spec: Spec
    grade: tuple
    finding: tuple                 # τι αναφέρεται στη βιβλιογραφία
    sources: tuple = ()
    claim: tuple = ()              # μεταφυσικός ή δημοφιλής ισχυρισμός, αν υπάρχει
    note: tuple = ()
    carrier: str = ""              # "source", "app" ή ""
    studied: str = ""              # κωδικός του ερεθίσματος της μελέτης, αν διαφέρει από αυτό που παίζει
    grade_note: tuple = ()

    @property
    def grade_text(self):
        t = " / ".join(self.grade)
        return f"{t} ({tr(*self.grade_note)})" if self.grade_note else t

    @property
    def refs(self):
        return " ".join(f"[{s}]" for s in self.sources)

    def title(self):
        return hz(self.spec.freq)


@dataclass(frozen=True)
class InfoEntry:
    """Καταχώριση που δεν παίζεται: δεν είναι ήχος ή χρειάζεται εξοπλισμό που δεν διαθέτει το πρόγραμμα."""
    id: str
    range: tuple
    code: str
    grade: tuple
    finding: tuple
    why: tuple
    sources: tuple = ()
    sort: float = field(default=0.0)
    grade_note: tuple = ()

    grade_text = Preset.grade_text
    refs = Preset.refs

    def title(self):
        return tr(*self.range)


_EEG = ("ζώνη EEG", "EEG band")
_META = ("μεταφυσικά", "metaphysical")

PRESETS = [
    # -- 0,1–4 Hz
    Preset("am-0.1", Spec(AM, 0.1), ("Ø",),
           ("Δεν εντοπίστηκε ειδική μελέτη ακουστικής επίδρασης. Η χρήση είναι υποθετική.",
            "No specific study of an acoustic effect was found. The use is hypothetical."), carrier="app"),
    Preset("bb-0.25", Spec(BB, 0.25, 250), ("C", "N"),
           ("Σε 12 άτομα δεν επιβεβαιώθηκε συγχρονισμός EEG. Μικρότερη καθυστέρηση εισόδου στα στάδια N2 και N3 σε "
            "ημερήσιο ύπνο έναντι σιωπής.",
            "In 12 people EEG entrainment was not confirmed. Shorter latency to sleep stages N2 and N3 during a daytime "
            "nap compared with silence."), (1,), carrier="source", grade_note=("N για το EEG", "N for EEG")),
    Preset("am-0.8", Spec(AM, 0.8), ("C",),
           ("Μελετήθηκε αν ρυθμικός ήχος επάγει αργές ταλαντώσεις στον ύπνο. Δεν συνεπάγεται από μόνο του θεραπεία "
            "αϋπνίας.",
            "Research examined whether rhythmic sound induces slow oscillations in sleep. This does not by itself imply "
            "a treatment for insomnia."), (3,), carrier="app",
           note=("Η διαμόρφωση προσεγγίζει τον ρυθμό της μελέτης, όχι το ακριβές ερέθισμα.",
                 "The modulation approximates the study's rhythm, not its exact stimulus.")),
    Preset("bb-1", Spec(BB, 1, 250), ("C", "N"),
           ("Στη μελέτη 0,25/1 Hz δεν διαπιστώθηκε αξιόπιστος συγχρονισμός EEG. Μικρές προηγούμενες μελέτες ύπνου, "
            "ανεπαρκής επιβεβαίωση.",
            "The 0.25/1 Hz study found no reliable EEG entrainment. Small earlier sleep studies, insufficient "
            "confirmation."), (1,), carrier="app", grade_note=("N για το EEG", "N for EEG")),
    Preset("bb-1.5", Spec(BB, 1.5, 250), ("C", "D"),
           ("Συνδυασμός 1,5 και 4 Hz: χειρότερη εγρήγορση συγκριτικά με τα 16/24 Hz. Ο συγχρονισμός EEG δεν ελέγχθηκε "
            "άμεσα.",
            "Combination of 1.5 and 4 Hz: poorer vigilance compared with 16/24 Hz. EEG entrainment was not tested "
            "directly."), (4, 19), carrier="app",
           claim=("Γενική σύνδεση των ζωνών δέλτα και θήτα με βαθιά χαλάρωση στο μοντέλο Monroe.",
                  "General association of the delta and theta bands with deep relaxation in the Monroe model."),
           note=("Η μελέτη συνδύαζε δύο ρυθμούς. Το πρόγραμμα παίζει έναν κάθε φορά.",
                 "The study combined two rhythms. The program plays one at a time."),
           grade_note=("D για τα μεταφυσικά", "D for metaphysical claims")),
    Preset("bb-2", Spec(BB, 2, 250), ("Ø", "D"),
           ("Δεν απομονώθηκε ειδικό αποτέλεσμα των 2 Hz στην έρευνα του καταλόγου.",
            "No specific effect of 2 Hz was isolated in the catalogue's search."), (19,),
           claim=("Γενική συσχέτιση με τη ζώνη δέλτα.", "General association with the delta band."), carrier="app"),
    Preset("bb-3", Spec(BB, 3, 250), ("C",),
           ("Σε 24 άτομα, αύξηση της διάρκειας του σταδίου N3 και μείωση της καθυστέρησής του. Μεταβολή της "
            "αρχιτεκτονικής του ύπνου, όχι θεραπεία αϋπνίας.",
            "In 24 people, longer N3 duration and shorter N3 latency. A change in sleep architecture, not a treatment "
            "for insomnia."), (6,),
           claim=("Γενική συσχέτιση με τη ζώνη δέλτα.", "General association with the delta band."), carrier="source",
           note=("Στη μελέτη: αριστερά 250 Hz, δεξιά 253 Hz.", "In the study: left 250 Hz, right 253 Hz.")),
    Preset("bb-3-174", Spec(BB, 3, 174), ("C",),
           ("Πιλοτική διερεύνηση ύπνου και διάθεσης μετά τον ύπνο, με 174/177 Hz.",
            "Pilot investigation of sleep and post-sleep mood, using 174/177 Hz."), (7,), carrier="source",
           note=("Στη μελέτη: αριστερά 174 Hz, δεξιά 177 Hz, 90 λεπτά. Δεν τεκμηριώνει τον τόνο Solfeggio των 174 Hz.",
                 "In the study: left 174 Hz, right 177 Hz, 90 minutes. It does not support the 174 Hz Solfeggio "
                 "tone.")),
    Preset("bb-4", Spec(BB, 4, 250), ("C", "D"),
           ("Συνδυασμός 1,5 και 4 Hz: χειρότερη εγρήγορση συγκριτικά με τα 16/24 Hz. Ο συγχρονισμός EEG δεν ελέγχθηκε "
            "άμεσα.",
            "Combination of 1.5 and 4 Hz: poorer vigilance compared with 16/24 Hz. EEG entrainment was not tested "
            "directly."), (4, 19), carrier="app",
           claim=("Γενική σύνδεση των ζωνών δέλτα και θήτα με βαθιά χαλάρωση στο μοντέλο Monroe.",
                  "General association of the delta and theta bands with deep relaxation in the Monroe model."),
           note=("Η μελέτη συνδύαζε δύο ρυθμούς. Το πρόγραμμα παίζει έναν κάθε φορά.",
                 "The study combined two rhythms. The program plays one at a time."),
           grade_note=("D για τα μεταφυσικά", "D for metaphysical claims")),
    # -- 4–13 Hz
    Preset("bb-4.53", Spec(BB, 4.53, 373), ("N",),
           ("Δεν αυξήθηκε η ισχύς EEG στη ζώνη-στόχο. Δεν επιβεβαιώθηκε επίδραση στη συναισθηματική διέγερση.",
            "EEG power in the target band did not increase. No effect on emotional arousal was confirmed."), (8,),
           carrier="source", note=LOPEZ),
    Preset("bb-5", Spec(BB, 5, 250), ("D",),
           ("Ισχυρισμός Monroe για ενίσχυση της ζώνης θήτα. Η γενική υπόθεση παραμένει αβέβαιη.",
            "Monroe claim of theta enhancement. The general hypothesis remains uncertain."), (19, 21), carrier="app",
           claim=("Διευρυμένη επίγνωση στο μοντέλο Monroe.", "Expanded awareness in the Monroe model.")),
    Preset("bb-6-250", Spec(BB, 6, 250), ("C",),
           ("Σε 28 άτομα παρατηρήθηκε αύξηση της ζώνης θήτα σε μικρή ελεγχόμενη μελέτη, και μείωση έντασης.",
            "In 28 people an increase in theta was observed in a small controlled study, with reduced tension."), (9,),
           claim=("Συνδέεται με τον διαλογισμό. Δεν αποτελεί απόδειξη παραφυσικού φαινομένου.",
                  "Associated with meditation. It is not evidence of a paranormal phenomenon."), carrier="source",
           note=("Στη μελέτη: αριστερά 250 Hz, δεξιά 256 Hz, 30 λεπτά.",
                 "In the study: left 250 Hz, right 256 Hz, 30 minutes.")),
    Preset("mb-6", Spec(MB, 6, 110, True), ("C",),
           ("Μειωμένο περιστασιακό άγχος έναντι ελέγχου. Δεν καθιερώθηκε ειδικός νευρικός μηχανισμός.",
            "Reduced state anxiety compared with control. No specific neural mechanism was established."), (10,),
           carrier="source", note=_fmt(CHAIEB, "107/113")),
    Preset("bb-6-340", Spec(BB, 6, 340, True, noise="pink"), ("N",),
           ("Δεν άλλαξαν πίεση, σφυγμός ή δερματική αγωγιμότητα. Καμία σημαντική βελτίωση μνήμης ή άγχους.",
            "Blood pressure, pulse and skin conductance did not change. No significant improvement in memory or "
            "anxiety."), (11,), carrier="source", note=_fmt(STUDY11, "343/337")),
    Preset("bb-7", Spec(BB, 7, 250), ("Ø", "D"),
           ("Δεν εντοπίστηκε επαρκής ειδική μελέτη μόνο για τα 7 Hz.",
            "No sufficient specific study of 7 Hz alone was found."), (19,), carrier="app",
           claim=("Γενική συσχέτιση της ζώνης θήτα με εσωτερικές εμπειρίες.",
                  "General association of the theta band with inner experiences.")),
    Preset("bb-8.97", Spec(BB, 8.97, 373), ("N",),
           ("Δεν επιβεβαιώθηκε αύξηση της ισχύος EEG στη ζώνη-στόχο ούτε επίδραση στη συναισθηματική διέγερση.",
            "Neither an increase in EEG power in the target band nor an effect on emotional arousal was confirmed."),
           (8,), carrier="source", note=LOPEZ),
    Preset("mb-10", Spec(MB, 10, 110, True), ("C",),
           ("Μείωση περιστασιακού άγχους. Δεν αποδείχθηκε ειδικός νευρικός μηχανισμός.",
            "Reduced state anxiety. No specific neural mechanism was demonstrated."), (10,), carrier="source",
           note=_fmt(CHAIEB, "105/115")),
    Preset("bb-10-340", Spec(BB, 10, 340, True, noise="pink"), ("C", "N"),
           ("Δεν μεταβλήθηκαν σημαντικά οι φυσιολογικοί δείκτες, η μνήμη ή το άγχος. Σε εκ των υστέρων ανάλυση φάνηκε "
            "μείωση του στρες, που όμως δεν αντέχει σε διόρθωση πολλαπλών συγκρίσεων, κατά τους ίδιους τους συγγραφείς.",
            "Physiological measures, memory and anxiety did not change significantly. A post hoc analysis showed reduced "
            "stress, but by the authors' own account it does not survive correction for multiple comparisons."),
           (11,), carrier="source", note=_fmt(STUDY11, "345/335")),
    Preset("bb-10-creative", Spec(BB, 10, 340, True, noise="white"), ("C",),
           ("Μελετήθηκε η αποκλίνουσα (δημιουργική) σκέψη. Το αποτέλεσμα εξαρτιόταν από ατομικές διαφορές.",
            "Divergent (creative) thinking was studied. The result depended on individual differences."), (13,),
           carrier="source", note=_fmt(REEDIJK, 335, 345)),
    # -- 13–100 Hz
    Preset("bb-16-24a", Spec(BB, 16, 250), ("C",),
           ("Συνδυασμός 16 και 24 Hz: καλύτερη ανίχνευση στόχων και λιγότερη αρνητική διάθεση έναντι 1,5/4 Hz σε "
            "29 άτομα. Ο συγχρονισμός EEG δεν ελέγχθηκε.",
            "Combination of 16 and 24 Hz: better target detection and less negative mood than 1.5/4 Hz in 29 people. "
            "EEG entrainment was not tested."), (4,), carrier="app",
           note=("Η μελέτη συνδύαζε δύο ρυθμούς. Το πρόγραμμα παίζει έναν κάθε φορά.",
                 "The study combined two rhythms. The program plays one at a time.")),
    Preset("bb-16-340", Spec(BB, 16, 340, True, noise="pink"), ("N",),
           ("Δεν μεταβλήθηκαν οι φυσιολογικοί δείκτες. Δεν βελτιώθηκαν η μνήμη ή το άγχος.",
            "Physiological measures did not change. Memory and anxiety did not improve."), (11,), carrier="source",
           note=_fmt(STUDY11, "348/332")),
    Preset("bb-17.93", Spec(BB, 17.93, 373), ("N",),
           ("Δεν διαπιστώθηκε αύξηση της ισχύος EEG ούτε επίδραση στην ψυχοφυσιολογική διέγερση.",
            "No increase in EEG power and no effect on psychophysiological arousal were found."), (8,),
           carrier="source", note=LOPEZ),
    Preset("pt-20", Spec(PT, 20), ("A", "Ø"),
           ("Κοντά στο συμβατικό κάτω όριο ακοής για καθαρό τόνο. Καμία ειδική επιβεβαιωμένη ιδιότητα.",
            "Close to the conventional lower limit of hearing for a pure tone. No specific confirmed property."), (14,),
           note=("Τα περισσότερα ηχεία και ακουστικά δεν αποδίδουν τα 20 Hz. Μην ανεβάζετε την ένταση για να "
                 "ακουστεί.",
                 "Most speakers and headphones cannot reproduce 20 Hz. Do not raise the volume to make it audible."),
           grade_note=("A ακουστική, Ø θεραπεία", "A acoustics, Ø therapy")),
    Preset("am-20", Spec(AM, 20, 1000), ("A",),
           ("Κάτω άκρο της ζώνης 20–60 Hz όπου μετριέται νευρική απόκριση σταθερής κατάστασης (ASSR). Δεν τεκμηριώνεται "
            "γενικευμένη ψυχολογική δράση.",
            "Lower end of the 20–60 Hz range where the auditory steady-state response (ASSR) is measured. No general "
            "psychological effect is documented."), (14,), carrier="app",
           grade_note=("μέτρηση", "measurement")),
    Preset("bb-24", Spec(BB, 24, 250), ("C",),
           ("Συνδυασμός 16 και 24 Hz: καλύτερη ανίχνευση στόχων και λιγότερη αρνητική διάθεση έναντι 1,5/4 Hz σε "
            "29 άτομα. Ο συγχρονισμός EEG δεν ελέγχθηκε.",
            "Combination of 16 and 24 Hz: better target detection and less negative mood than 1.5/4 Hz in 29 people. "
            "EEG entrainment was not tested."), (4,), carrier="app",
           note=("Η μελέτη συνδύαζε δύο ρυθμούς. Το πρόγραμμα παίζει έναν κάθε φορά.",
                 "The study combined two rhythms. The program plays one at a time.")),
    Preset("bb-34.49", Spec(BB, 34.49, 373), ("N",),
           ("Δεν ενισχύθηκε η ισχύς EEG στην αναμενόμενη ζώνη. Δεν επιβεβαιώθηκε μεταβολή διέγερσης.",
            "EEG power in the expected band was not enhanced. No change in arousal was confirmed."), (8,),
           carrier="source", note=LOPEZ),
    Preset("am-40", Spec(AM, 40, 1000), ("A",),
           ("Ισχυρή μετρήσιμη ακουστική απόκριση (ASSR), ιδίως στην εγρήγορση. Δεν συνεπάγεται βελτίωση μνήμης.",
            "Strong measurable auditory response (ASSR), especially when awake. It does not imply improved memory."),
           (14,), carrier="app", grade_note=("νευροφυσιολογία", "neurophysiology")),
    Preset("bb-40", Spec(BB, 40, 250), ("N",),
           ("Δεν επιβεβαιώθηκε λειτουργικό όφελος σε 58 ενηλίκους. Καμία σημαντική βελτίωση προσοχής ή άγχους.",
            "No functional benefit was confirmed in 58 adults. No significant improvement in attention or anxiety."),
           (15,), carrier="app"),
    Preset("bb-40-creative", Spec(BB, 40, 340, True, noise="white"), ("C",),
           ("Μελετήθηκε η αποκλίνουσα (δημιουργική) σκέψη. Το αποτέλεσμα εξαρτιόταν από ατομικές διαφορές.",
            "Divergent (creative) thinking was studied. The result depended on individual differences."), (13,),
           carrier="source", note=_fmt(REEDIJK, 320, 360)),
    Preset("mb-40", Spec(MB, 40, 110, True), ("C",),
           ("Ελάττωση περιστασιακού άγχους σε μία μελέτη. Δεν αποδείχθηκε ειδικός νευρικός μηχανισμός.",
            "Reduced state anxiety in one study. No specific neural mechanism was demonstrated."), (10,),
           carrier="source", note=_fmt(CHAIEB, "90/130")),
    Preset("bb-57.3", Spec(BB, 57.3, 373), ("N",),
           ("Δεν επιβεβαιώθηκε συγχρονισμός EEG ούτε ειδική ψυχολογική δράση. Η διαφορά είναι μεγάλη για να γίνει "
            "αντιληπτή ως διακρότημα.",
            "Neither EEG entrainment nor a specific psychological effect was confirmed. The difference is large for the "
            "beat to be perceived."), (8,), carrier="source", note=LOPEZ),
    Preset("am-90", Spec(AM, 90, 1000), ("A",),
           ("Στη ζώνη 80–100 Hz μετριούνται αποκρίσεις με ισχυρή συνεισφορά του εγκεφαλικού στελέχους, χρήσιμες στην "
            "ακοομετρία. Δεν αποδεικνύουν θεραπευτική δράση.",
            "In the 80–100 Hz range, responses with a strong brainstem contribution are measured and are useful in "
            "audiometry. They do not demonstrate a therapeutic effect."), (14,), carrier="app",
           note=("Τα 90 Hz είναι το μέσο της ζώνης, επιλογή του προγράμματος.",
                 "90 Hz is the middle of the range, chosen by the program."),
           grade_note=("διαγνωστική μέτρηση", "diagnostic measurement")),
    Preset("pt-90", Spec(PT, 90), ("C",),
           ("Συγκριτικός τόνος σε πιλοτική μελέτη EEG για την ακουστική αρχαίων χώρων. Δεν αποδείχθηκε ειδικό όφελος.",
            "Comparison tone in a pilot EEG study on the acoustics of ancient sites. No specific benefit was "
            "demonstrated."), (18,)),
    # -- 100–1.000 Hz
    Preset("pt-100", Spec(PT, 100), ("C",),
           ("Συγκριτικός τόνος σε πιλοτική μελέτη EEG για την ακουστική αρχαίων χώρων. Δεν αποδείχθηκε ειδικό όφελος.",
            "Comparison tone in a pilot EEG study on the acoustics of ancient sites. No specific benefit was "
            "demonstrated."), (18,)),
    Preset("pt-110", Spec(PT, 110), ("C", "D"),
           ("Σε 30 υγιείς ενηλίκους καταγράφηκαν διαφορές EEG έναντι 90/100/120/130 Hz. Δεν αποδείχθηκε ειδική έκσταση "
            "ή θεραπεία.",
            "In 30 healthy adults EEG differences were recorded compared with 90/100/120/130 Hz. No specific ecstasy or "
            "therapy was demonstrated."), (18,),
           claim=("Υποθέσεις για τελετουργική ακουστική μεγαλιθικών χώρων.",
                  "Hypotheses about the ritual acoustics of megalithic sites."),
           grade_note=("D για τα μεταφυσικά", "D for metaphysical claims")),
    Preset("pt-111", Spec(PT, 111), ("Ø",),
           ("Η μελέτη των 110 Hz δεν αποδεικνύει ειδική επίδραση των 111 Hz.",
            "The 110 Hz study does not demonstrate a specific effect of 111 Hz."), (18,),
           claim=("Σύγχρονη ερμηνεία ως ιερής ή τελετουργικής συχνότητας.",
                  "Modern interpretation as a sacred or ritual frequency."),
           note=("Η πηγή είναι συναφής, όχι ακριβής.", "The source is related, not exact.")),
    Preset("pt-120", Spec(PT, 120), ("C",),
           ("Συγκριτικός τόνος στην πιλοτική μελέτη αρχαιοακουστικής. Καμία αποδεδειγμένη ειδική ψυχολογική δράση.",
            "Comparison tone in the archaeoacoustics pilot study. No demonstrated specific psychological effect."),
           (18,), claim=("Συσχέτιση με φωνητική ή αρχιτεκτονική αντήχηση.",
                         "Association with vocal or architectural resonance.")),
    Preset("pt-125", Spec(PT, 125), ("A",),
           ("Συχνότητα ακοομετρίας υπό ορισμένες συνθήκες. Δεν αποτελεί ψυχοθεραπευτικό ερέθισμα.",
            "Audiometric frequency under certain conditions. It is not a psychotherapeutic stimulus."), (24,),
           grade_note=("διαγνωστική μέτρηση", "diagnostic measurement")),
    Preset("pt-130", Spec(PT, 130), ("C",),
           ("Συγκριτικός τόνος στην πιλοτική μελέτη αρχαιοακουστικής. Καμία αποδεδειγμένη ειδική ψυχολογική δράση.",
            "Comparison tone in the archaeoacoustics pilot study. No demonstrated specific psychological effect."),
           (18,), claim=("Συσχέτιση με φωνητική ή αρχιτεκτονική αντήχηση.",
                         "Association with vocal or architectural resonance.")),
    Preset("pt-174", Spec(PT, 174), ("D",),
           ("Δεν εντοπίστηκε επαρκής ειδική μελέτη του καθαρού τόνου. Υπάρχει μελέτη διωτικού διακροτήματος 174/177 Hz, "
            "που είναι διαφορετικό ερέθισμα.",
            "No sufficient specific study of the pure tone was found. There is a study of a 174/177 Hz binaural beat, "
            "which is a different stimulus."), (7, 23),
           claim=("Ισχυρισμός Solfeggio: ανακούφιση από πόνο και στρες, «καθαρισμός».",
                  "Solfeggio claim: relief from pain and stress, “cleansing”."), note=SOLFEGGIO),
    Preset("pt-250", Spec(PT, 250), ("A", "Ø"),
           ("Καθιερωμένη συχνότητα ακοομετρίας και φορέας σε μελέτες διωτικών διακροτημάτων 0,25 και 6 Hz. Το αποτέλεσμα "
            "εκείνων δεν αποδίδεται στον φορέα μόνο.",
            "Established audiometric frequency, also the carrier in 0.25 and 6 Hz binaural beat studies. Their results "
            "are not attributed to the carrier alone."), (1, 9, 24),
           grade_note=("A ακοομετρία, Ø ψυχολογική δράση", "A audiometry, Ø psychological effect")),
    Preset("pt-285", Spec(PT, 285), ("D",),
           ("Δεν τεκμηριώνεται αναγέννηση ιστών ή οργάνων. Δεν εντοπίστηκε ειδική μελέτη.",
            "Regeneration of tissues or organs is not documented. No specific study was found."), (23,),
           claim=("Ισχυρισμός Solfeggio: «ενεργειακή αποκατάσταση».",
                  "Solfeggio claim: “energetic restoration”."), note=SOLFEGGIO),
    Preset("pt-340", Spec(PT, 340), ("Ø",),
           ("Χρησιμοποιήθηκε ως ερέθισμα ελέγχου ή φορέας. Δεν αποδείχθηκε ειδική ιδιότητα του καθαρού τόνου.",
            "Used as a control stimulus or carrier. No specific property of the pure tone was demonstrated."),
           (11, 13)),
    Preset("pt-373", Spec(PT, 373), ("Ø",),
           ("Φορέας σε μελέτη πολλών ρυθμών. Δεν ήταν θεραπευτικός στόχος.",
            "Carrier in a study of several rhythms. It was not a therapeutic target."), (8,)),
    Preset("pt-396", Spec(PT, 396), ("D",),
           ("Δεν εντοπίστηκε επαρκής ειδική νευρολογική μελέτη.",
            "No sufficient specific neurological study was found."), (23,),
           claim=("Ισχυρισμός Solfeggio: μείωση φόβου, «απελευθέρωση από αρνητικότητα».",
                  "Solfeggio claim: less fear, “release from negativity”."), note=SOLFEGGIO),
    Preset("pt-417", Spec(PT, 417), ("D",),
           ("Δεν εντοπίστηκε επαρκής ειδική μελέτη.", "No sufficient specific study was found."), (23,),
           claim=("Ισχυρισμός Solfeggio: υπέρβαση αρνητικών εμπειριών, «ενεργειακός καθαρισμός».",
                  "Solfeggio claim: overcoming negative experiences, “energetic cleansing”."), note=SOLFEGGIO),
    Preset("pt-432", Spec(PT, 432), ("C", "N"),
           ("Σε 33 άτομα η διαφορά καρδιακού ρυθμού έναντι 440 Hz ήταν οριακή (p = 0,05). Σε 42 οδοντιατρικούς ασθενείς "
            "χαμηλότερη κορτιζόλη, αλλά το άγχος μειώθηκε και με τα δύο κουρδίσματα. Σε 162 φοιτητές καμία διαφορά στη "
            "δοκιμασία Stroop. Δεν αποδεικνύεται γενική υπεροχή των 432 Hz.",
            "In 33 people the heart rate difference from 440 Hz was borderline (p = 0.05). In 42 dental patients cortisol "
            "was lower, but anxiety fell with both tunings. In 162 students there was no difference in the Stroop test. "
            "No general superiority of 432 Hz has been demonstrated."), (25, 26, 27),
           claim=("Αρμονία με τη φύση ή το σύμπαν στη σύγχρονη εσωτερική ερμηνεία.",
                  "Harmony with nature or the universe in modern esoteric interpretation."), note=MUSIC, studied="MT",
           grade_note=("N για τη γνωστική δοκιμασία", "N for the cognitive test")),
    Preset("pt-440", Spec(PT, 440), ("B", "C"),
           ("Συνήθης αναφορά κουρδίσματος A4 και συγκριτική συνθήκη. Μείωση οδοντιατρικού άγχους έναντι σιωπής.",
            "Usual A4 tuning reference and comparison condition. Reduced dental anxiety compared with silence."),
           (25, 26), claim=("Δεν τεκμηριώνεται ο ισχυρισμός ότι είναι εγγενώς επιβλαβής.",
                            "The claim that it is inherently harmful is not supported."), note=MUSIC, studied="MT"),
    Preset("pt-500", Spec(PT, 500), ("A",),
           ("Καθιερωμένη διαγνωστική συχνότητα ακοομετρίας. Καμία ειδική θεραπευτική δράση τεκμηριωμένη στον κατάλογο.",
            "Established diagnostic audiometric frequency. No specific therapeutic effect documented in the catalogue."),
           (24,), grade_note=("μέτρηση", "measurement")),
    Preset("pt-528", Spec(PT, 528), ("C", "N", "D"),
           ("Πιλοτική έρευνα 9 ατόμων: αλλαγές κορτιζόλης, ωκυτοκίνης και αυτόνομων δεικτών. Σε 162 φοιτητές υψηλότεροι "
            "σιελικοί δείκτες BDNF και CREB έναντι σιωπής, χωρίς διαφορά στη δοκιμασία Stroop. Δεν αποδεικνύει "
            "αναγέννηση νευρώνων ή DNA.",
            "Pilot study of 9 people: changes in cortisol, oxytocin and autonomic measures. In 162 students, higher "
            "salivary BDNF and CREB than with silence, with no difference in the Stroop test. It does not demonstrate "
            "regeneration of neurons or DNA."), (23, 27, 28),
           claim=("«Συχνότητα αγάπης» και αποκατάσταση DNA: ισχυρισμοί χωρίς κλινική επιβεβαίωση.",
                  "“Love frequency” and DNA repair: claims without clinical confirmation."), note=MUSIC, studied="MT",
           grade_note=("D για τα μεταφυσικά", "D for metaphysical claims")),
    Preset("pt-639", Spec(PT, 639), ("D",),
           ("Δεν εντοπίστηκε επαρκής ειδική μελέτη.", "No sufficient specific study was found."), (23,),
           claim=("Ισχυρισμός Solfeggio: βελτίωση σχέσεων, αγάπη, συμπόνια.",
                  "Solfeggio claim: better relationships, love, compassion."), note=SOLFEGGIO),
    Preset("pt-741", Spec(PT, 741), ("D",),
           ("Δεν τεκμηριώνεται αποτοξίνωση του οργανισμού. Δεν εντοπίστηκε ειδική μελέτη.",
            "Detoxification of the body is not documented. No specific study was found."), (23,),
           claim=("Ισχυρισμός Solfeggio: «ενεργειακός καθαρισμός».", "Solfeggio claim: “energetic cleansing”."),
           note=SOLFEGGIO),
    Preset("pt-852", Spec(PT, 852), ("D",),
           ("Δεν τεκμηριώνεται ειδική επίδραση.", "No specific effect is documented."), (23,),
           claim=("Ισχυρισμός Solfeggio: αυξημένη διαίσθηση, «πνευματική αφύπνιση».",
                  "Solfeggio claim: heightened intuition, “spiritual awakening”."), note=SOLFEGGIO),
    Preset("pt-963", Spec(PT, 963), ("D",),
           ("Δεν τεκμηριώνεται ειδική ενεργοποίηση της επίφυσης. Δεν εντοπίστηκε ειδική μελέτη.",
            "Specific activation of the pineal gland is not documented. No specific study was found."), (23,),
           claim=("Ισχυρισμός Solfeggio: επαφή με τον «ανώτερο εαυτό», ενότητα.",
                  "Solfeggio claim: contact with the “higher self”, unity."), note=SOLFEGGIO),
    Preset("pt-1000", Spec(PT, 1000), ("A",),
           ("Καθιερωμένη συχνότητα ακοομετρίας, χρήσιμη και ως φορέας ASSR. Δεν αποδεικνύεται ειδική χαλάρωση ή "
            "συγκέντρωση.",
            "Established audiometric frequency, also usable as an ASSR carrier. No specific relaxation or concentration "
            "effect is demonstrated."), (14, 24), grade_note=("μέτρηση", "measurement")),
]

_NOT_SOUND = ("Το EEG μετρά ηλεκτρικές ταλαντώσεις του εγκεφάλου. Δεν είναι ήχος και δεν αναπαράγεται.",
              "EEG measures electrical oscillations of the brain. It is not sound and cannot be played.")

INFO_ENTRIES = [
    InfoEntry("info-cl", ("Κάτω του 1 Hz", "Below 1 Hz"), "CL", ("B",),
              ("Παλμοί ροζ θορύβου συγχρονισμένοι με το EEG ενίσχυσαν αργές ταλαντώσεις του ύπνου και την εδραίωση "
               "δηλωτικής μνήμης.",
               "Pink noise pulses synchronised with the EEG enhanced slow sleep oscillations and declarative memory "
               "consolidation."),
              ("Χρειάζεται μέτρηση EEG σε πραγματικό χρόνο. Απλή αναπαραγωγή με τον ίδιο ρυθμό δεν είναι το ίδιο "
               "ερέθισμα.",
               "It needs real-time EEG measurement. Simply playing the same rhythm is not the same stimulus."), (2,), 0.5,
              ("ειδικό πρωτόκολλο", "specific protocol")),
    InfoEntry("info-delta", ("0,5–4 Hz", "0.5–4 Hz"), "EEG", ("A", "D"),
              ("Ζώνη δέλτα: χαρακτηριστική δραστηριότητα του βαθιού ύπνου.",
               "Delta band: activity characteristic of deep sleep."), _NOT_SOUND, (19,), 0.51,
              ("A για το EEG, D για τα μεταφυσικά", "A for EEG, D for metaphysical claims")),
    InfoEntry("info-if", ("1,6–20 Hz", "1.6–20 Hz"), "IF", ("B", "N"),
              ("Σε 37 άτομα, έκθεση 72 ωρών σε υπόηχο δεν επιδείνωσε ύπνο, EEG, καρδιαγγειακούς δείκτες, συμπτώματα ή "
               "επίδοση στις συγκεκριμένες συνθήκες.",
               "In 37 people, 72 hours of infrasound exposure did not worsen sleep, EEG, cardiovascular measures, "
               "symptoms or performance under the specific conditions."),
              ("Ο υπόηχος αυτής της στάθμης χρειάζεται ειδικό εξοπλισμό. Δεν αποδίδεται από ηχεία ή ακουστικά.",
               "Infrasound at this level needs special equipment. Speakers and headphones cannot reproduce it."), (5,),
              1.6, ("συγκεκριμένη έκθεση", "specific exposure")),
    InfoEntry("info-theta", ("4–8 Hz", "4–8 Hz"), "EEG", ("A", "D"),
              ("Ζώνη θήτα: εμφανίζεται μεταξύ άλλων στην υπνηλία και σε μορφές διαλογισμού.",
               "Theta band: appears among other states in drowsiness and in forms of meditation."), _NOT_SOUND, (19,),
              4.01, ("A για το EEG, D για τα μεταφυσικά", "A for EEG, D for metaphysical claims")),
    InfoEntry("info-schumann", ("7,83 Hz (περίπου)", "7.83 Hz (approx.)"), "EM", ("A", "Ø"),
              ("Συντονισμός Schumann: φυσικό ηλεκτρομαγνητικό φαινόμενο της Γης. Δεν αποδεικνύεται ότι ένα ηχητικό "
               "διακρότημα ίδιας τιμής έχει ειδικό όφελος.",
               "Schumann resonance: a natural electromagnetic phenomenon of the Earth. There is no proof that an audio "
               "beat of the same value has a specific benefit."),
              ("Είναι ηλεκτρομαγνητική συχνότητα, όχι ηχητικό κύμα.",
               "It is an electromagnetic frequency, not a sound wave."), (12,), 7.83,
              ("A φυσική, Ø ακουστική θεραπεία", "A physics, Ø acoustic therapy")),
    InfoEntry("info-alpha", ("8–13 Hz", "8–13 Hz"), "EEG", ("A", "D"),
              ("Ζώνη άλφα: συχνή σε ήρεμη εγρήγορση με κλειστά μάτια.",
               "Alpha band: common in calm wakefulness with closed eyes."), _NOT_SOUND, (19, 22), 8.0,
              ("A για το EEG, D για τα μεταφυσικά", "A for EEG, D for metaphysical claims")),
    InfoEntry("info-12", ("12–13 Hz", "12–13 Hz"), "EEG", ("Ø",),
              ("Μεταβατικό όριο ζωνών EEG. Δεν απομονώθηκε ειδική επίδραση.",
               "Transitional boundary between EEG bands. No specific effect was isolated."), _NOT_SOUND, (21,), 12.0),
    InfoEntry("info-beta", ("13–30 Hz", "13–30 Hz"), "EEG", ("A", "D"),
              ("Ζώνη βήτα: συχνή στην ενεργό εγρήγορση. Δεν εγγυάται συγκέντρωση μέσω ακρόασης.",
               "Beta band: common in active wakefulness. It does not guarantee concentration through listening."),
              _NOT_SOUND, (19, 21), 13.0, ("A για το EEG, D για γενικεύσεις", "A for EEG, D for generalisations")),
    InfoEntry("info-gamma", ("30–100 Hz", "30–100 Hz"), "EEG", ("A", "D"),
              ("Ζώνη γάμμα: συμμετέχει σε πολλές λειτουργίες επεξεργασίας. Δεν είναι ενιαία κατάσταση συνείδησης.",
               "Gamma band: takes part in many processing functions. It is not a single state of consciousness."),
              _NOT_SOUND, (21,), 30.0, ("A για το EEG, D για τα μεταφυσικά", "A for EEG, D for metaphysical claims")),
    InfoEntry("info-genus", ("40 Hz, φως και ήχος", "40 Hz, light and sound"), "GENUS", ("C",),
              ("Πιλοτικές δοκιμές για τη νόσο Alzheimer, με ενδείξεις ορισμένων ωφελειών. Δεν συνιστά επιβεβαιωμένη ίαση "
               "ή πρόληψη.",
               "Pilot trials in Alzheimer's disease, with signs of some benefits. It is not a confirmed cure or "
               "prevention."),
              ("Χρειάζεται συγχρονισμένο φως μαζί με τον ήχο, σε κλινική έρευνα.",
               "It needs light synchronised with the sound, in clinical research."), (16,), 40.01,
              ("κλινική έρευνα", "clinical research")),
    InfoEntry("info-vat", ("40 Hz, δόνηση", "40 Hz, vibration"), "VAT", ("C",),
              ("Μηχανική διέγερση του σώματος, με ανομοιογενή πρωτόκολλα. Ενδείξεις μείωσης της αντίληψης του πόνου.",
               "Mechanical stimulation of the body, with heterogeneous protocols. Signs of reduced pain perception."),
              ("Χρειάζεται μετατροπείς που δονούν το σώμα. Ο ήχος από ακουστικά δεν είναι το ίδιο ερέθισμα.",
               "It needs transducers that vibrate the body. Sound from headphones is not the same stimulus."), (17,),
              40.02),
]

BY_ID = {p.id: p for p in PRESETS}
DEFAULT_ID = "pt-440"


def all_entries():
    return sorted(PRESETS + INFO_ENTRIES, key=lambda e: e.spec.freq if isinstance(e, Preset) else e.sort)
