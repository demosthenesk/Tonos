"""Προεπιλογές από τον «Κατάλογο ακουστικών συχνοτήτων 0,1–22.000 Hz» (27/12/2026).

Κάθε κείμενο είναι ζεύγος (ελληνικά, αγγλικά). Οι τίτλοι των πηγών μένουν στην αρχική τους γλώσσα.
Το carrier δηλώνει από πού προέρχεται ο φορέας: "source" (τον δίνει η μελέτη), "app" (επιλογή του προγράμματος)
ή "" (δεν υπάρχει φορέας).
"""
from dataclasses import dataclass, field

from tonos.i18n import hz, tr
from tonos.synth import AM, BB, MB, PN, PT, WN, Spec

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
    20: ("Atwater, F.H. (1997). Accessing Anomalous States of Consciousness with a Binaural Beat Technology. Journal of "
         "Scientific Exploration 11(3), 263–274.",
         "https://hemi-sync.com/research-papers/accessing-anomalous-states-of-consciousness-with-a-binaural-beat-technology/"),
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
    29: ("Garcia-Argibay, Santed & Reales (2019). Efficacy of binaural auditory beats in cognition, anxiety, and pain "
         "perception: a meta-analysis. Psychological Research.",
         "https://doi.org/10.1007/s00426-018-1066-8"),
    30: ("World Health Organization. Deafness and hearing loss: Safe listening.",
         "https://www.who.int/news-room/questions-and-answers/item/deafness-and-hearing-loss-safe-listening"),
    31: ("Human Primary Auditory Cortex Follows the Shape of Heschl's Gyrus (2011). Journal of Neuroscience.",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC6623669/"),
    32: ("ASHA. Hearing Loss in Adults — frequency-specific ABR and ASSR.",
         "https://www.asha.org/practice-portal/clinical-topics/hearing-loss/"),
    33: ("Beattie & Rochverger (2001). Normative behavioral thresholds for short tone-bursts. Journal of the "
         "American Academy of Audiology.",
         "https://pubmed.ncbi.nlm.nih.gov/11699816/"),
    34: ("ISO 226:2023. Acoustics — Normal equal-loudness-level contours (20–12500 Hz).",
         "https://www.iso.org/standard/83117.html"),
    35: ("Tonotopic organization of human auditory cortex (2010). NeuroImage.",
         "https://www.sciencedirect.com/science/article/pii/S1053811910000686"),
    36: ("Kumar, Forster, Bailey & Griffiths (2008). Mapping unpleasantness of sounds to their auditory "
         "representation. JASA.",
         "https://doi.org/10.1121/1.3006380"),
    37: ("Kumar et al. (2012). Features versus feelings: dissociable representations of the acoustic features and "
         "valence of aversive sounds. Journal of Neuroscience.",
         "https://doi.org/10.1523/JNEUROSCI.1759-12.2012"),
    38: ("Guidelines for Diagnosing and Quantifying Noise-Induced Hearing Loss (2022). Trends in Hearing.",
         "https://doi.org/10.1177/23312165221093156"),
    39: ("The Significance of Audiometric Notching in Individuals With a History of Noise Exposure: A Systematic "
         "Review (2021). Ear and Hearing.",
         "https://pubmed.ncbi.nlm.nih.gov/33908409/"),
    40: ("S3 Guideline: Chronic Tinnitus (2022).",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC9581878/"),
    41: ("VA/DoD Clinical Practice Guideline for Tinnitus (2024). Recommendation 13.",
         "https://www.healthquality.va.gov/guidelines/CD/tinnitus/VADOD-CPG-Tinnitus-Full-CPG-2024_Final_508.pdf"),
    42: ("Motlagh Zadeh et al. (2019). Extended high-frequency hearing enhances speech perception in noise. PNAS.",
         "https://doi.org/10.1073/pnas.1903315116"),
    43: ("Monson & Caravello (2019). The maximum audible low-pass cutoff frequency for speech. JASA.",
         "https://doi.org/10.1121/1.5140032"),
    44: ("Extended high-frequency audiometry: hearing thresholds in adults (2022/2023).",
         "https://pubmed.ncbi.nlm.nih.gov/35763083/"),
    45: ("Normative Data of Extended High Frequency Audiometry in Normal Hearing Subjects with Different Aged Groups "
         "(2024). Audiology Research.",
         "https://www.mdpi.com/2039-4349/14/6/89"),
    46: ("Sakamoto et al. (1998). Average thresholds in the 8 to 20 kHz range in young adults. Scandinavian "
         "Audiology.",
         "https://doi.org/10.1080/010503998422674"),
    47: ("Fletcher et al. (2018). Effects of very high-frequency sound and ultrasound on humans. Part I: Adverse "
         "symptoms after exposure to audible very-high frequency sound. JASA.",
         "https://doi.org/10.1121/1.5063819"),
    48: ("Ashihara (2007). Hearing thresholds for pure tones above 16 kHz. JASA.",
         "https://doi.org/10.1121/1.2761883"),
    49: ("Fletcher et al. (2018). Effects of very high-frequency sound and ultrasound on humans. Part II: A "
         "double-blind randomized provocation study of inaudible 20-kHz ultrasound. JASA.",
         "https://pubmed.ncbi.nlm.nih.gov/30404504/"),
    50: ("Leighton (2016). Are some people suffering as a result of increasing mass exposure of the public to "
         "ultrasound in air? Proceedings of the Royal Society A.",
         "https://pubmed.ncbi.nlm.nih.gov/26997897/"),
    51: ("Oohashi et al. (2000). Inaudible High-Frequency Sounds Affect Brain Activity: Hypersonic Effect. Journal "
         "of Neurophysiology.",
         "https://doi.org/10.1152/jn.2000.83.6.3548"),
    52: ("High-frequency sound components of high-resolution audio are not detected in auditory sensory memory "
         "(2020).",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC7730382/"),
    53: ("Arnal et al. (2015). Human Screams Occupy a Privileged Niche in the Communication Soundscape. Current "
         "Biology.",
         "https://doi.org/10.1016/j.cub.2015.06.043"),
    54: ("Cancer Research UK. Rife machines.",
         "https://www.cancerresearchuk.org/about-cancer/treatment/complementary-alternative-therapies/"
         "individual-therapies/rife-machine-and-cancer"),
    55: ("Chakraborty (2021). Approach to Spiritual Energy: An Analytical Model. International Journal for Research in "
         "Applied Science and Engineering Technology, 9(4), 1398–1409.",
         "https://doi.org/10.22214/ijraset.2021.33967"),
    56: ("BetterSleep (2022). Solfeggio Frequencies and Chakras. Company web page, not a study.",
         "https://www.bettersleep.com/blog/solfeggio-frequencies-and-chakras"),
}
# Οι [1]–[54] είναι του καταλόγου. Οι υπόλοιπες προστέθηκαν για τα τσάκρα.
SOURCES_NOTE = (
    "Οι [1] έως [54] είναι του καταλόγου. Οι [55] και [56] προστέθηκαν στο πρόγραμμα για τα τσάκρα και δεν υπάρχουν στον "
    "κατάλογο. Η [55] είναι θεωρητικό μοντέλο χωρίς μετρήσεις σε ανθρώπους. Η [56] είναι σελίδα εταιρείας.",
    "Sources [1] to [54] come from the catalogue. Sources [55] and [56] were added to the program for the chakras and are "
    "not in the catalogue. Source [55] is a theoretical model with no measurements in people. Source [56] is a company's "
    "web page.")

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

PULSES = (
    "Στη μελέτη ο τόνος ακουγόταν σε σύντομους παλμούς. Εδώ παίζει συνεχόμενα.",
    "In the study the tone was heard in short pulses. Here it plays continuously.")
MULTITONE = (
    "Στη μελέτη ακουγόταν ζώνη πολλών τόνων γύρω από αυτή την τιμή. Ο καθαρός τόνος που παίζει εδώ δεν είναι το ίδιο "
    "ερέθισμα.",
    "In the study a band of many tones around this value was heard. The pure tone played here is not the same "
    "stimulus.")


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
            "No sufficient specific neurological study was found."), (23, 55),
           claim=("Ισχυρισμός Solfeggio: μείωση φόβου, «απελευθέρωση από αρνητικότητα».",
                  "Solfeggio claim: less fear, “release from negativity”."), note=SOLFEGGIO),
    Preset("pt-417", Spec(PT, 417), ("D",),
           ("Δεν εντοπίστηκε επαρκής ειδική μελέτη.", "No sufficient specific study was found."), (23, 55),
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
            "regeneration of neurons or DNA."), (23, 27, 28, 55),
           claim=("«Συχνότητα αγάπης» και αποκατάσταση DNA: ισχυρισμοί χωρίς κλινική επιβεβαίωση.",
                  "“Love frequency” and DNA repair: claims without clinical confirmation."), note=MUSIC, studied="MT",
           grade_note=("D για τα μεταφυσικά", "D for metaphysical claims")),
    Preset("pt-639", Spec(PT, 639), ("D",),
           ("Δεν εντοπίστηκε επαρκής ειδική μελέτη.", "No sufficient specific study was found."), (23, 55),
           claim=("Ισχυρισμός Solfeggio: βελτίωση σχέσεων, αγάπη, συμπόνια.",
                  "Solfeggio claim: better relationships, love, compassion."), note=SOLFEGGIO),
    Preset("pt-741", Spec(PT, 741), ("D",),
           ("Δεν τεκμηριώνεται αποτοξίνωση του οργανισμού. Δεν εντοπίστηκε ειδική μελέτη.",
            "Detoxification of the body is not documented. No specific study was found."), (23, 55),
           claim=("Ισχυρισμός Solfeggio: «ενεργειακός καθαρισμός».", "Solfeggio claim: “energetic cleansing”."),
           note=SOLFEGGIO),
    Preset("pt-852", Spec(PT, 852), ("D",),
           ("Δεν τεκμηριώνεται ειδική επίδραση.", "No specific effect is documented."), (23, 55),
           claim=("Ισχυρισμός Solfeggio: αυξημένη διαίσθηση, «πνευματική αφύπνιση».",
                  "Solfeggio claim: heightened intuition, “spiritual awakening”."), note=SOLFEGGIO),
    Preset("pt-963", Spec(PT, 963), ("D",),
           ("Δεν τεκμηριώνεται ειδική ενεργοποίηση της επίφυσης. Δεν εντοπίστηκε ειδική μελέτη.",
            "Specific activation of the pineal gland is not documented. No specific study was found."), (23, 55, 56),
           claim=("Ισχυρισμός Solfeggio: επαφή με τον «ανώτερο εαυτό», ενότητα.",
                  "Solfeggio claim: contact with the “higher self”, unity."), note=SOLFEGGIO),
    Preset("pt-1000", Spec(PT, 1000), ("A",),
           ("Καθιερωμένη συχνότητα ακοομετρίας, χρήσιμη και ως φορέας ASSR. Δεν αποδεικνύεται ειδική χαλάρωση ή "
            "συγκέντρωση.",
            "Established audiometric frequency, also usable as an ASSR carrier. No specific relaxation or concentration "
            "effect is demonstrated."), (14, 24, 32, 33), grade_note=("μέτρηση", "measurement")),

    # -- πάνω από 1.000 Hz
    Preset("pt-1250", Spec(PT, 1250), ("A",),
           ("Ανήκει στη σειρά συχνοτήτων των καμπυλών ίσης ακουστότητας ISO 226. Το πόσο δυνατός ακούγεται εξαρτάται "
            "από τη στάθμη και από το άτομο.",
            "One of the frequencies in the ISO 226 equal-loudness contours. How loud it sounds depends on the level "
            "and on the person."),
           (34,),
           grade_note=("ακουστική", "acoustics")),
    Preset("pt-1414", Spec(PT, 1414), ("B",),
           ("Τόνος σε παλμούς που χρησιμοποιήθηκε στη χαρτογράφηση του ακουστικού φλοιού με fMRI. Δεν εξετάστηκε "
            "ψυχολογική επίδραση.",
            "Pulsed tone used for mapping the auditory cortex with fMRI. No psychological effect was examined."),
           (31,), note=PULSES,
           grade_note=("φυσιολογική μέτρηση", "physiological measurement")),
    Preset("pt-1600", Spec(PT, 1600), ("B",),
           ("Κέντρο ζώνης σε μελέτη τονότοπης οργάνωσης του ακουστικού φλοιού με fMRI. Δεν εξετάστηκε ψυχολογική ή "
            "θεραπευτική επίδραση.",
            "Centre of a band in an fMRI study of the tonotopic organisation of the auditory cortex. No "
            "psychological or therapeutic effect was examined."),
           (35,), note=MULTITONE, studied="MTB",
           grade_note=("φυσιολογική μέτρηση", "physiological measurement")),
    Preset("pt-2000", Spec(PT, 2000), ("A",),
           ("Συχνότητα της συμβατικής ακοομετρίας. Σύντομοι τόνοι χρησιμοποιούνται και σε εξετάσεις ABR. Δεν "
            "αποδείχθηκε ειδική δράση στη συγκέντρωση.",
            "Conventional audiometry frequency. Short tone bursts are also used in ABR tests. No specific effect on "
            "concentration was demonstrated."),
           (24, 32, 33),
           grade_note=("διαγνωστική μέτρηση", "diagnostic measurement")),
    Preset("pt-2500", Spec(PT, 2500), ("A",),
           ("Ανήκει στη σειρά συχνοτήτων των καμπυλών ίσης ακουστότητας ISO 226. Το πόσο δυνατός ακούγεται εξαρτάται "
            "από τη στάθμη και από το άτομο.",
            "One of the frequencies in the ISO 226 equal-loudness contours. How loud it sounds depends on the level "
            "and on the person."),
           (34,),
           grade_note=("ακουστική", "acoustics")),
    Preset("pt-2828", Spec(PT, 2828), ("B",),
           ("Τόνος σε παλμούς που χρησιμοποιήθηκε στη χαρτογράφηση του ακουστικού φλοιού με fMRI. Δεν εξετάστηκε "
            "ψυχολογική επίδραση.",
            "Pulsed tone used for mapping the auditory cortex with fMRI. No psychological effect was examined."),
           (31,), note=PULSES,
           grade_note=("φυσιολογική μέτρηση", "physiological measurement")),
    Preset("pt-3000", Spec(PT, 3000), ("A",),
           ("Συχνότητα της συμβατικής ακοομετρίας, κοντά στην αντήχηση του ακουστικού πόρου. Δεν υπάρχει "
            "επιβεβαιωμένη θεραπευτική ιδιότητα.",
            "Conventional audiometry frequency, near the resonance of the ear canal. There is no confirmed "
            "therapeutic property."),
           (24, 38),
           grade_note=("διαγνωστική μέτρηση", "diagnostic measurement")),
    Preset("pt-3150", Spec(PT, 3150), ("A",),
           ("Ανήκει στη σειρά συχνοτήτων των καμπυλών ίσης ακουστότητας ISO 226. Το πόσο δυνατός ακούγεται εξαρτάται "
            "από τη στάθμη και από το άτομο.",
            "One of the frequencies in the ISO 226 equal-loudness contours. How loud it sounds depends on the level "
            "and on the person."),
           (34,),
           grade_note=("ακουστική", "acoustics")),
    Preset("pt-3200", Spec(PT, 3200), ("B",),
           ("Κέντρο ζώνης σε μελέτη τονότοπης οργάνωσης του ακουστικού φλοιού με fMRI. Δεν εξετάστηκε ψυχολογική ή "
            "θεραπευτική επίδραση.",
            "Centre of a band in an fMRI study of the tonotopic organisation of the auditory cortex. No "
            "psychological or therapeutic effect was examined."),
           (35,), note=MULTITONE, studied="MTB",
           grade_note=("φυσιολογική μέτρηση", "physiological measurement")),
    Preset("pt-4000", Spec(PT, 4000), ("A",),
           ("Συχνότητα ακοομετρίας και εξετάσεων ABR, που χρησιμοποιήθηκε και σε fMRI του ακουστικού φλοιού. Καμία "
            "απόδειξη ότι χαλαρώνει ή αυξάνει τη νοημοσύνη.",
            "Frequency used in audiometry and ABR tests, and also in fMRI of the auditory cortex. No proof that it "
            "relaxes or raises intelligence."),
           (24, 31, 32, 33),
           grade_note=("διαγνωστική μέτρηση", "diagnostic measurement")),
    Preset("pt-5000", Spec(PT, 5000), ("A",),
           ("Ανήκει στη σειρά συχνοτήτων των καμπυλών ίσης ακουστότητας ISO 226. Το πόσο δυνατός ακούγεται εξαρτάται "
            "από τη στάθμη και από το άτομο.",
            "One of the frequencies in the ISO 226 equal-loudness contours. How loud it sounds depends on the level "
            "and on the person."),
           (34,),
           grade_note=("ακουστική", "acoustics")),
    Preset("pt-5657", Spec(PT, 5657), ("B",),
           ("Τόνος σε παλμούς που χρησιμοποιήθηκε στη χαρτογράφηση του ακουστικού φλοιού με fMRI. Δεν εξετάστηκε "
            "ψυχολογική επίδραση.",
            "Pulsed tone used for mapping the auditory cortex with fMRI. No psychological effect was examined."),
           (31,), note=PULSES,
           grade_note=("φυσιολογική μέτρηση", "physiological measurement")),
    Preset("pt-6000", Spec(PT, 6000), ("A", "B"),
           ("Συχνότητα ακοομετρίας, μέσα στην περιοχή όπου ελέγχεται η απώλεια ακοής από θόρυβο. Δεν αποδεικνύεται "
            "γενική ψυχολογική επίδραση.",
            "Audiometry frequency, within the region checked for noise-induced hearing loss. No general "
            "psychological effect is demonstrated."),
           (24, 39),
           grade_note=("A μέτρηση, B συσχέτιση", "A measurement, B association")),
    Preset("pt-6300", Spec(PT, 6300), ("A",),
           ("Ανήκει στη σειρά συχνοτήτων των καμπυλών ίσης ακουστότητας ISO 226. Το πόσο δυνατός ακούγεται εξαρτάται "
            "από τη στάθμη και από το άτομο.",
            "One of the frequencies in the ISO 226 equal-loudness contours. How loud it sounds depends on the level "
            "and on the person."),
           (34,),
           grade_note=("ακουστική", "acoustics")),
    Preset("pt-6400", Spec(PT, 6400), ("B",),
           ("Κέντρο ζώνης σε μελέτη τονότοπης οργάνωσης του ακουστικού φλοιού με fMRI. Δεν εξετάστηκε ψυχολογική ή "
            "θεραπευτική επίδραση.",
            "Centre of a band in an fMRI study of the tonotopic organisation of the auditory cortex. No "
            "psychological or therapeutic effect was examined."),
           (35,), note=MULTITONE, studied="MTB",
           grade_note=("φυσιολογική μέτρηση", "physiological measurement")),
    Preset("pt-8000", Spec(PT, 8000), ("A",),
           ("Η ανώτερη συχνότητα της συνήθους ακοομετρίας, που χρησιμοποιήθηκε και σε χαρτογράφηση του ακουστικού "
            "φλοιού. Η ευαισθησία διαφέρει με την ηλικία.",
            "The highest frequency of ordinary audiometry, also used in mapping the auditory cortex. Sensitivity "
            "differs with age."),
           (24, 31),
           grade_note=("μέτρηση", "measurement")),
    Preset("pt-9000", Spec(PT, 9000), ("A",),
           ("Η πρώτη συχνότητα της εκτεταμένης ακοομετρίας (EHFA). Τα κατώφλια ακοής ανεβαίνουν με την ηλικία. Καμία "
            "ειδική ψυχολογική δράση.",
            "The first frequency of extended high-frequency audiometry (EHFA). Hearing thresholds rise with age. No "
            "specific psychological effect."),
           (24, 44, 45),
           grade_note=("μέτρηση", "measurement")),
    Preset("pt-10000", Spec(PT, 10000), ("A", "Ø"),
           ("Συχνότητα EHFA, που θέλει βαθμονομημένο εξοπλισμό. Δεν τεκμηριώθηκε επίδραση σε μνήμη, διαλογισμό ή "
            "διάθεση.",
            "EHFA frequency that needs calibrated equipment. No effect on memory, meditation or mood was documented."),
           (44, 45),
           grade_note=("A μέτρηση, Ø θεραπεία", "A measurement, Ø therapy")),
    Preset("pt-11200", Spec(PT, 11200), ("A",),
           ("Συχνότητα EHFA, με καταγεγραμμένες διαφορές ανάμεσα σε ηλικιακές ομάδες.",
            "EHFA frequency, with recorded differences between age groups."),
           (45,),
           grade_note=("μέτρηση", "measurement")),
    Preset("pt-12000", Spec(PT, 12000), ("B",),
           ("Μετρήθηκε σε 25 νέους ενήλικες. Το κατώφλι ακοής έπεφτε ελαφρά εδώ, λόγω αντήχησης του ακουστικού "
            "πόρου.",
            "Measured in 25 young adults. The hearing threshold dropped slightly here, because of ear canal "
            "resonance."),
           (46,),
           grade_note=("ειδικές μετρήσεις", "specific measurements")),
    Preset("pt-12500", Spec(PT, 12500), ("A",),
           ("Συχνότητα EHFA και η ανώτατη των καμπυλών ISO 226. Δεν αποδεικνύεται επίδραση στη συγκέντρωση.",
            "EHFA frequency and the highest one in the ISO 226 contours. No effect on concentration is demonstrated."),
           (34, 45),
           grade_note=("μέτρηση", "measurement")),
    Preset("pt-14000", Spec(PT, 14000), ("A",),
           ("Συχνότητα EHFA. Μετά τα 40 χρόνια το διάμεσο κατώφλι ακοής ήταν πολύ υψηλότερο. Δεν τεκμηριώνεται "
            "ψυχολογικό όφελος.",
            "EHFA frequency. After the age of 40 the median hearing threshold was much higher. No psychological "
            "benefit is documented."),
           (45,),
           grade_note=("μέτρηση", "measurement")),
    Preset("pt-15000", Spec(PT, 15000), ("B", "Ø"),
           ("Μέσα στη ζώνη της εκτεταμένης ακοής. Αρκετοί δεν τον ακούν. Δεν βρέθηκε ξεχωριστή μελέτη αυτής της "
            "τιμής.",
            "Within the extended hearing range. Quite a few people cannot hear it. No separate study of this value "
            "was found."),
           (44, 46),
           grade_note=("B για το εύρος, Ø για θεραπεία", "B for the range, Ø for therapy")),
    Preset("pt-16000", Spec(PT, 16000), ("A",),
           ("Η τελευταία συχνότητα της EHFA. Τα κατώφλια ακοής ανεβαίνουν αισθητά με την ηλικία.",
            "The last EHFA frequency. Hearing thresholds rise markedly with age."),
           (24, 44, 45),
           grade_note=("μέτρηση", "measurement")),
    Preset("pt-17000", Spec(PT, 17000), ("B", "Ø"),
           ("Μπορεί να ακούγεται από ορισμένους. Δεν βρέθηκε θεραπευτική δοκιμή αυτής της τιμής.",
            "Some people may hear it. No therapeutic trial of this value was found."),
           (46, 47, 48),
           grade_note=("B για το εύρος, Ø για θεραπεία", "B for the range, Ø for therapy")),
    Preset("pt-18000", Spec(PT, 18000), ("B",),
           ("Κοντά στο ανώτερο όριο της ακοής. Σε μία μελέτη οι μετρήσεις πάνω από αυτό ίσως επηρεάστηκαν από "
            "χαμηλότερες παραμορφώσεις του σήματος.",
            "Near the upper limit of hearing. In one study, measurements above it may have been affected by "
            "lower-frequency distortion of the signal."),
           (46, 48),
           grade_note=("μεθοδολογικά περιορισμένη", "methodologically limited")),
    Preset("pt-19000", Spec(PT, 19000), ("B", "Ø"),
           ("Ακούγεται από λίγους. Η μέτρηση θέλει έλεγχο των παραμορφώσεων. Δεν βρέθηκε επίδραση στη διάθεση ή στη "
            "νόηση.",
            "Heard by few people. Measuring it requires checking for distortion. No effect on mood or cognition was "
            "found."),
           (46, 48),
           grade_note=("B για το εύρος, Ø για θεραπεία", "B for the range, Ø for therapy")),
    Preset("pt-20000", Spec(PT, 20000), ("N",),
           ("Διπλά τυφλό πείραμα με τόνο που δεν ακουγόταν δεν βρήκε συμπτώματα έναντι εικονικής έκθεσης, παρά μόνο "
            "μικρές ενδείξεις nocebo. Δεν ισχύει για ακουστή ή ισχυρότερη έκθεση.",
            "A double-blind experiment with an inaudible tone found no symptoms compared with sham exposure, only "
            "small signs of nocebo. This does not extend to audible or stronger exposure."),
           (49,),
           grade_note=("συγκεκριμένο πρωτόκολλο", "specific protocol")),
    Preset("pt-21000", Spec(PT, 21000), ("B", "Ø"),
           ("Οριακός υπέρηχος. Μέσα στο εύρος μελέτης κατωφλίων ακοής, χωρίς ξεχωριστό θεραπευτικό ή ψυχολογικό "
            "αποτέλεσμα.",
            "Borderline ultrasound. Within the range of a hearing threshold study, with no separate therapeutic or "
            "psychological result."),
           (48,),
           grade_note=("B για το εύρος, Ø για θεραπεία", "B for the range, Ø for therapy")),
    Preset("pt-22000", Spec(PT, 22000), ("B", "Ø"),
           ("Οριακός υπέρηχος. Δεν έχει τεκμηριωθεί επίδραση καθαρού τόνου στο EEG, στη μνήμη ή στον διαλογισμό.",
            "Borderline ultrasound. No effect of a pure tone on EEG, memory or meditation has been documented."),
           (48, 50),
           claim=("«Υψηλότερη συνείδηση»: ισχυρισμός χωρίς τεκμηρίωση.",
                  "“Higher consciousness”: a claim without evidence."),
           grade_note=("B για το εύρος, Ø για θεραπεία", "B for the range, Ø for therapy")),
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
    InfoEntry("info-tinnitus", ("1000–8000 Hz, κατά άτομο", "1000–8000 Hz, individual"), "NM", ("C", "N"),
              ("Μουσική από την οποία αφαιρείται η περιοχή γύρω από τη συχνότητα της εμβοής κάθε ατόμου. Τα "
               "αποτελέσματα είναι μεικτά. Η κατευθυντήρια οδηγία VA/DoD του 2024 βρίσκει τα στοιχεία ανεπαρκή, υπέρ "
               "ή κατά.",
               "Music with the region around each person's tinnitus frequency removed. Results are mixed. The 2024 "
               "VA/DoD guideline finds the evidence insufficient, for or against."),
              ("Χρειάζεται μέτρηση της εμβοής από ειδικό και επεξεργασμένη μουσική. Ένας τόνος στην ίδια συχνότητα "
               "δεν είναι το ίδιο ερέθισμα.",
               "It needs a professional measurement of the tinnitus and processed music. A tone at the same "
               "frequency is not the same stimulus."),
              (40, 41), 1000.5, ("αβέβαιη αποτελεσματικότητα", "uncertain efficacy")),
    InfoEntry("info-harsh", ("2500–5500 Hz", "2500–5500 Hz"), "MIX", ("B",),
              ("Σύνθετοι ήχοι, όπως η κιμωλία στον πίνακα, κρίθηκαν πιο δυσάρεστοι σε αυτή τη ζώνη όταν η ένταση "
               "μεταβαλλόταν 1–16 φορές το δευτερόλεπτο. Σε έρευνα fMRI αποκρίθηκαν ο ακουστικός φλοιός και η "
               "αμυγδαλή. Δεν αφορά κάθε καθαρό τόνο.",
               "Complex sounds, such as chalk on a blackboard, were rated more unpleasant in this band when the "
               "level varied 1–16 times per second. In fMRI research the auditory cortex and the amygdala responded. "
               "It does not apply to every pure tone."),
              ("Οι μελέτες χρησιμοποίησαν σύνθετους ήχους, όχι έναν τόνο.",
               "The studies used complex sounds, not a single tone."),
              (36, 37), 2500.5, ("ειδικές συνθήκες", "specific conditions")),
    InfoEntry("info-notch", ("3000–6000 Hz", "3000–6000 Hz"), "HL", ("B",),
              ("Περιοχή όπου το ακοόγραμμα μπορεί να δείξει εγκοπή από έκθεση σε θόρυβο. Ανασκόπηση 84 μελετών "
               "δείχνει ότι η σχέση δεν είναι απλή.",
               "Region where the audiogram may show a notch from noise exposure. A review of 84 studies shows that "
               "the relationship is not straightforward."),
              ("Είναι εύρημα εξέτασης ακοής, όχι ήχος. Το πρόγραμμα δεν κάνει εξέταση ακοής.",
               "It is a finding of a hearing test, not a sound. The program does not test hearing."),
              (38, 39), 3000.5, ("διαγνωστική συσχέτιση", "diagnostic association")),
    InfoEntry("info-ehf", ("8000–16000 Hz", "8000–16000 Hz"), "RNG", ("B",),
              ("Η ακοή πάνω από τα 8 kHz συμβάλλει στην κατανόηση της ομιλίας μέσα σε θόρυβο. Από 116 άτομα με "
               "«φυσιολογική» ακοή, 74 είχαν κάποια απώλεια πάνω από τα 8 kHz.",
               "Hearing above 8 kHz contributes to understanding speech in noise. Of 116 people with “normal” "
               "hearing, 74 had some loss above 8 kHz."),
              ("Αφορά όλη τη ζώνη και την ομιλία, όχι έναν τόνο.",
               "It concerns the whole band and speech, not a single tone."),
              (42, 43), 8000.5, ("συσχέτιση και ψυχοακουστική", "association and psychoacoustics")),
    InfoEntry("info-speech", ("Περίπου 13000 Hz", "About 13000 Hz"), "SP", ("B",),
              ("Κατά μέσο όρο οι ακροατές αντιλαμβάνονταν ότι κόπηκαν οι υψηλές συχνότητες της ομιλίας, όταν το όριο "
               "ήταν έως περίπου 13 kHz.",
               "On average, listeners noticed that the high frequencies of speech had been cut when the limit was up "
               "to about 13 kHz."),
              ("Η μελέτη χρησιμοποίησε φιλτραρισμένη ομιλία, όχι καθαρό τόνο.",
               "The study used filtered speech, not a pure tone."),
              (43,), 13000.0, ("ψυχοακουστική", "psychoacoustics")),
    InfoEntry("info-vhf", ("13500–20000 Hz", "13500–20000 Hz"), "RNG", ("B", "N"),
              ("Ακουστοί τόνοι σε αυτή τη ζώνη προκάλεσαν μεγαλύτερη δυσφορία από τόνο 1 kHz. Δεν άλλαξαν η επίδοση "
               "προσοχής και η δερματική αγωγιμότητα. Όσοι ανέφεραν ήδη ευαισθησία δυσκολεύονταν και να "
               "συγκεντρωθούν.",
               "Audible tones in this band caused more discomfort than a 1 kHz tone. Attention performance and skin "
               "conductance did not change. People who already reported sensitivity also found it harder to "
               "concentrate."),
              ("Στη μελέτη η στάθμη ρυθμιζόταν για κάθε άτομο, στα 82–92 dB, με βαθμονομημένο εξοπλισμό. Μην "
               "προσπαθήσετε να την επαναλάβετε.",
               "In the study the level was set for each person, at 82–92 dB, with calibrated equipment. Do not try "
               "to repeat it."),
              (47,), 13500.0, ("B για δυσφορία, N για επίδοση", "B for discomfort, N for performance")),
    InfoEntry("info-limit", ("16000–20000 Hz", "16000–20000 Hz"), "RNG", ("B",),
              ("Τα κατώφλια ακοής ανεβαίνουν απότομα προς τα 20 kHz, με μεγάλες διαφορές από άτομο σε άτομο. Το ότι "
               "ακούει κάποιος τόσο ψηλά δεν δείχνει ειδική κατάσταση συνείδησης.",
               "Hearing thresholds rise steeply towards 20 kHz, with large differences between people. Hearing this "
               "high does not indicate a special state of consciousness."),
              ("Αφορά όλη τη ζώνη. Οι τόνοι 16000 έως 20000 Hz υπάρχουν χωριστά στον κατάλογο.",
               "It concerns the whole band. The tones from 16000 to 20000 Hz are listed separately in the catalogue."),
              (46, 48), 16000.5, ("φυσιολογική μέτρηση", "physiological measurement")),
    InfoEntry("info-us", ("20000–22000 Hz", "20000–22000 Hz"), "RNG", ("B", "Ø"),
              ("Λίγοι ακούν τόσο ψηλά. Η έρευνα για την έκθεση του κοινού σε υπερήχους μέσω του αέρα είναι "
               "περιορισμένη και οι οδηγίες ανεπαρκείς. Δεν υπάρχει καθιερωμένη θεραπευτική ή γνωστική δράση.",
               "Few people hear this high. Research on public exposure to airborne ultrasound is limited and the "
               "guidelines are inadequate. There is no established therapeutic or cognitive effect."),
              ("Αφορά όλη τη ζώνη. Μην επιχειρείτε αυτοσχέδια έκθεση σε υπερήχους.",
               "It concerns the whole band. Do not attempt improvised exposure to ultrasound."),
              (48, 50), 20000.5, ("B για τα κατώφλια, Ø για θεραπεία", "B for thresholds, Ø for therapy")),
    InfoEntry("info-hypersonic", ("Πάνω από 20 kHz, μουσική", "Above 20 kHz, music"), "MT", ("C", "N"),
              ("Το λεγόμενο hypersonic effect: το 2000 αναφέρθηκε αύξηση άλφα στο EEG με μουσική που είχε και "
               "συστατικά πάνω από 22 kHz, μόνο όταν παίζονταν μαζί με τα ακουστά. Μελέτη του 2020 σε 38 άτομα δεν "
               "βρήκε ότι ο εγκέφαλος ξεχωρίζει τέτοια συστατικά.",
               "The so-called hypersonic effect: in 2000 an increase in EEG alpha was reported with music that also "
               "had components above 22 kHz, only when played together with the audible ones. A 2020 study of 38 "
               "people did not find that the brain distinguishes such components."),
              ("Χρειάζεται ειδική ηχογράφηση και εξοπλισμός. Δεν ήταν πείραμα καθαρού τόνου.",
               "It needs a special recording and equipment. It was not a pure tone experiment."),
              (51, 52), 22001.0, ("διαφορετικές μετρήσεις", "different measurements")),
]

