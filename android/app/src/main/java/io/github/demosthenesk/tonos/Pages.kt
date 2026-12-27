package io.github.demosthenesk.tonos

import android.app.AlertDialog
import android.content.ActivityNotFoundException
import android.content.Intent
import android.net.Uri
import android.text.Editable
import android.text.InputFilter
import android.text.InputType
import android.text.SpannableString
import android.text.SpannableStringBuilder
import android.text.Spanned
import android.text.TextPaint
import android.text.TextWatcher
import android.text.method.DigitsKeyListener
import android.text.method.LinkMovementMethod
import android.text.style.ClickableSpan
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.ViewGroup.LayoutParams.MATCH_PARENT
import android.view.ViewGroup.LayoutParams.WRAP_CONTENT
import android.view.inputmethod.EditorInfo
import android.widget.BaseAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ListView
import android.widget.ProgressBar
import android.widget.ScrollView
import android.widget.TextView
import kotlin.math.roundToInt

val KIND_ICON = mapOf(PT to R.drawable.ic_wave, BB to R.drawable.ic_headphones, MB to R.drawable.ic_volume,
    AM to R.drawable.ic_volume, WN to R.drawable.ic_quick, PN to R.drawable.ic_quick)

fun clock(seconds: Double): String {
    val s = maxOf(0, seconds.roundToInt())
    return if (s >= 3600) "%d:%02d:%02d".format(s / 3600, s / 60 % 60, s % 60) else "%d:%02d".format(s / 60, s % 60)
}

fun dbText(db: Double) = "−${(-db).roundToInt()} dBFS"

abstract class Page(val act: MainActivity) {
    val ui = act.ui
    val c = ui.c
    abstract val view: View
    open fun sync() = Unit
    open fun tick() = Unit
    open fun leave() = Unit

    /** Σελίδα που κυλά, με περιορισμένο πλάτος ώστε οι γραμμές να διαβάζονται σε tablet. */
    protected fun scroll(title: String, vararg views: View, maxWidth: Int = 680): ScrollView {
        val body = ui.column(ui.label(title, 24, bold = true).apply { ui.heading(this) }, *views, gap = 14)
        body.setPadding(ui.dp(16), ui.dp(16), ui.dp(16), ui.dp(24))
        val s = ScrollView(act)
        val holder = ui.centered(body, maxWidth)
        s.addView(holder, ViewGroup.LayoutParams(MATCH_PARENT, WRAP_CONTENT))
        // Τα πεδία δεν τραβούν μόνα τους την εστίαση και το πληκτρολόγιο.
        s.isFocusableInTouchMode = true
        s.descendantFocusability = ViewGroup.FOCUS_BEFORE_DESCENDANTS
        val here = Nav.screen
        s.post { s.scrollTo(0, Nav.scroll[here] ?: 0); s.setOnScrollChangeListener { _, _, y, _, _ -> Nav.scroll[here] = y } }
        return s
    }

    protected fun topBar(back: Screen, text: String) = ui.button(text, icon = R.drawable.ic_back) { act.go(back) }

