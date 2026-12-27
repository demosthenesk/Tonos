package io.github.demosthenesk.tonos

import org.json.JSONArray
import org.json.JSONObject
import java.text.Normalizer
import java.util.Locale

/** Εφαρμογή που αναφέρει ο κατάλογος: ετικέτα, είδος τεκμηρίωσης και πηγές. */
data class Use(val tag: String, val status: String, val refs: List<Int>)

/** Εξήγηση ενός βαθμού στη σελίδα «Τεκμηρίωση». */
class GradeInfo(val code: String, val title: List<String>, val not: List<String>, val entry: String, val example: List<String>, val sources: List<Int>)

/** Οι εφαρμογές αυτού που είναι επιλεγμένο. found: υπάρχει στον κατάλογο. */
class Uses(val list: List<Use>, val studied: String, val found: Boolean)

/** Μία καταχώριση. spec == null: μόνο για ενημέρωση, δεν παίζεται. */
class Entry(
    val id: String, val spec: Spec?, val grade: List<String>, val gradeNote: List<String>, val finding: List<String>,
    val sources: List<Int>, val claim: List<String>, val note: List<String>, val why: List<String>, val carrier: String,
    private val range: List<String>, val code: String, val sort: Double, val uses: List<Use>, val studied: String,
) {
    val title get() = spec?.let { hz(it.freq) } ?: tr(range)
    val refs get() = sources.joinToString(" ") { "[$it]" }
    val kindName get() = Catalogue.kindName(spec?.kind ?: code)
}

/** Ο κατάλογος και τα κοινά κείμενα, από το αρχείο που βγάζει το android/export_data.py. */
object Catalogue {
    lateinit var entries: List<Entry> private set
    lateinit var byId: Map<String, Entry> private set
    lateinit var grades: List<Pair<String, List<String>>> private set
    lateinit var sources: Map<Int, List<String>> private set
    lateinit var safety: List<List<String>> private set
    lateinit var defaultId: String private set
    lateinit var evidenceIntro: List<List<String>> private set
    lateinit var gradeInfo: List<GradeInfo> private set
    lateinit var combinedIntro: List<String> private set
    lateinit var combined: List<Triple<String, List<String>, List<Int>>> private set
    lateinit var usesInfo: List<Pair<List<String>, List<String>>> private set
    lateinit var useNames: Map<String, List<String>> private set
    lateinit var useStatus: Map<String, List<String>> private set
    lateinit var useStimulus: Map<String, List<String>> private set
    lateinit var chakraNote: List<String> private set
    lateinit var chakraMore: Map<String, List<String>> private set
    lateinit var sourcesNote: List<String> private set
    private lateinit var noiseUses: List<Use>
    private lateinit var kinds: Map<String, List<String>>
    private lateinit var kindHelp: Map<String, List<String>>
    private lateinit var highTone: List<String>
    val bands = listOf(0.0 to 20.0, 20.0 to 1000.0, 1000.0 to 8000.0, 8000.0 to 16_000.0, 16_000.0 to 1e9)

    @Synchronized
    fun load(json: () -> String) {
        if (::entries.isInitialized) return
        val d = JSONObject(json())
        kinds = d.getJSONObject("kinds").map { strings(it as JSONArray) }
        kindHelp = d.getJSONObject("kindHelp").map { strings(it as JSONArray) }
        grades = listOf("A", "B", "C", "N", "D", "Ø").map { it to strings(d.getJSONObject("grades").getJSONArray(it)) }
        sources = d.getJSONObject("sources").map { strings(it as JSONArray) }.mapKeys { it.key.toInt() }.toSortedMap()
        safety = d.getJSONArray("safety").items().map { strings(it as JSONArray) }
        highTone = strings(d.getJSONArray("highTone"))
        useNames = d.getJSONObject("useNames").map { strings(it as JSONArray) }
        useStatus = d.getJSONObject("useStatus").map { strings(it as JSONArray) }
        useStimulus = d.getJSONObject("useStimulus").map { strings(it as JSONArray) }
        val ev = d.getJSONObject("evidence")
        fun refs(o: JSONObject) = o.getJSONArray("sources").items().map { (it as Number).toInt() }
        evidenceIntro = ev.getJSONArray("intro").items().map { strings(it as JSONArray) }
        gradeInfo = ev.getJSONArray("grades").items().map { it as JSONObject }.map {
            GradeInfo(it.getString("code"), strings(it.getJSONArray("title")), strings(it.getJSONArray("not")), it.getString("entry"),
                strings(it.getJSONArray("example")), refs(it)) }
        combinedIntro = strings(ev.getJSONArray("combinedIntro"))
        combined = ev.getJSONArray("combined").items().map { it as JSONObject }.map { Triple(it.getString("entry"), strings(it.getJSONArray("text")), refs(it)) }
        usesInfo = ev.getJSONArray("uses").items().map { it as JSONArray }.map { strings(it.getJSONArray(0)) to strings(it.getJSONArray(1)) }
        chakraNote = strings(d.getJSONArray("chakraNote"))
        chakraMore = d.getJSONObject("chakraMore").map { strings(it as JSONArray) }
        sourcesNote = strings(d.getJSONArray("sourcesNote"))
        noiseUses = uses(d.getJSONArray("noiseUses"))
        defaultId = d.getString("default")
        val list = d.getJSONArray("entries").items().map { entry(it as JSONObject) }
        byId = list.associateBy { it.id }
        entries = list
    }