BY_ID = {p.id: p for p in PRESETS}
DEFAULT_ID = "pt-440"


def all_entries():
    return sorted(PRESETS + INFO_ENTRIES, key=lambda e: e.spec.freq if isinstance(e, Preset) else e.sort)

# -- εφαρμογές ---------------------------------------------------------------------------------------------------------
# Σύντομες ετικέτες μόνο από όσα γράφει ο κατάλογος για κάθε καταχώριση. Η αντιστοίχιση γράφεται εδώ με το χέρι, μαζί με
# την πηγή της. Δεν βγαίνει από αναζήτηση λέξεων.
USE_NAMES = {
    "sleep": ("Ύπνος", "Sleep"),
    "relaxation": ("Χαλάρωση", "Relaxation"),
    "stress": ("Στρες και ένταση", "Stress and tension"),
    "anxiety": ("Άγχος", "Anxiety"),
    "mood": ("Διάθεση", "Mood"),
    "attention": ("Προσοχή και εγρήγορση", "Attention and vigilance"),
    "memory": ("Μνήμη", "Memory"),
    "cognition": ("Γνωστική επίδοση", "Cognitive performance"),
    "creativity": ("Δημιουργική σκέψη", "Creative thinking"),
    "arousal": ("Συναισθηματική διέγερση", "Emotional arousal"),
    "heart": ("Καρδιακός ρυθμός", "Heart rate"),
    "pain": ("Πόνος", "Pain"),
    "alzheimer": ("Νόσος Alzheimer", "Alzheimer's disease"),
    "tinnitus": ("Εμβοές", "Tinnitus"),
    "discomfort": ("Δυσφορία και συμπτώματα", "Discomfort and symptoms"),
    "hearing": ("Έλεγχος ακοής", "Hearing test"),
    "threshold": ("Όρια ακοής", "Limits of hearing"),
    "noise-damage": ("Βλάβη ακοής από θόρυβο", "Hearing damage from noise"),
    "speech": ("Κατανόηση ομιλίας", "Speech perception"),
    "assr": ("Μέτρηση ακουστικής απόκρισης", "Auditory response measurement"),
    "cortex": ("Χαρτογράφηση ακουστικού φλοιού", "Auditory cortex mapping"),
    "loudness": ("Καμπύλες ίσης ακουστότητας", "Equal-loudness contours"),
    "tuning": ("Κούρδισμα μουσικής", "Music tuning"),
    "archaeo": ("Ακουστική αρχαίων χώρων", "Acoustics of ancient sites"),
    "meditation": ("Διαλογισμός", "Meditation"),
    "awareness": ("Διευρυμένη επίγνωση", "Expanded awareness"),
    "inner": ("Εσωτερικές εμπειρίες", "Inner experiences"),
    "ritual": ("Τελετουργική χρήση", "Ritual use"),
    "cleansing": ("Ενεργειακός καθαρισμός", "Energetic cleansing"),
    "restoration": ("Ενεργειακή αποκατάσταση", "Energetic restoration"),
    "fear": ("Φόβος και αρνητικότητα", "Fear and negativity"),
    "past": ("Υπέρβαση αρνητικών εμπειριών", "Overcoming negative experiences"),
    "harmony": ("Αρμονία με τη φύση", "Harmony with nature"),
    "earth": ("Συντονισμός με τη Γη", "Resonance with the Earth"),
    "love": ("Αγάπη", "Love"),
    "dna": ("Αποκατάσταση DNA", "DNA repair"),
    "relations": ("Σχέσεις", "Relationships"),
    "intuition": ("Διαίσθηση", "Intuition"),
    "awakening": ("Πνευματική αφύπνιση", "Spiritual awakening"),
    "self": ("Ανώτερος εαυτός", "Higher self"),
    "consciousness": ("Ανώτερη συνείδηση", "Higher consciousness"),
    "chakra1": ("1ο τσάκρα, ρίζας (Μουλαντάρα)", "1st chakra, root (Muladhara)"),
    "chakra2": ("2ο τσάκρα, ιερό (Σβαντιστάνα)", "2nd chakra, sacral (Svadhisthana)"),
    "chakra3": ("3ο τσάκρα, ηλιακό πλέγμα (Μανιπούρα)", "3rd chakra, solar plexus (Manipura)"),
    "chakra4": ("4ο τσάκρα, καρδιάς (Αναχάτα)", "4th chakra, heart (Anahata)"),
    "chakra5": ("5ο τσάκρα, λαιμού (Βισούντα)", "5th chakra, throat (Vishuddha)"),
    "chakra6": ("6ο τσάκρα, τρίτο μάτι (Άτζνα)", "6th chakra, third eye (Ajna)"),
    "chakra7": ("7ο τσάκρα, κορυφής (Σαχασράρα)", "7th chakra, crown (Sahasrara)"),
    "telepathy": ("Τηλεπάθεια (πειράματα Ganzfeld)", "Telepathy (Ganzfeld experiments)"),
}

