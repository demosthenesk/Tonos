"""Η σελίδα «Τεκμηρίωση»: τι σημαίνει κάθε βαθμός.

Η ακριβής σημασία κάθε βαθμού είναι στο GRADES, από την §3 του καταλόγου. Εδώ είναι η εξήγηση με απλά λόγια και τα
παραδείγματα, που έρχονται από πραγματικές καταχωρίσεις. Την ίδια σελίδα δείχνει και η έκδοση για Android.
"""
from tonos.presets import Preset, all_entries

INTRO = (
    ("Οι βαθμοί είναι συντακτική αξιολόγηση κάθε καταχώρισης του καταλόγου. Δεν είναι επίσημη αξιολόγηση GRADE.",
     "The grades are an editorial rating of each catalogue entry. They are not an official GRADE assessment."),
    ("Ο βαθμός αφορά το αποτέλεσμα που περιγράφεται, όχι τη συχνότητα γενικά.",
     "A grade is about the result described, not about the frequency in general."),
    ("Ένα A ή B για φυσιολογική μέτρηση δεν σημαίνει θεραπεία και δεν πιστοποιεί μεταφυσική ιδιότητα.",
     "An A or B for a physiological measurement does not mean therapy and does not certify a metaphysical property."),
    ("Τα A, B και C δείχνουν πόσο ισχυρή είναι η τεκμηρίωση. Τα N, D και Ø λένε κάτι διαφορετικό και δεν είναι "
     "χαμηλότεροι βαθμοί της ίδιας κλίμακας.",
     "A, B and C show how strong the evidence is. N, D and Ø say something different and are not lower steps of the "
     "same scale."),
)

# βαθμός: (τίτλος, τι δεν σημαίνει, παράδειγμα: καταχώριση, κείμενο, πηγές)
GRADE_INFO = {
    "A": (("Καθιερωμένη μέτρηση", "Established measurement"),
          ("Δεν σημαίνει ότι ο ήχος θεραπεύει ή ότι έχει κάποια ειδική ιδιότητα.",
           "It does not mean that the sound heals or has any special property."),
          "pt-4000", ("Χρησιμοποιείται σε εξετάσεις ακοής. Δεν υπάρχει απόδειξη ότι χαλαρώνει ή αυξάνει τη νοημοσύνη.",
                      "It is used in hearing tests. There is no evidence that it relaxes or raises intelligence."),
          (24,)),
    "B": (("Ελεγχόμενες μελέτες με περιορισμούς", "Controlled studies with limits"),
          ("Δεν σημαίνει ότι το ίδιο ισχύει για κάθε άνθρωπο ή για κάθε τρόπο ακρόασης.",
           "It does not mean that the same holds for every person or every way of listening."),
          "pt-18000", ("Μετρήθηκε αν ακούγεται, κοντά στο ανώτερο όριο της ακοής. Σε μία μελέτη οι μετρήσεις πάνω από "
                       "αυτό ίσως επηρεάστηκαν από παραμορφώσεις του σήματος.",
                       "Whether it can be heard was measured, near the upper limit of hearing. In one study the "
                       "measurements above it may have been affected by signal distortion."),
          (46, 48)),
    "C": (("Προκαταρκτική έρευνα", "Preliminary research"),
          ("Δεν σημαίνει ότι το αποτέλεσμα αποδείχθηκε. Χρειάζονται μεγαλύτερες μελέτες.",
           "It does not mean that the result is proven. Larger studies are needed."),
          "bb-3", ("Σε 24 άτομα μεγάλωσε η διάρκεια του σταδίου ύπνου N3. Δεν είναι θεραπεία αϋπνίας.",
                   "In 24 people the N3 sleep stage lasted longer. It is not a treatment for insomnia."),
          (6,)),
    "N": (("Δεν βρέθηκε σημαντικό αποτέλεσμα", "No significant result found"),
          ("Δεν σημαίνει ότι αποδείχθηκε πως δεν υπάρχει καμία επίδραση. Αφορά μόνο ό,τι μετρήθηκε.",
           "It does not mean that the absence of any effect was proven. It covers only what was measured."),
          "bb-40", ("Σε 58 ενηλίκους δεν βελτιώθηκαν σημαντικά η προσοχή ή το άγχος.",
                    "In 58 adults attention and anxiety did not improve significantly."),
          (15,)),
    "D": (("Ισχυρισμός χωρίς απόδειξη", "Unproven claim"),
          ("Δεν σημαίνει ότι έγινε μελέτη που τον επιβεβαίωσε, ούτε ότι κάποια τον διέψευσε.",
           "It does not mean that a study confirmed it, nor that one disproved it."),
          "pt-852", ("Λέγεται ότι αυξάνει τη διαίσθηση. Δεν τεκμηριώνεται ειδική επίδραση.",
                     "It is said to increase intuition. No specific effect is documented."),
          (23,)),
    "Ø": (("Δεν βρέθηκε ειδική δημοσίευση", "No specific publication found"),
          ("Δεν σημαίνει ότι δεν υπάρχει καμία μελέτη πουθενά. Σημαίνει ότι η έρευνα του καταλόγου δεν βρήκε.",
           "It does not mean that no study exists anywhere. It means that the catalogue's search found none."),
          "pt-340", ("Χρησιμοποιήθηκε σε μελέτες ως φορέας ή ήχος ελέγχου. Δεν αποδείχθηκε δική του ιδιότητα.",
                     "It was used in studies as a carrier or control sound. No property of its own was shown."),
          (11, 13)),
}