    protected fun source(n: Int): TextView {
        val (title, url) = Catalogue.sources.getValue(n)
        val open = tr("Άνοιγμα", "Open")
        val s = SpannableString("[$n] $title $open")
        s.setSpan(object : ClickableSpan() {
            override fun onClick(v: View) {
                try { act.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
                catch (_: ActivityNotFoundException) { ui.tell(url) }
            }
            override fun updateDrawState(p: TextPaint) { p.color = c.blue; p.isUnderlineText = true }
        }, s.length - open.length, s.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        return ui.label(s, 14).apply { movementMethod = LinkMovementMethod.getInstance(); setPadding(0, ui.dp(5), 0, ui.dp(5)) }
    }

    protected fun gradeTitle(code: String) = tr(Catalogue.gradeInfo.first { it.code == code }.title)

    /** Σήμα βαθμού. Ανοίγει την εξήγησή του στη σελίδα «Τεκμηρίωση». */
    private fun grade(code: String) = ui.button(code) { Nav.explain = code; act.go(Screen.EVIDENCE) }.apply {
        typeface = android.graphics.Typeface.DEFAULT_BOLD
        contentDescription = tr("Βαθμός $code: ${gradeTitle(code)}. Τι σημαίνει", "Grade $code: ${gradeTitle(code)}. What it means")
    }

    protected fun example(id: String, text: List<String>) = Catalogue.byId.getValue(id).let { "${it.title} · ${it.kindName}: ${tr(text)}" }

    /** Οι εφαρμογές, μία σε κάθε γραμμή, με το είδος τους γραμμένο. */
    protected fun usesText(u: Uses): CharSequence {
        val out = android.text.SpannableStringBuilder()
        for (use in u.list) {
            val (name, kind) = useLine(use, u.studied)
            if (out.isNotEmpty()) out.append("\n")
            out.append(name, android.text.style.StyleSpan(android.graphics.Typeface.BOLD), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE).append(": ").append(kind)
        }
        val note = usesNote(u)
        if (note.isNotEmpty()) out.append(if (out.isEmpty()) "" else "\n").append(note)
        return out
    }

    /** Τι αναφέρεται για μία καταχώριση, με πηγές και βαθμό τεκμηρίωσης. */
    protected fun evidence(e: Entry): List<View> {
        val out = ArrayList<View>()
        fun block(title: String, text: CharSequence, warn: Boolean = false) {
            out += ui.muted(title)
            out += ui.label(text, color = if (warn) c.warn else c.text)
        }
        out += ui.muted(tr("Τεκμηρίωση", "Evidence"))
        out += ui.row(*e.grade.map { grade(it) }.toTypedArray()).apply {
            for (i in 1 until childCount) (getChildAt(i).layoutParams as LinearLayout.LayoutParams).leftMargin = ui.dp(8)
        }
        if (e.gradeNote.isNotEmpty()) out += ui.label(tr(e.gradeNote))
        out += ui.muted(e.grade.joinToString("\n") { g -> "$g: " + tr(Catalogue.grades.first { it.first == g }.second) })
        if (e.spec == null) block(tr("Γιατί δεν παίζεται", "Why it cannot be played"), tr(e.why), true)
        block(tr("Εφαρμογές", "Uses"), usesText(Catalogue.usesOf(null, e)))
        block(tr("Τι αναφέρεται", "What is reported"), tr(e.finding))
        if (e.claim.isNotEmpty()) block(tr("Δημοφιλής ή μεταφυσικός ισχυρισμός, μη αποδεδειγμένος",
            "Popular or metaphysical claim, unproven"), tr(e.claim))
        val notes = listOfNotNull(tr(e.note).ifEmpty { null }, if (e.carrier == "app") tr(
            "Ο φορέας ${hz(e.spec!!.carrier)} είναι επιλογή του προγράμματος. Ο κατάλογος δεν δίνει φορέα.",
            "The ${hz(e.spec.carrier)} carrier is chosen by the program. The catalogue does not give one.") else null)
        if (notes.isNotEmpty()) block(tr("Για τον ήχο που παίζει εδώ", "About the sound played here"), notes.joinToString(" "))
        out += ui.muted(tr("Πηγές", "Sources"))
        if (e.sources.isEmpty()) out += ui.label(tr("Καμία", "None"))
        e.sources.forEach { out += source(it) }
        return out
    }
}

/** Εικονίδιο και κείμενο για τα ακουστικά. Κρύβεται όταν ο ήχος δεν τα χρειάζεται. */
class HeadphoneNote(act: MainActivity, ui: Ui, private val short: Boolean = false) : LinearLayout(act) {
    private val text = ui.label("", if (short) 13 else 15)

    init {
        gravity = if (short) Gravity.CENTER_VERTICAL else Gravity.TOP
        addView(ImageView(act).apply { setImageResource(R.drawable.ic_headphones); setColorFilter(ui.c.accent) },
            LayoutParams(ui.dp(if (short) 16 else 20), ui.dp(if (short) 16 else 20)))
        addView(text, LayoutParams(0, WRAP_CONTENT, 1f).apply { leftMargin = ui.dp(8) })
    }

    fun show(s: Spec?) {
        val n = s?.let(::headphoneNote)
        visibility = visible(n != null)
        text.text = when {
            n == null -> ""
            short -> n.first
            else -> SpannableStringBuilder(n.first + ". " + n.second).apply {
                setSpan(android.text.style.StyleSpan(android.graphics.Typeface.BOLD), 0, n.first.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
        }
    }
}

// ------------------------------------------------------------------ Αναπαραγωγή
class PlayerPage(act: MainActivity) : Page(act) {
    private val freqLabel = ui.label("", 38, c.accent, true)
    private val desc = ui.label()
    private val uses = ui.label("", 15)
    private val state = ui.muted().apply { accessibilityLiveRegion = View.ACCESSIBILITY_LIVE_REGION_NONE }
    private val scope = Scope(act, ui).apply { minimumHeight = ui.dp(84) }
    private val scopeLabel = ui.label("", 12, c.muted).apply { gravity = Gravity.CENTER }
    private val play: Button = ui.button("", Ui.Kind.PRIMARY) {
        commit()
        Player.toggle()
        if (Player.playing) act.askNotifications()
    }.apply { textSize = 18f; minHeight = ui.dp(60) }
    private val headphones = HeadphoneNote(act, ui)
    private val phone = ui.label("", 14, c.warn)
    private val volume = ui.slider(tr("Ένταση του Tonos", "Tonos volume"), 0, 100, Player.volume) { Player.setVolume(it) }
    private val volumeValue = ui.label()
    private val volumeWarn = ui.label("", 14, c.warn)
    private val device = ui.slider(tr("Ένταση του κινητού", "Phone volume"), 0, Player.deviceMax, Player.deviceVolume) { Player.setDeviceVolume(it) }
    private val deviceValue = ui.label()
    private val deviceWarn = ui.label("", 14, c.warn)
    private val timer = LinearLayout(act)
    private val timerNote = ui.muted()
    private val presetBox = LinearLayout(act)
    private val rows = ui.column(gap = 12)
    private val advice = ui.label("", 14)
    private val audible = ui.button(tr("Παίξε το ως διαμόρφωση", "Play it as modulation")) { Player.makeAudible() }
    private val evidenceCard = ui.card()
    private var field: EditText? = null
    private var shownFreq = 0.0
    private var shownEntry: String? = "?"
    private var shownRows: List<Any?> = emptyList()
    private var values = HashMap<String, TextView>()
    override val view: View

    init {
        val hero = ui.card(freqLabel, desc, state, play, headphones, phone, ui.muted(tr("Εφαρμογές", "Uses")), uses, sized(scope, 92), scopeLabel)
        val sound = ui.card(
            ui.title(tr("Ένταση και χρόνος", "Volume and time")),
            ui.muted(tr("Ένταση του Tonos", "Tonos volume")), volume, volumeValue, volumeWarn, ui.sep(),
            ui.muted(tr("Ένταση του κινητού", "Phone volume")), device, deviceValue, deviceWarn, ui.sep(),
            ui.muted(tr("Διακοπή μετά από", "Stop after")), timer, timerNote, ui.sep(),
            ui.muted(tr("Σταματήστε αν νιώσετε ζάλη, ενόχληση ή εμβοές. Δεν αντικαθιστά ιατρική φροντίδα.",
                "Stop if you feel dizziness, discomfort or tinnitus. This does not replace medical care.")))
        val choose = ui.card(
            ui.title(tr("Επιλογή συχνότητας", "Choose a frequency")), presetBox, ui.sep(), rows, advice, audible,
            ui.button(tr("Αποθήκευση στις συχνότητές μου…", "Save to my frequencies…"), icon = R.drawable.ic_star) { save() })
        val title = tr("Αναπαραγωγή", "Player")
        view = if (act.wide) {
            val two = LinearLayout(act).apply {
                addView(ui.column(hero, sound, gap = 14), LinearLayout.LayoutParams(0, WRAP_CONTENT, 1f))
                addView(ui.column(choose, evidenceCard, gap = 14), LinearLayout.LayoutParams(0, WRAP_CONTENT, 1f).margins(ui.dp(14), 0, 0, 0))
            }
            scroll(title, two, maxWidth = 1200)
        } else scroll(title, hero, sound, choose, evidenceCard)
    }

    private fun sized(v: View, h: Int) = FrameLayout(act).apply { addView(v, FrameLayout.LayoutParams(MATCH_PARENT, ui.dp(h))) }

    private fun named(name: String, v: View) = ui.column(ui.muted(name), v, gap = 4)

    private fun buildRows(s: Spec) {
        rows.removeAllViews()
        values = HashMap()
        field = null
        with(ui) {
            if (s.kind !in NOISE_KINDS) {
                val top = if (s.kind in BEAT_KINDS && !Player.auto) RATE_MAX else FREQ_MAX
                val name = if (s.kind in BEAT_KINDS) tr("Ρυθμός", "Rate") else tr("Συχνότητα", "Frequency")
                rows.add(named(name + tr(" · 0,1 έως ${top.toInt()} Hz", " · 0.1 to ${top.toInt()} Hz"), frequency(name, top)))
            }
            rows.add(named(tr("Τύπος ήχου", "Sound type"),
                select(tr("Τύπος ήχου", "Sound type"), KINDS.map { it to Catalogue.kindName(it) }, s.kind) { Player.setKind(it) }), 12)
            if (s.kind in BEAT_KINDS) rows.add(percent("carrier", tr("Φορέας", "Carrier"), CARRIER_MIN.toInt(), CARRIER_MAX.toInt(),
                s.carrier.roundToInt()) { Player.edit(Player.spec.copy(carrier = it.toDouble())) }, 12)
            if (s.kind == BB || s.kind == MB) rows.add(named(tr("Δύο τόνοι", "Two tones"), select(tr("Δύο τόνοι", "Two tones"), listOf(
                false to tr("Φορέας και φορέας + ρυθμός", "Carrier and carrier + rate"),
                true to tr("Συμμετρικά γύρω από τον φορέα", "Symmetric around the carrier")), s.centered) { Player.edit(Player.spec.copy(centered = it)) }), 12)
            if (s.kind == AM) rows.add(percent("depth", tr("Βάθος", "Depth"), 5, 100, (s.depth * 100).roundToInt()) {
                Player.edit(Player.spec.copy(depth = it / 100.0)) }, 12)
            if (s.kind !in NOISE_KINDS) {
                rows.add(named(tr("Θόρυβος φόντου", "Background noise"), select(tr("Θόρυβος φόντου", "Background noise"), listOf(
                    "none" to tr("Χωρίς", "None"), "white" to tr("Λευκός", "White"), "pink" to tr("Ροζ", "Pink")), s.noise) {
                    Player.edit(Player.spec.copy(noise = it)) }), 12)
                if (s.noise != "none") rows.add(percent("noise", tr("Ποσοστό θορύβου", "Noise share"), 5, 90, (s.noiseLevel * 100).roundToInt()) {
                    Player.edit(Player.spec.copy(noiseLevel = it / 100.0)) }, 12)
            }
        }
    }

    private fun percent(key: String, name: String, lo: Int, hi: Int, value: Int, change: (Int) -> Unit): View {
        val v = ui.label()
        values[key] = v
        return ui.column(ui.row(ui.weighted(ui.muted(name)), v), ui.slider(name, lo, hi, value, change), gap = 0)
    }

    /** Πεδίο συχνότητας με κουμπιά. Εφαρμόζεται με «Τέλος» ή έξοδο από το πεδίο, ώστε το «100» να μην περνά από το 1 και το 10. */
    private fun frequency(name: String, top: Double): View {
        val e = EditText(act).apply {
            inputType = InputType.TYPE_CLASS_NUMBER or InputType.TYPE_NUMBER_FLAG_DECIMAL
            keyListener = DigitsKeyListener.getInstance("0123456789.,")
            setRawInputType(InputType.TYPE_CLASS_NUMBER or InputType.TYPE_NUMBER_FLAG_DECIMAL)
            filters = arrayOf(InputFilter.LengthFilter(10))
            imeOptions = EditorInfo.IME_ACTION_DONE
            isSingleLine = true
            setSelectAllOnFocus(true)
            textSize = 20f
            setTextColor(c.text)
            background = ui.box(c.input, 10, c.line)
            setPadding(ui.dp(14), ui.dp(8), ui.dp(14), ui.dp(8))
            minHeight = ui.dp(48)
            contentDescription = "$name (Hz)"
            setOnFocusChangeListener { _, on -> if (!on) commit() }
            setOnEditorActionListener { v, id, _ ->
                if (id == EditorInfo.IME_ACTION_DONE || id == EditorInfo.IME_NULL) {
                    commit()
                    v.clearFocus()
                    act.getSystemService(android.view.inputmethod.InputMethodManager::class.java).hideSoftInputFromWindow(v.windowToken, 0)
                    true
                } else false
            }
        }
        field = e
        fun step(sign: Int) = ui.button(if (sign > 0) "+" else "−") {
            commit()
            val v = Player.spec.freq
            val d = if (v + sign * 0.1 < 20) 0.1 else if (v + sign < 1000) 1.0 else if (v + sign * 10 < 10_000) 10.0 else 100.0
            Player.setFreq(((v + sign * d).coerceIn(FREQ_MIN, top) * 1000).roundToInt() / 1000.0)
        }.apply { textSize = 22f; contentDescription = if (sign > 0) tr("Αύξηση", "Increase") else tr("Μείωση", "Decrease") }
        return ui.row(step(-1), ui.weighted(e, left = 8), ui.label("Hz").apply { setPadding(ui.dp(8), 0, ui.dp(8), 0) }, step(1))
    }

    private fun commit() {
        val e = field ?: return
        val text = e.text.toString()
        if (text == num(shownFreq)) return
        val top = if (Player.spec.kind in BEAT_KINDS && !Player.auto) RATE_MAX else FREQ_MAX
        val v = parseFrequency(text, top)
        if (v == null) e.setText(num(shownFreq)) else Player.setFreq(((v.coerceIn(FREQ_MIN, top)) * 1000).roundToInt() / 1000.0)
        e.setText(num(Player.spec.freq))
    }

    override fun leave() = commit()

    private fun save() {
        commit()
        val s = Player.spec
        val e = EditText(act).apply {
            setText(if (s.kind in NOISE_KINDS) headline(s) else headline(s) + " · " + Catalogue.kindName(s.kind))
            filters = arrayOf(InputFilter.LengthFilter(80))
            isSingleLine = true
            selectAll()
            contentDescription = tr("Όνομα ρύθμισης", "Setting name")
        }
        val box = FrameLayout(act).apply { setPadding(ui.dp(20), ui.dp(8), ui.dp(20), 0); addView(e) }
        AlertDialog.Builder(act).setTitle(tr("Όνομα ρύθμισης", "Setting name")).setView(box)
            .setNegativeButton(tr("Άκυρο", "Cancel"), null).setPositiveButton(tr("Αποθήκευση", "Save")) { _, _ ->
                val name = e.text.toString().trim().replace(Regex("\\s+"), " ")
                if (name.isEmpty()) return@setPositiveButton
                if (Player.userPresets().none { it.first == name }) Player.saveUser(name)
                else ui.ask(tr("Υπάρχει ήδη ρύθμιση με όνομα «$name». Να αντικατασταθεί;", "A setting named “$name” already exists. Replace it?"),
                    tr("Αντικατάσταση", "Replace")) { if (it) Player.saveUser(name) }
            }.show()
    }

    private fun presetText(): String {
        val p = Player.preset ?: return tr("Δική μου συχνότητα (custom)", "My own frequency (custom)")
        if (p.startsWith("user:")) return p.drop(5)
        val e = Catalogue.byId.getValue(p.drop(4))
        return "${e.title} · ${e.kindName} ${e.refs}".trim()
    }

    override fun sync() {
        val s = Player.spec
        freqLabel.text = headline(s)
        desc.text = describe(s)
        scope.spec = s
        scopeLabel.text = if (s.kind == BB) tr("Σχηματικά: πάνω αριστερό, κάτω δεξί αυτί", "Schematic: top left ear, bottom right ear")
            else tr("Σχηματική κυματομορφή", "Schematic waveform")
        val shape = listOf(s.kind, s.noise, s.centered, Player.auto)
        if (shape != shownRows) {                    // οι ολισθητές δεν ξαναχτίζονται όσο ο χρήστης τους σέρνει
            shownRows = shape
            buildRows(s)
        }
        shownFreq = s.freq
        field?.let { if (!it.hasFocus() || it.text.toString() != num(s.freq)) it.setText(num(s.freq)) }
        values["carrier"]?.text = hz(s.carrier)
        values["depth"]?.text = "${(s.depth * 100).roundToInt()}%"
        values["noise"]?.text = "${(s.noiseLevel * 100).roundToInt()}%"
        audible.visibility = visible(s.kind == PT && s.freq < AUDIBLE_MIN)
        presetBox.removeAllViews()
        presetBox.addView(ui.button(presetText(), icon = R.drawable.ic_list) { act.go(Screen.CATALOGUE) }.apply {
            gravity = Gravity.CENTER_VERTICAL or Gravity.START
            contentDescription = tr("Προεπιλογή", "Preset") + ": " + presetText()
        }, LinearLayout.LayoutParams(MATCH_PARENT, WRAP_CONTENT))
        val e = Player.preset?.takeIf { it.startsWith("cat:") }?.let { Catalogue.byId[it.drop(4)] }
        uses.text = usesText(Catalogue.usesOf(s, e))
        if (e?.id != shownEntry) {
            shownEntry = e?.id
            evidenceCard.removeAllViews()
            evidenceCard.visibility = visible(e != null)
            if (e != null) with(ui) {
                evidenceCard.add(title("${e.title} · ${e.kindName}"))
                evidence(e).forEach { evidenceCard.add(it) }
            }
        }
        headphones.show(s)
        val note = phoneAdvice(s, Player.headphones())
        phone.text = note ?: ""
        phone.visibility = visible(note != null)
        buildTimer()
        tick()
    }

    private fun buildTimer() {
        if (timer.tag == Player.minutes) return
        timer.tag = Player.minutes
        timer.removeAllViews()
        val options = (listOf(5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 0) + Player.minutes).distinct().sortedBy { if (it == 0) 999 else it }
        timer.addView(ui.select(tr("Διακοπή μετά από", "Stop after"), options.map {
            it to if (it == 0) tr("Χωρίς όριο", "No limit") else tr("$it λεπτά", "$it min") }, Player.minutes) { Player.setMinutes(it) },
            LinearLayout.LayoutParams(MATCH_PARENT, WRAP_CONTENT))
        timerNote.text = if (Player.minutes == 0) tr("Χωρίς όριο χρόνου είναι εύκολο να ξεχαστεί ανοιχτό.", "Without a limit it is easy to leave it running.")
            else tr("Η ένταση σβήνει ομαλά στο τέλος.", "The volume fades out at the end.")
    }

    private var playShown: Boolean? = null

    override fun tick() {
        val on = Player.playing
        if (playShown != on) {
            playShown = on
            ui.style(play, if (on) tr("Διακοπή", "Stop") else tr("Έναρξη", "Play"), if (on) Ui.Kind.DANGER else Ui.Kind.PRIMARY,
                if (on) R.drawable.ic_stop else R.drawable.ic_play)
        }
        state.text = when {
            on -> (if (Player.tooHigh) tr("Δεν αποδίδεται από αυτή την έξοδο", "This output cannot reproduce it")
                else if (Player.spec.risk() > 0) tr("Παίζει, ακόμη κι αν δεν ακούγεται", "Playing, even if you cannot hear it")
                else tr("Παίζει", "Playing")) +
                (Player.remaining?.let { tr(" · απομένουν ${clock(it)}", " · ${clock(it)} left") } ?: "")
            Player.stopping -> tr("Σβήνει ομαλά…", "Fading out…")
            Player.interrupted == "headphones" -> tr("Σταμάτησε, γιατί αποσυνδέθηκαν τα ακουστικά", "Stopped, because the headphones were disconnected")
            Player.interrupted == "focus" -> tr("Σταμάτησε για κλήση ή άλλη εφαρμογή", "Stopped for a call or another app")
            Player.timerFinished -> tr("Ο χρόνος ολοκληρώθηκε", "Time is up")
            else -> tr("Σταματημένο", "Stopped")
        }
        val (text, warn) = if (Player.tooHigh) outOfReach(Player.outputRate) to true else advice(Player.spec, Player.auto)
        if (advice.text.toString() != text) advice.text = text
        advice.setTextColor(if (warn) c.warn else c.muted)
        if (!volume.isPressed) volume.progress = Player.volume
        volumeValue.text = "${Player.volume}% · " + (Player.levelDb?.let(::dbText) ?: tr("σίγαση", "muted"))
        val w = listOfNotNull(
            if (Player.volume > LOUD_VOLUME) tr("Υψηλή στάθμη. Κρατήστε την ακρόαση σύντομη.", "High level. Keep listening short.") else null,
            if (Player.volumeReset) tr("Η ένταση γύρισε στο 20%, γιατί ο προηγούμενος τόνος ίσως δεν ακουγόταν.",
                "The volume went back to 20%, because the previous tone may not have been audible.") else null,
            if (Player.longListening) tr("Ακούτε πάνω από μία ώρα. Κάντε ένα διάλειμμα.",
                "You have been listening for over an hour. Take a break.") else null)
        volumeWarn.text = w.joinToString(" ")
        volumeWarn.visibility = visible(w.isNotEmpty())
        val now = Player.deviceVolume
        val max = Player.deviceMax
        if (!device.isPressed) device.progress = now
        deviceValue.text = tr("$now από $max", "$now of $max")
        // Σε τόνους που ίσως δεν ακούγονται δεν προτείνεται ποτέ αύξηση.
        deviceWarn.text = when {
            Player.spec.risk() > 0 || Player.spec.low() -> ""
            now == 0 -> tr("Το κινητό είναι στο μηδέν: δεν θα ακουστεί τίποτα.", "The phone is at zero: you will hear nothing.")
            now * 2 <= max -> tr("Το κινητό είναι χαμηλά. Αν δεν ακούτε τον ήχο, ανεβάστε το λίγο λίγο.",
                "The phone is set low. If you cannot hear the sound, raise it little by little.")
            else -> ""
        }
        deviceWarn.visibility = visible(deviceWarn.text.isNotEmpty())
        buildTimer()
    }
}

fun visible(on: Boolean) = if (on) View.VISIBLE else View.GONE

// ------------------------------------------------------------------ Κατάλογος
class CataloguePage(act: MainActivity) : Page(act) {
    private var found = emptyList<Entry>()
    private val count = ui.muted()
    private val filters = ui.column(gap = 8)
    private val list = ListView(act)
    override val view: View

    private val adapter = object : BaseAdapter() {
        override fun getCount() = found.size
        override fun getItem(i: Int) = found[i]
        override fun getItemId(i: Int) = i.toLong()
        override fun getView(i: Int, old: View?, parent: ViewGroup): View {
            val e = found[i]
            val row = old as? LinearLayout ?: ui.row(ImageView(act).apply { layoutParams = LinearLayout.LayoutParams(ui.dp(24), ui.dp(24)) },
                ui.weighted(ui.column(ui.label("", 16, bold = true), ui.muted(), HeadphoneNote(act, ui, true), gap = 2), left = 14)).apply {
                setPadding(ui.dp(16), ui.dp(10), ui.dp(16), ui.dp(10))
                minimumHeight = ui.dp(56)
            }
            (row.getChildAt(0) as ImageView).apply {
                setImageResource(KIND_ICON[e.spec?.kind] ?: R.drawable.ic_info)
                setColorFilter(if (e.spec != null) c.accent else c.muted)
            }
            val t = row.getChildAt(1) as LinearLayout
            (t.getChildAt(0) as TextView).text = e.title
            (t.getChildAt(1) as TextView).text = "${e.kindName} · ${e.grade.joinToString(" / ")} ${e.refs}"
            (t.getChildAt(2) as HeadphoneNote).show(e.spec)
            return row
        }
    }

    init {
        val search = EditText(act).apply {
            hint = if (ui.largeText) tr("Αναζήτηση…", "Search…") else tr("Αναζήτηση: 40, ύπνος, Solfeggio…", "Search: 40, sleep, Solfeggio…")
            contentDescription = tr("Αναζήτηση", "Search")
            setText(Nav.search)
            isSingleLine = true
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
            imeOptions = EditorInfo.IME_ACTION_SEARCH
            textSize = 16f
            setTextColor(c.text)
            setHintTextColor(c.muted)
            background = ui.box(c.input, 10, c.line)
            setPadding(ui.dp(14), ui.dp(10), ui.dp(14), ui.dp(10))
            minHeight = ui.dp(48)
            addTextChangedListener(object : TextWatcher {
                override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) = Unit
                override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) = Unit
                override fun afterTextChanged(s: Editable) {
                    Nav.search = s.toString()
                    fill(true)
                    // με ανοιχτό πληκτρολόγιο χωρούν λίγα: δείξε τα αποτελέσματα, όχι τα φίλτρα
                    if (s.isNotEmpty() && found.isNotEmpty()) list.setSelectionFromTop(1, ui.dp(44))
                }
            })
        }
        // Έξω από τη λίστα: μέσα της έχανε την εστίαση σε κάθε γράμμα, γιατί τα αποτελέσματα ξαναφορτώνουν.
        val title = ui.label(tr("Κατάλογος", "Catalogue"), 24, bold = true).apply { ui.heading(this) }
        val top = if (act.resources.configuration.screenHeightDp < 480) ui.row(title, ui.weighted(search, left = 16)) else ui.column(title, search)
        top.setPadding(ui.dp(16), ui.dp(16), ui.dp(16), ui.dp(8))
        top.isFocusableInTouchMode = true        // αλλιώς ανοίγει μόνο του το πληκτρολόγιο
        val head = ui.column(ui.muted(tr("Συχνότητες με δημοσιευμένη έρευνα ή διαδεδομένους ισχυρισμούς. Δεν είναι θεραπευτικές οδηγίες.",
                "Frequencies with published research or widespread claims. These are not therapeutic instructions.")),
            ui.button(tr("Τεκμηρίωση: τι σημαίνουν οι βαθμοί", "Evidence: what the grades mean"), icon = R.drawable.ic_evidence) { act.go(Screen.EVIDENCE) },
            filters, count)
        head.setPadding(ui.dp(16), 0, ui.dp(16), ui.dp(8))
        list.addHeaderView(head, null, true)     // επιλέξιμη, αλλιώς με πληκτρολόγιο η λίστα πηδά στην πρώτη καταχώριση και κρύβει τα φίλτρα
        list.itemsCanFocus = true
        list.adapter = adapter
        list.divider = android.graphics.drawable.ColorDrawable(c.line)
        list.dividerHeight = ui.dp(1)
        list.descendantFocusability = ViewGroup.FOCUS_AFTER_DESCENDANTS
        list.setOnItemClickListener { _, _, i, _ -> if (i > 0) act.go(Screen.ENTRY, found[i - 1].id) }
        val all = ui.column(top)
        all.addView(list, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        view = ui.centered(all, 820)
        buildFilters()
        fill(false)
        list.setSelectionFromTop(Nav.listAt, Nav.listTop)
    }

    private fun buildFilters() {
        filters.removeAllViews()
        fun changed() { buildFilters(); fill(true) }
        val kinds = listOf("" to tr("Όλοι οι τύποι", "All types")) + listOf(PT, BB, MB, AM).map { it to Catalogue.kindName(it) } +
            ("info" to tr("Δεν παίζονται", "Not playable"))
        val bands = listOf(-1 to tr("Όλες οι συχνότητες", "All frequencies")) + Catalogue.bands.mapIndexed { i, (lo, hi) ->
            i to when { i == 0 -> tr("Έως ${hi.toInt()} Hz", "Up to ${hi.toInt()} Hz")
                hi > FREQ_MAX -> tr("Από ${lo.toInt()} Hz", "From ${lo.toInt()} Hz")
                else -> "${lo.toInt()}–${hi.toInt()} Hz" } }
        val grades = listOf("" to tr("Κάθε τεκμηρίωση", "Any evidence")) + Catalogue.grades.map { it.first to tr("Βαθμός ", "Grade ") + it.first }
        val a = ui.select(tr("Τύπος", "Type"), kinds, Nav.kind) { Nav.kind = it; changed() }
        val b = ui.select(tr("Συχνότητες", "Frequencies"), bands, Nav.band) { Nav.band = it; changed() }
        val g = ui.select(tr("Τεκμηρίωση", "Evidence"), grades, Nav.grade) { Nav.grade = it; changed() }
        val used = Catalogue.entries.flatMap { e -> e.uses.map { it.tag } }.distinct().map { it to tr(Catalogue.useNames.getValue(it)) }.sortedBy { Catalogue.plain(it.second) }
        val u = ui.select(tr("Εφαρμογές", "Uses"), listOf("" to tr("Όλες οι εφαρμογές", "All uses")) + used, Nav.use) { Nav.use = it; changed() }
        val cfg = act.resources.configuration
        with(ui) {
            if (cfg.screenWidthDp < 600) filters.add(u)
            if (cfg.screenWidthDp >= 600) {
                filters.add(row(weighted(u), weighted(a, left = 8)))
                filters.add(row(weighted(b), weighted(g, left = 8)))
            }
            else if (ui.largeText) listOf(a, b, g).forEach { filters.add(it) }
            else {
                filters.add(a)
                filters.add(row(weighted(b), weighted(g, left = 8)))
            }
        }
    }

    private fun fill(top: Boolean) {
        found = Catalogue.search(Nav.search, Nav.kind, Nav.grade, Nav.band, Nav.use)
        val all = Catalogue.entries.size
        count.text = if (found.isEmpty()) tr("Καμία καταχώριση δεν ταιριάζει", "No matching entry")
            else tr("${found.size} από $all καταχωρίσεις", "${found.size} of $all entries")
        adapter.notifyDataSetChanged()
        if (top) list.setSelection(0)
    }

    override fun leave() {
        Nav.listAt = list.firstVisiblePosition
        Nav.listTop = list.getChildAt(0)?.top ?: 0
    }
}

class EntryPage(act: MainActivity, private val e: Entry) : Page(act) {
    override val view: View

    init {
        val card = ui.card(ui.muted(e.spec?.let(::describe) ?: tr("Μόνο για ενημέρωση", "For information only")),
            HeadphoneNote(act, ui).apply { show(e.spec) })
        with(ui) {
            if (e.spec != null) card.add(button(tr("Άνοιγμα στην αναπαραγωγή", "Open in the player"), Ui.Kind.PRIMARY, R.drawable.ic_play) {
                Player.load("cat:" + e.id)
                Nav.scroll.remove(Screen.PLAYER)
                act.go(Screen.PLAYER)
            })
            evidence(e).forEach { card.add(it) }
        }
        view = scroll("${e.title} · ${e.kindName}", topBar(Screen.CATALOGUE, tr("Κατάλογος", "Catalogue")), card)
    }
}

// ------------------------------------------------------------------ Οι συχνότητές μου
class MinePage(act: MainActivity) : Page(act) {
    private val box = ui.column(gap = 12)
    override val view: View = scroll(tr("Οι συχνότητές μου", "My frequencies"), box)

    override fun sync() {
        box.removeAllViews()
        val items = Player.userPresets()
        with(ui) {
            if (items.isEmpty()) box.add(card(title(tr("Δεν έχετε αποθηκεύσει συχνότητες", "You have no saved frequencies")),
                muted(tr("Στην «Αναπαραγωγή» επιλέξτε συχνότητα και πατήστε «Αποθήκευση στις συχνότητές μου».",
                    "In the Player, choose a frequency and press “Save to my frequencies”."))))
            for ((name, s) in items) {
                val open = button(tr("Άνοιγμα", "Open"), icon = R.drawable.ic_play) {
                    Player.load("user:$name")
                    act.go(Screen.PLAYER)
                }.apply { contentDescription = tr("Άνοιγμα: $name", "Open: $name") }
                val delete = button(tr("Διαγραφή", "Delete"), Ui.Kind.DANGER) {
                    ask(tr("Να διαγραφεί η ρύθμιση «$name»;", "Delete the setting “$name”?"), tr("Διαγραφή", "Delete")) { if (it) Player.deleteUser(name) }
                }.apply { contentDescription = tr("Διαγραφή: $name", "Delete: $name") }
                box.add(card(title(name), muted("${headline(s)} · ${describe(s)}"),
                    if (largeText) column(open, delete) else row(weighted(open), weighted(delete, left = 10))), 12)
            }
        }
    }
}

// ------------------------------------------------------------------ Εξαγωγή WAV
class ExportPage(act: MainActivity) : Page(act) {
    private val head = ui.title()
    private val desc = ui.muted()
    private val options = ui.column(gap = 12)
    private val limit = ui.label("", 14, c.warn)
    private val size = ui.muted()
    private val save = ui.button(tr("Αποθήκευση αρχείου…", "Save file…"), Ui.Kind.PRIMARY, R.drawable.ic_download) { act.export() }
    private val cancel = ui.button(tr("Ακύρωση", "Cancel"), Ui.Kind.DANGER) { Exporter.cancel() }
    private val bar = ProgressBar(act, null, android.R.attr.progressBarStyleHorizontal).apply {
        max = 1000
        progressTintList = android.content.res.ColorStateList.valueOf(c.accent)
    }
    private val result = ui.label()
    override val view: View = scroll(tr("Εξαγωγή WAV", "WAV export"),
        ui.card(ui.muted(tr("Τρέχουσα ρύθμιση", "Current setting")), head, desc), ui.card(options, limit, size), save, bar, cancel, result,
        ui.muted(tr("Κρατήστε την εφαρμογή ανοιχτή μέχρι να τελειώσει η εξαγωγή.", "Keep the app open until the export has finished.")),
        ui.muted(tr("Για διωτικά διακροτήματα κρατήστε το αρχείο στερεοφωνικό. Συμπίεση ή μετατροπή σε μονοφωνικό καταστρέφει τη διαφορά των καναλιών.",
            "For binaural beats keep the file in stereo. Compression or conversion to mono destroys the difference between channels.")))

    private fun build() {
        options.removeAllViews()
        fun <T> row(name: String, help: String, list: List<Pair<T, String>>, now: T, pick: (T) -> Unit) = with(ui) {
            options.add(column(label(name), muted(help), select(name, list, now) { pick(it); sync() }, gap = 4), 14)
        }
        row(tr("Διάρκεια", "Duration"), tr("Με ομαλή έναρξη και λήξη.", "With a smooth start and end."),
            listOf(1, 2, 3, 5, 10, 15, 20, 30, 45, 60).map { it to tr("$it λεπτά", "$it min") }, Nav.exportMinutes) { Nav.exportMinutes = it }
        row(tr("Μέγιστη στάθμη αρχείου", "Peak level of the file"),
            tr("Δεν εξαρτάται από την ένταση της αναπαραγωγής. Χαμηλώστε τη συσκευή σας πριν το ανοίξετε αλλού.",
                "Independent of the playback volume. Turn your device down before opening it elsewhere."),
            listOf(-24, -18, -12).map { it to dbText(it.toDouble()) }, Nav.exportLevel) { Nav.exportLevel = it }
        row(tr("Ανάλυση", "Resolution"), tr("48 kHz, στερεοφωνικό.", "48 kHz, stereo."), listOf(24 to "24 bit", 16 to "16 bit"), Nav.exportBits) { Nav.exportBits = it }
    }

    override fun sync() {
        val s = Player.spec
        head.text = headline(s)
        desc.text = describe(s)
        build()
        val mb = (Nav.exportMinutes * 60.0 * SAMPLE_RATE * 2 * Nav.exportBits / 8 / 1e6).roundToInt()
        size.text = tr("Περίπου $mb MB", "About $mb MB")
        limit.visibility = visible(s.ceiling() < 0)
        limit.text = tr("Σε αυτή τη συχνότητα η στάθμη δεν ξεπερνά τα ${dbText(s.ceiling())}. Μην ανεβάσετε την ένταση για να την ακούσετε.",
            "At this frequency the level does not exceed ${dbText(s.ceiling())}. Do not raise the volume to hear it.")
        tick()
    }

    override fun tick() {
        val busy = Exporter.running
        save.isEnabled = !busy
        save.alpha = if (busy) 0.5f else 1f
        bar.visibility = visible(busy)
        cancel.visibility = visible(busy)
        bar.progress = (Exporter.progress * 1000).toInt()
        val (kind, detail) = Exporter.result
        result.visibility = visible(kind.isNotEmpty() && !busy)
        result.setTextColor(if (kind == "error") c.warn else c.text)
        result.text = when (kind) {
            "ok" -> tr("Αποθηκεύτηκε: ", "Saved: ") + detail
            "cancelled" -> tr("Η εξαγωγή ακυρώθηκε. Δεν έμεινε αρχείο.", "The export was cancelled. No file was left.")
            "error" -> tr("Η εξαγωγή απέτυχε: ", "The export failed: ") + detail
            else -> ""
        }
    }
}

// ------------------------------------------------------------------ Ρυθμίσεις
class SettingsPage(act: MainActivity) : Page(act) {
    override val view: View

    init {
        fun set(key: String, value: String) {
            Player.prefs.edit().putString(key, value).apply()
            I18n.lang = Player.prefs.getString("language", I18n.lang)!!
            act.recreate()
        }
        val look = ui.card(
            ui.label(tr("Γλώσσα", "Language")), ui.muted(tr("Αλλάζει αμέσως, χωρίς να διακόπτεται ο ήχος.", "Changes immediately, without interrupting the sound.")),
            ui.select(tr("Γλώσσα", "Language"), listOf("el" to "Ελληνικά", "en" to "English"), I18n.lang) { set("language", it) }, ui.sep(),
            ui.label(tr("Θέμα", "Theme")),
            ui.select(tr("Θέμα", "Theme"), listOf("dark" to tr("Σκούρο", "Dark"), "light" to tr("Φωτεινό", "Light")), if (ui.dark) "dark" else "light") { set("theme", it) })
        val levels = LinearLayout(act)
        fun ceiling() {
            levels.removeAllViews()
            levels.addView(ui.select(tr("Όριο εξόδου", "Output limit"), CEILINGS.map { it to dbText(it.toDouble()) }, Player.ceiling) { db ->
                if (db > -12 && Player.ceiling <= -12) ui.ask(
                    tr("Με όριο −6 dBFS ο ήχος μπορεί να γίνει διπλάσιος σε πλάτος. Χαμηλώστε πρώτα την ένταση της συσκευής σας.",
                        "With a −6 dBFS limit the sound can reach twice the amplitude. Turn down your device first."),
                    tr("Αλλαγή ορίου", "Change limit")) { if (it) { Player.setCeiling(db); ceiling() } }
                else { Player.setCeiling(db); ceiling() }
            }, LinearLayout.LayoutParams(MATCH_PARENT, WRAP_CONTENT))
        }
        ceiling()
        val sound = ui.card(ui.label(tr("Όριο εξόδου", "Output limit")),
            ui.muted(tr("Η πραγματική στάθμη στο 100% της έντασης. Τα −12 dBFS είναι συντηρητική επιλογή.",
                "The actual level at 100% volume. −12 dBFS is a conservative choice.")), levels, ui.sep(),
            ui.muted(tr("Η ένταση ξεκινά πάντα από χαμηλά και δεν αποθηκεύεται, για την προστασία της ακοής.",
                "The volume always starts low and is not saved, to protect your hearing.")),
            ui.muted(tr("Την έξοδο, ηχείο ή ακουστικά, την επιλέγει το Android.", "Android chooses the output, speaker or headphones.")))
        view = scroll(tr("Ρυθμίσεις", "Settings"), ui.title(tr("Εμφάνιση", "Appearance")), look, ui.title(tr("Ήχος", "Sound")), sound,
            ui.title(tr("Δεδομένα", "Data")),
            ui.card(ui.label(tr("Οι ρυθμίσεις και οι συχνότητές σας μένουν μόνο σε αυτή τη συσκευή. Σβήνονται αν απεγκαταστήσετε την εφαρμογή.",
                "Your settings and frequencies stay only on this device. They are deleted if you uninstall the app."))),
            ui.button(tr("Τεκμηρίωση", "Evidence"), icon = R.drawable.ic_evidence) { act.go(Screen.EVIDENCE) },
            ui.button(tr("Ασφάλεια και πληροφορίες", "Safety and information"), icon = R.drawable.ic_ear) { act.go(Screen.INFO) })
    }
}

// ------------------------------------------------------------------ Τεκμηρίωση
class EvidencePage(act: MainActivity) : Page(act) {
    override val view: View

    init {
        fun refs(l: List<Int>) = l.joinToString(" ") { "[$it]" }
        fun part(title: String, text: String) = arrayOf<View>(ui.muted(title), ui.label(text))
        val intro = ui.card(ui.title(tr("Τι σημαίνουν οι βαθμοί", "What the grades mean")),
            *Catalogue.evidenceIntro.map { ui.label("•  " + tr(it)) }.toTypedArray())
        val links = HashMap<String, View>()
        val cards = Catalogue.gradeInfo.associate { g ->
            val found = Catalogue.entries.filter { g.code in it.grade }
            val playable = found.count { it.spec != null }
            val open = ui.button(tr("Στον κατάλογο: ${found.size} καταχωρίσεις", "In the catalogue: ${found.size} entries"), icon = R.drawable.ic_list) {
                Nav.search = ""; Nav.kind = ""; Nav.use = ""; Nav.band = -1; Nav.grade = g.code
                Nav.listAt = 0
                Nav.listTop = 0
                act.go(Screen.CATALOGUE)
            }
            links[g.code] = open
            g.code to ui.card(ui.title("${g.code}  ·  ${tr(g.title)}"),
                ui.label(tr(Catalogue.grades.first { it.first == g.code }.second)),
                *part(tr("Τι δεν σημαίνει", "What it does not mean"), tr(g.not)),
                *part(tr("Παράδειγμα", "Example"), example(g.entry, g.example)), *g.sources.map { source(it) }.toTypedArray(),
                open, ui.muted(tr("Οι $playable από αυτές παίζονται.", "$playable of them can be played.")))
        }
        val mixed = ui.card(ui.title(tr("Περισσότεροι βαθμοί μαζί", "More than one grade")), ui.label(tr(Catalogue.combinedIntro)),
            *Catalogue.combined.flatMap { (id, text, src) ->
                part(Catalogue.byId.getValue(id).grade.joinToString(" / "), example(id, text) + " " + refs(src)).toList() }.toTypedArray())
        val uses = ui.card(ui.title(tr("Οι ενδείξεις στο πεδίο «Εφαρμογές»", "The labels in the “Uses” field")),
            *Catalogue.usesInfo.flatMap { (a, b) -> part(tr(a), tr(b)).toList() }.toTypedArray())
        val s = scroll(tr("Τεκμηρίωση", "Evidence"), backBar(), intro, *cards.values.toTypedArray(), mixed, uses)
        view = s
        val target = cards[Nav.explain]
        val link = links[Nav.explain]
        Nav.explain = ""
        // Ο βαθμός έρχεται στην κορυφή. Ο αναγνώστης οθόνης πάει στον τίτλο του και το πληκτρολόγιο στον σύνδεσμό του.
        if (target != null) s.post {
            link?.requestFocus()
            val r = android.graphics.Rect()
            target.getDrawingRect(r)
            s.offsetDescendantRectToMyCoords(target, r)
            s.scrollTo(0, (r.top - ui.dp(8)).coerceAtLeast(0))
            target.getChildAt(0).performAccessibilityAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_ACCESSIBILITY_FOCUS, null)
        }
    }

    private fun backBar() = topBar(Nav.evidenceFrom, when (Nav.evidenceFrom) {
        Screen.PLAYER -> tr("Αναπαραγωγή", "Player")
        Screen.SETTINGS -> tr("Ρυθμίσεις", "Settings")
        Screen.ENTRY -> tr("Πίσω στην καταχώριση", "Back to the entry")
        Screen.MINE -> tr("Οι συχνότητές μου", "My frequencies")
        Screen.EXPORT -> tr("Εξαγωγή WAV", "WAV export")
        else -> tr("Κατάλογος", "Catalogue")
    })
}

// ------------------------------------------------------------------ Ασφάλεια και πληροφορίες
class InfoPage(act: MainActivity) : Page(act) {
    override val view: View

    init {
        fun terms(items: List<Pair<String, String>>) = items.map { (k, t) -> ui.column(ui.label(k, bold = true), ui.muted(t), gap = 2) }.toTypedArray()
        val safe = ui.card(ui.title(tr("Ασφαλής ακρόαση", "Safe listening")), *Catalogue.safety.map { ui.label("•  " + tr(it)) }.toTypedArray(), source(30))
        val phone = ui.card(ui.title(tr("Για σωστό ήχο στο κινητό", "For correct sound on a phone")), *listOf(
            tr("Τα διωτικά διακροτήματα χρειάζονται στερεοφωνικά ακουστικά, με το L στο αριστερό αυτί.",
                "Binaural beats need stereo headphones, with L on the left ear."),
            tr("Κλείστε τον ισοσταθμιστή, το Dolby και τα εφέ χώρου. Αλλάζουν τους τόνους.",
                "Turn off the equaliser, Dolby and spatial effects. They change the tones."),
            tr("Κλείστε τον μονοφωνικό ήχο στις ρυθμίσεις προσβασιμότητας του Android. Ενώνει τα δύο αυτιά.",
                "Turn off mono audio in the Android accessibility settings. It merges the two ears."),
            tr("Το ηχείο του κινητού δεν αποδίδει χαμηλούς τόνους. Προτιμήστε ακουστικά.",
                "The phone speaker does not reproduce low tones. Prefer headphones."),
            tr("Τα ασύρματα ακουστικά συμπιέζουν τον ήχο και συχνά κόβουν τους πολύ υψηλούς τόνους. Τα ενσύρματα είναι ακριβέστερα.",
                "Wireless headphones compress the sound and often cut very high tones. Wired ones are more accurate.")).map { ui.label("•  $it") }.toTypedArray())
        val kinds = ui.card(ui.title(tr("Τύποι ήχου", "Sound types")), *terms(KINDS.map { Catalogue.kindName(it) to Catalogue.kindHelp(it) }))
        val studies = ui.card(ui.title(tr("Όροι των μελετών", "Terms used in the studies")), *terms(listOf(
            "EEG" to tr("Ηλεκτροεγκεφαλογράφημα: καταγραφή των ηλεκτρικών ταλαντώσεων του εγκεφάλου.",
                "Electroencephalogram: a recording of the brain's electrical oscillations."),
            "ASSR" to tr("Μετρήσιμη απόκριση του εγκεφάλου σε ήχο που επαναλαμβάνεται ή πάλλεται.",
                "Measurable brain response to a repeating or pulsating sound."),
            "ABR" to tr("Απόκριση του εγκεφαλικού στελέχους σε σύντομους ήχους. Χρησιμοποιείται σε εξετάσεις ακοής.",
                "Response of the brainstem to short sounds. It is used in hearing tests."),
            "EHFA" to tr("Εξέταση ακοής πάνω από το σύνηθες όριο των 8 kHz.", "Hearing test above the usual limit of 8 kHz."),
            "fMRI" to tr("Απεικόνιση μεταβολών που σχετίζονται με τη δραστηριότητα του εγκεφάλου. Δεν είναι θεραπεία.",
                "Imaging of changes related to brain activity. It is not a therapy."))))
        val sources = ui.card(ui.title(tr("Πηγές", "Sources")), ui.muted(tr(Catalogue.sourcesNote)), *Catalogue.sources.keys.map { source(it) }.toTypedArray(), gap = 4)
        val version = act.packageManager.getPackageInfo(act.packageName, 0).versionName
        val about = ui.card(ui.row(ImageView(act).apply { setImageResource(R.drawable.ic_app) }, ui.weighted(ui.title("Tonos $version"), left = 12)),
            ui.muted(tr("Ελεύθερο λογισμικό με άδεια GPL-2.0, χωρίς καμία εγγύηση. Η εμφάνιση βασίζεται στο Linux Defender. Δεν συνδέεται στο διαδίκτυο.",
                "Free software under the GPL-2.0 licence, with no warranty. The look is based on Linux Defender. It does not connect to the internet.")))
        view = scroll(tr("Ασφάλεια και πληροφορίες", "Safety and information"), topBar(Screen.SETTINGS, tr("Ρυθμίσεις", "Settings")),
            safe, phone, kinds, studies, sources, about)
    }
}
