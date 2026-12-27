package io.github.demosthenesk.tonos

/** Κείμενα που εξαρτώνται από τη ρύθμιση. Τα τεστ τα συγκρίνουν με το tonos/texts.py λέξη προς λέξη. */
fun headline(s: Spec) = if (s.kind in NOISE_KINDS) Catalogue.kindName(s.kind) else hz(s.freq)

fun describe(s: Spec): String {
    val (low, high) = s.tones()
    val t = when (s.kind) {
        PT -> tr("Καθαρός τόνος, ίδιος και στα δύο αυτιά", "Pure tone, identical in both ears")
        BB -> tr("Διωτικό διακρότημα: αριστερά ${hz(low)}, δεξιά ${hz(high)}",
            "Binaural beat: left ${hz(low)}, right ${hz(high)}")
        MB -> tr("Μονοφωνικό διακρότημα: ${hz(low)} και ${hz(high)} μαζί",
            "Monaural beat: ${hz(low)} and ${hz(high)} together")
        AM -> tr("Τόνος ${hz(low)} που πάλλεται ${num(s.freq)} φορές το δευτερόλεπτο",
            "${hz(low)} tone pulsating ${num(s.freq)} times per second")
        else -> return tr("Στερεοφωνικά ίδιος θόρυβος", "Identical noise in both ears")
    }
    return t + when {
        s.noise == "none" || s.noiseLevel <= 0 -> ""
        s.noise == "pink" -> tr(", με ροζ θόρυβο", ", with pink noise")
        else -> tr(", με λευκό θόρυβο", ", with white noise")
    }
}

fun outOfReach(rate: Int) = tr(
    "Η έξοδος ήχου δουλεύει στα ${num(rate.toDouble())} Hz και δεν μπορεί να αποδώσει αυτόν τον τόνο. Δεν παίζει τίποτε, " +
        "για να μην ακουστεί λάθος συχνότητα. Επιλέξτε άλλη έξοδο ή ρυθμίστε τη συσκευή στα 48000 Hz.",
    "The audio output runs at ${num(rate.toDouble())} Hz and cannot reproduce this tone. Nothing is played, so that you do " +
        "not hear a wrong frequency. Choose another output or set the device to 48000 Hz.")

/** (εξήγηση, είναι προειδοποίηση) */
fun advice(s: Spec, auto: Boolean): Pair<String, Boolean> {
    val f = s.freq
    val low = s.tones().first
    return when {
        s.kind == PT && f >= VERY_HIGH_TONE -> tr(
            "Οι περισσότεροι ενήλικες δεν ακούν τόσο ψηλά, και πολλά ηχεία δεν το αποδίδουν. Ο τόνος παίζει ακόμη κι " +
                "αν δεν τον ακούτε. Μην ανεβάσετε την ένταση. Η στάθμη περιορίζεται στα −30 dBFS.",
            "Most adults cannot hear this high, and many speakers do not reproduce it. The tone is playing even if " +
                "you do not hear it. Do not raise the volume. The level is limited to −30 dBFS.") to true
        s.kind == PT && f >= HIGH_TONE -> tr(
            "Τόσο υψηλοί τόνοι ακούγονται λιγότερο όσο μεγαλώνουμε. Ο τόνος παίζει ακόμη κι αν δεν τον ακούτε. Μην " +
                "ανεβάσετε την ένταση. Η στάθμη περιορίζεται στα −18 dBFS.",
            "Tones this high become harder to hear as we age. The tone is playing even if you do not hear it. Do " +
                "not raise the volume. The level is limited to −18 dBFS.") to true
        s.kind == PT && f < AUDIBLE_MIN -> tr(
            "Κάτω από περίπου 20 Hz ένας καθαρός τόνος δεν ακούγεται και τα ηχεία δεν τον αποδίδουν. Μην " +
                "ανεβάσετε την ένταση. Για να ακούσετε ρυθμό ${hz(f)}, χρησιμοποιήστε διαμόρφωση ή διακρότημα.",
            "Below about 20 Hz a pure tone is not audible and speakers cannot reproduce it. Do not raise the " +
                "volume. To hear a ${hz(f)} rhythm, use modulation or a beat.") to true
        s.kind in BEAT_KINDS && auto -> tr(
            "Τα ${hz(f)} δεν ακούγονται ως τόνος. Γι’ αυτό παίζει ένας ακουστός τόνος ${hz(low)} που πάλλεται με " +
                "ρυθμό ${hz(f)}. Δεν είναι το ίδιο ερέθισμα με υπόηχο ${hz(f)}.",
            "${hz(f)} cannot be heard as a tone. An audible ${hz(low)} tone pulsating at ${hz(f)} is played " +
                "instead. It is not the same stimulus as ${hz(f)} infrasound.") to false
        s.kind == AM && low > s.carrier -> tr(
            "Ο φορέας ανέβηκε στα ${hz(low)}, γιατί πρέπει να είναι τουλάχιστον διπλάσιος από τον ρυθμό.",
            "The carrier was raised to ${hz(low)}, because it must be at least twice the rate.") to true
        s.kind in setOf(BB, MB) && s.centered && s.carrier - f / 2 < CARRIER_MIN -> tr(
            "Ο χαμηλός τόνος κρατήθηκε στα 20 Hz, ώστε να μην πέσει κάτω από το όριο ακοής.",
            "The low tone was kept at 20 Hz so that it does not fall below the limit of hearing.") to true
        s.kind == BB && f > 40 -> tr(
            "Χρειάζονται στερεοφωνικά ακουστικά. Με τόσο μεγάλη διαφορά ακούγονται δύο χωριστοί τόνοι και όχι διακρότημα.",
            "Stereo headphones are required. With such a large difference you hear two separate tones, not a beat.") to true
        else -> Catalogue.kindHelp(s.kind) to false
    }
}

