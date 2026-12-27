package io.github.demosthenesk.tonos

import java.math.BigDecimal
import java.math.RoundingMode

/** Κάθε κείμενο γράφεται δίγλωσσο στο σημείο που χρησιμοποιείται, όπως και στην εφαρμογή του υπολογιστή. */
object I18n {
    @Volatile var lang = "en"
        set(v) { field = if (v == "el") "el" else "en" }
}

fun tr(el: String, en: String) = if (I18n.lang == "el") el else en
fun tr(pair: List<String>) = if (pair.isEmpty()) "" else tr(pair[0], pair[1])

/** Αριθμός χωρίς περιττά μηδενικά, με το δεκαδικό σημείο της γλώσσας. */
fun num(v: Double): String {
    val s = BigDecimal(v).setScale(3, RoundingMode.HALF_EVEN).stripTrailingZeros().toPlainString()
    return if (I18n.lang == "el") s.replace('.', ',') else s
}

fun hz(v: Double) = "${num(v)} Hz"

private val THOUSANDS = Regex("[1-9]\\d?[.,]\\d\\d0")
private val NUMBER = Regex("\\d+([.,]\\d*)?|[.,]\\d+")

/** Κόμμα ή τελεία, σε κάθε γλώσσα. Το «12.500» είναι 12500 αν χωρά στο όριο. null αν δεν είναι αριθμός. */
fun parseFrequency(text: String, max: Double): Double? {
    val t = text.trim().replace(" ", "").replace("\u00a0", "")
    if (THOUSANDS.matches(t)) t.filter(Char::isDigit).toDouble().let { if (it <= max) return it }
    return if (NUMBER.matches(t)) t.replace(',', '.').toDouble() else null
}