# Γράφεται κάτω από τις εφαρμογές όπου υπάρχει τσάκρα. Οι άλλες τιμές είναι του πίνακα 2 της [55].
CHAKRA_NOTE = (
    "Τσάκρα: σύγχρονη αντιστοίχιση. Δεν βρέθηκε αξιόπιστη μελέτη ότι η συχνότητα ενεργοποιεί το τσάκρα. Άλλες κλίμακες "
    "δίνουν διαφορετικά Hz.",
    "Chakras: a modern pairing. No reliable study was found showing that the frequency activates the chakra. Other scales "
    "give different Hz.")
CHAKRA_MORE = {
    "chakra3": ("Οι μελέτες για τα 528 Hz δεν αφορούσαν τα τσάκρα.", "The 528 Hz studies were not about chakras."),
    "chakra7": ("Η πηγή [55] γράφει 936 Hz. Τα 963 Hz είναι από την [56].",
                "Source [55] gives 936 Hz. The 963 Hz value is from [56]."),
}

USE_STATUS = {
    "S": ("Μελετήθηκε", "Studied"),
    "U": ("Μελετήθηκε, αβέβαιο αποτέλεσμα", "Studied, uncertain result"),
    "N": ("Μελετήθηκε, δεν βρέθηκε αποτέλεσμα", "Studied, no effect found"),
    "W": ("Μελετήθηκε, χειρότερη επίδοση", "Studied, poorer performance"),
    "E": ("Καθιερωμένη χρήση", "Established use"),
    "D": ("Ισχυρισμός χωρίς απόδειξη", "Unproven claim"),
}