/** (επισήμανση, εξήγηση) για τα ακουστικά, ή null όταν δεν χρειάζεται. */
fun headphoneNote(s: Spec): Pair<String, String>? = when (s.headphones()) {
    2 -> tr("Απαραίτητα στερεοφωνικά ακουστικά", "Stereo headphones required") to
        tr("Χωρίς αυτά δεν δημιουργείται το διωτικό φαινόμενο.", "Without them the binaural effect does not occur.")
    1 -> tr("Συνιστώνται ακουστικά", "Headphones recommended") to
        tr("Τα μικρά ηχεία σχεδόν δεν αποδίδουν τόσο χαμηλούς τόνους. Μην ανεβάζετε την ένταση.",
            "Small speakers barely reproduce tones this low. Do not raise the volume.")
    else -> null
}

/** Τι δεν μπορεί να κάνει το ηχείο του κινητού. null όταν δεν χρειάζεται σημείωση ή υπάρχουν ακουστικά. */
fun phoneAdvice(s: Spec, headphones: Boolean): String? = when {
    headphones || s.kind in NOISE_KINDS -> null
    s.kind == BB -> tr(
        "Δεν βρέθηκαν ακουστικά. Συνδέστε τα και φορέστε το L αριστερά.",
        "No headphones found. Connect them and wear L on the left.")
    s.low() -> null                          // το λέει ήδη η επισήμανση των ακουστικών ή η προειδοποίηση για κάτω από 20 Hz
    s.tones().first < 200 -> tr(
        "Το ηχείο ενός κινητού συνήθως δεν αποδίδει τόσο χαμηλούς τόνους. Χρησιμοποιήστε ακουστικά και μην ανεβάσετε την ένταση.",
        "A phone speaker usually cannot reproduce tones this low. Use headphones and do not raise the volume.")
    else -> null
}

/** (ετικέτα, είδος και πηγή), π.χ. («Ύπνος», «Μελετήθηκε [1]»). */
fun useLine(u: Use, studied: String): Pair<String, String> {
    var text = tr(Catalogue.useStatus.getValue(u.status))
    val how = Catalogue.useStimulus[studied]
    if (how != null && u.status in "SUNW") text += " (" + tr(how) + ")"
    return tr(Catalogue.useNames.getValue(u.tag)) to text + " " + u.refs.joinToString(" ") { "[$it]" }
}

fun usesNote(u: Uses): String = when {
    u.list.isEmpty() && u.found -> tr("Ο κατάλογος δεν αναφέρει εφαρμογή.", "The catalogue reports no use.")
    u.list.isEmpty() -> tr("Δεν υπάρχει καταγεγραμμένη εφαρμογή στον κατάλογο.", "No use is recorded in the catalogue.")
    else -> {
        val chakras = u.list.map { it.tag }.filter { it.startsWith("chakra") }
        listOfNotNull(
            if (u.list.any { it.status in "SU" }) tr("«Μελετήθηκε» δεν σημαίνει ότι αποδείχθηκε.", "“Studied” does not mean proven.") else null,
            if (chakras.isEmpty()) null else tr(Catalogue.chakraNote),
            *chakras.mapNotNull { t -> Catalogue.chakraMore[t]?.let { tr(it) } }.toTypedArray(),
        ).joinToString(" ")
    }
}