    private fun entry(d: JSONObject): Entry {
        val spec = d.optJSONObject("spec")?.let(Spec::fromJson)
        fun s(k: String) = strings(d.optJSONArray(k))
        return Entry(d.getString("id"), spec, s("grade"), s("gradeNote"), s("finding"),
            d.getJSONArray("sources").items().map { (it as Number).toInt() }, s("claim"), s("note"), s("why"),
            d.optString("carrier"), s("range"), d.optString("code"), spec?.freq ?: d.getDouble("sort"),
            uses(d.getJSONArray("uses")), d.getString("studied"))
    }

    private fun uses(a: JSONArray) = a.items().map { it as JSONArray }.map { u ->
        Use(u.getString(0), u.getString(1), u.getJSONArray(2).items().map { (it as Number).toInt() }) }

    /** Χωρίς προεπιλογή μετρούν μόνο καταχωρίσεις με ακριβώς ίδια συχνότητα και ίδιο τύπο. */
    fun usesOf(spec: Spec?, entry: Entry? = null): Uses {
        if (entry != null) return Uses(entry.uses, entry.studied, true)
        if (spec!!.kind == WN || spec.kind == PN) return Uses(noiseUses, "", true)
        val same = entries.filter { it.spec != null && it.spec.kind == spec.kind && it.spec.freq == spec.freq }
        return Uses(same.flatMap { it.uses }.distinct(), same.firstOrNull()?.studied ?: "", same.isNotEmpty())
    }

    fun kindName(k: String) = tr(kinds.getValue(k))
    fun kindHelp(k: String) = tr(kindHelp.getValue(k))
    fun highToneQuestion() = tr(highTone)

    // -- αναζήτηση, με τους κανόνες της σελίδας «Κατάλογος» του υπολογιστή
    private var indexLang = ""
    private var index = emptyList<String>()

    private fun hay(): List<String> {
        if (indexLang != I18n.lang) {
            index = entries.map { e ->
                val f = e.spec?.freq ?: 0.0
                plain((listOf(e.title, if (f >= 1000) String.format(Locale.US, "%,.0f", f) else "", e.kindName, e.refs) +
                    e.finding + e.claim + e.note + e.why + e.uses.flatMap { useNames.getValue(it.tag) } + e.sources.map { sources.getValue(it)[0] }).joinToString(" "))
            }
            indexLang = I18n.lang
        }
        return index
    }

    fun plain(text: String) = Normalizer.normalize(text.lowercase(Locale.ROOT), Normalizer.Form.NFD)
        .replace(Regex("\\p{M}+"), "").replace(',', '.').replace('ς', 'σ')

    fun search(text: String, kind: String = "", grade: String = "", band: Int = -1, use: String = ""): List<Entry> {
        val words = plain(text).replace(Regex("(\\d)(hz)"), "$1 $2").split(Regex("\\s+")).filter { it.isNotEmpty() }
            .map { if (it.length > 4 && it.endsWith("σ")) it.dropLast(1) else it }
        val (low, high) = bands.getOrElse(band) { 0.0 to 1e9 }
        val hay = hay()
        return entries.filterIndexed { i, e ->
            (kind.isEmpty() || kind == (e.spec?.kind ?: "info")) && (grade.isEmpty() || grade in e.grade) &&
                (use.isEmpty() || e.uses.any { it.tag == use }) && e.sort in low..high && words.all { w ->
                    if (w.replace(".", "").let { it.isNotEmpty() && it.all(Char::isDigit) }) " $w " in " ${hay[i]} "
                    else w in hay[i]
                }
        }
    }

    private fun strings(a: JSONArray?) = a?.items()?.map { it.toString() } ?: emptyList()
    private fun JSONArray.items() = (0 until length()).map { get(it) }
    private fun <T> JSONObject.map(f: (Any) -> T): Map<String, T> = keys().asSequence().associateWith { f(get(it)) }
}