# Η μελέτη δεν έγινε με τον ήχο που παίζει εδώ.
USE_STIMULUS = {
    "MT": ("με μουσική", "with music"),
    "MTB": ("με πολυτονικό ήχο", "with multi-tone sound"),
}


def _uses(text):
    """«sleep S 1; relaxation D 19,20» -> (("sleep", "S", (1,)), ("relaxation", "D", (19, 20)))"""
    out = []
    for part in text.split(";"):
        if part.strip():
            tag, status, refs = part.split()
            out.append((tag, status, tuple(int(n) for n in refs.split(","))))
    return tuple(out)


_LOPEZ = "arousal N 8"
_NONE = ""                         # ο κατάλογος δεν αναφέρει εφαρμογή
USES = {k: _uses(v) for k, v in {
    "am-0.1": _NONE,
    "bb-0.25": "sleep S 1",
    "am-0.8": "sleep S 3",
    "bb-1": "sleep U 1",
    "bb-1.5": "attention W 4; relaxation D 19",
    "bb-2": _NONE,
    "bb-3": "sleep S 6",
    "bb-3-174": "sleep S 7; mood S 7",
    "bb-4": "attention W 4; relaxation D 19",
    "bb-4.53": _LOPEZ,
    "bb-5": "meditation D 19; awareness D 19",
    "bb-6-250": "stress S 9; meditation D 9",
    "mb-6": "anxiety S 10",
    "bb-6-340": "memory N 11; anxiety N 11",
    "bb-7": "inner D 19",
    "bb-8.97": _LOPEZ,
    "mb-10": "anxiety S 10",
    "bb-10-340": "stress U 11; memory N 11; anxiety N 11",
    "bb-10-creative": "creativity U 13",
    "bb-16-24a": "attention S 4; mood S 4",
    "bb-16-340": "memory N 11; anxiety N 11",
    "bb-17.93": _LOPEZ,
    "pt-20": _NONE,
    "am-20": "assr E 14",
    "bb-24": "attention S 4; mood S 4",
    "bb-34.49": _LOPEZ,
    "am-40": "assr E 14",
    "bb-40": "attention N 15; anxiety N 15",
    "bb-40-creative": "creativity U 13",
    "mb-40": "anxiety S 10",
    "bb-57.3": _LOPEZ,
    "am-90": "hearing E 14; assr E 14",
    "pt-90": "archaeo S 18",
    "pt-100": "archaeo S 18",
    "pt-110": "archaeo S 18; ritual D 18",
    "pt-111": "ritual D 18",
    "pt-120": "archaeo S 18",
    "pt-125": "hearing E 24",
    "pt-130": "archaeo S 18",
    "pt-174": "pain D 23; stress D 23; cleansing D 23",
    "pt-250": "hearing E 24",
    "pt-285": "restoration D 23",
    "pt-340": _NONE,
    "pt-373": _NONE,
    "pt-396": "fear D 23; chakra1 D 55",
    "pt-417": "past D 23; cleansing D 23; chakra2 D 55",
    "pt-432": "anxiety S 26; heart U 25; cognition N 27; harmony D 25,26",
    "pt-440": "tuning E 25,26; anxiety S 26",
    "pt-500": "hearing E 24",
    "pt-528": "stress S 28; cognition N 27; love D 23; dna D 23; chakra3 D 55",
    "pt-639": "relations D 23; love D 23; chakra4 D 55",
    "pt-741": "cleansing D 23; chakra5 D 55",
    "pt-852": "intuition D 23; awakening D 23; chakra6 D 55",
    "pt-963": "self D 23; chakra7 D 56",
    "pt-1000": "hearing E 24,32,33; assr E 14",
    "pt-1250": "loudness E 34",
    "pt-1414": "cortex S 31",
    "pt-1600": "cortex S 35",
    "pt-2000": "hearing E 24,32,33",
    "pt-2500": "loudness E 34",
    "pt-2828": "cortex S 31",
    "pt-3000": "hearing E 24",
    "pt-3150": "loudness E 34",
    "pt-3200": "cortex S 35",
    "pt-4000": "hearing E 24,32,33; cortex S 31",
    "pt-5000": "loudness E 34",
    "pt-5657": "cortex S 31",
    "pt-6000": "hearing E 24; noise-damage S 39",
    "pt-6300": "loudness E 34",
    "pt-6400": "cortex S 35",
    "pt-8000": "hearing E 24; cortex S 31",
    "pt-9000": "hearing E 24,44,45",
    "pt-10000": "hearing E 44,45",
    "pt-11200": "hearing E 45",
    "pt-12000": "threshold S 46",
    "pt-12500": "hearing E 45; loudness E 34",
    "pt-14000": "hearing E 45",
    "pt-15000": "threshold S 44,46",
    "pt-16000": "hearing E 24,44,45",
    "pt-17000": "threshold S 46,48",
    "pt-18000": "threshold S 46,48",
    "pt-19000": "threshold S 46,48",
    "pt-20000": "discomfort N 49",
    "pt-21000": "threshold S 48",
    "pt-22000": "threshold S 48; consciousness D 48,50",
    "info-cl": "sleep S 2; memory S 2",
    "info-delta": "relaxation D 19",
    "info-if": "discomfort N 5",
    "info-theta": "meditation D 19",
    "info-schumann": "earth D 12",
    "info-alpha": _NONE,
    "info-12": _NONE,
    "info-beta": _NONE,
    "info-gamma": "consciousness D 21",
    "info-genus": "alzheimer U 16",
    "info-vat": "pain U 17",
    "info-tinnitus": "tinnitus U 40,41",
    "info-harsh": "discomfort S 36,37",
    "info-notch": "noise-damage S 38,39",
    "info-ehf": "speech S 42,43",
    "info-speech": "speech S 43",
    "info-vhf": "discomfort S 47; attention N 47",
    "info-limit": "threshold S 46,48",
    "info-us": "threshold S 48",
    "info-hypersonic": _NONE,
}.items()}

# Ο κατάλογος (§11) συνδέει την τηλεπάθεια μόνο με τον θόρυβο των πειραμάτων Ganzfeld, όχι με κάποια συχνότητα.
NOISE_USES = _uses("telepathy D 22")


def uses_of(spec, entry=None):
    """(εφαρμογές, κωδικός ερεθίσματος, βρέθηκε στον κατάλογο) για αυτό που είναι επιλεγμένο.

    Χωρίς προεπιλογή μετρούν μόνο καταχωρίσεις με ακριβώς ίδια συχνότητα και ίδιο τύπο. Οι κοντινές δεν αναφέρονται.
    """
    if entry is not None:
        return USES[entry.id], getattr(entry, "studied", ""), True
    if spec.kind in (WN, PN):
        return NOISE_USES, "", True
    same = [p for p in PRESETS if p.spec.kind == spec.kind and p.spec.freq == spec.freq]
    out = []
    for p in same:
        for u in USES[p.id]:
            if u not in out:
                out.append(u)
    return tuple(out), same[0].studied if same else "", bool(same)