COMBINED_INTRO = (
    "Όταν μια καταχώριση έχει περισσότερους βαθμούς, ο καθένας αφορά διαφορετικό αποτέλεσμα. Δεν βγαίνει μέσος όρος. "
    "Δίπλα στο σήμα γράφεται, όπου χρειάζεται, τι αφορά ο καθένας.",
    "When an entry has more than one grade, each one is about a different result. They are not averaged. Where needed, "
    "a note next to the badge says what each one is about.")

# παραδείγματα σύνθετων βαθμών: (καταχώριση, εξήγηση, πηγές)
COMBINED = (
    ("pt-6000", ("A για τη μέτρηση στην ακοομετρία, B για τη σχέση με τη βλάβη ακοής από θόρυβο.",
                 "A for the measurement in audiometry, B for the link with hearing damage from noise."), (24, 39)),
    ("bb-0.25", ("C για τον γρηγορότερο ύπνο σε 12 άτομα, N γιατί δεν επιβεβαιώθηκε συγχρονισμός EEG.",
                 "C for falling asleep faster in 12 people, N because EEG synchronisation was not confirmed."), (1,)),
    ("pt-17000", ("B για το αν ακούγεται, Ø γιατί δεν βρέθηκε θεραπευτική δοκιμή.",
                  "B for whether it can be heard, Ø because no therapeutic trial was found."), (46, 47, 48)),
    ("info-delta", ("A για τη ζώνη δέλτα στο EEG του ύπνου, D για τους μεταφυσικούς ισχυρισμούς.",
                    "A for the delta band in the EEG of sleep, D for the metaphysical claims."), (19,)),
)

# οι ενδείξεις του πεδίου «Εφαρμογές» (USE_STATUS) και η σχέση τους με τους βαθμούς
USES_INFO = (
    (("Μελετήθηκε", "Studied"),
     ("Έγινε μελέτη για αυτή τη χρήση. Αντιστοιχεί σε A, B, C ή N. Αν δεν βρέθηκε αποτέλεσμα, αν είναι αβέβαιο ή αν η "
      "επίδοση ήταν χειρότερη, γράφεται δίπλα.",
      "A study looked at this use. It corresponds to A, B, C or N. If no effect was found, if the result is uncertain "
      "or if performance was poorer, this is written next to it.")),
    (("Καθιερωμένη χρήση", "Established use"),
     ("Χρησιμοποιείται στην πράξη, για παράδειγμα σε εξετάσεις ακοής. Αντιστοιχεί συνήθως σε A. Δεν είναι θεραπεία.",
      "It is used in practice, for example in hearing tests. It usually corresponds to A. It is not a therapy.")),
    (("Ισχυρισμός χωρίς απόδειξη", "Unproven claim"),
     ("Αντιστοιχεί σε D. Μπορεί να υπάρχει και σε ήχο με άλλον βαθμό, γιατί ο βαθμός αφορά ό,τι μετρήθηκε και όχι τον "
      "ισχυρισμό.",
      "It corresponds to D. It can also appear on a sound with another grade, because the grade is about what was "
      "measured and not about the claim.")),
)


def grade_counts(grade):
    """(καταχωρίσεις με αυτόν τον βαθμό, πόσες από αυτές παίζονται). Ίδιος κανόνας με το φίλτρο του καταλόγου."""
    found = [e for e in all_entries() if grade in e.grade]
    return len(found), sum(isinstance(e, Preset) for e in found)
