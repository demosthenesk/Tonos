package io.github.demosthenesk.tonos

import android.app.Activity
import android.app.AlertDialog
import android.content.Context
import android.content.res.ColorStateList
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.os.Build
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.ViewGroup.LayoutParams.MATCH_PARENT
import android.view.ViewGroup.LayoutParams.WRAP_CONTENT
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.TextView
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

/** Χρώματα του tonos/ui/style.py. */
class Colors(dark: Boolean) {
    val bg = c(if (dark) 0x14171c else 0xf3f5f8)
    val side = c(if (dark) 0x0e1014 else 0xffffff)
    val card = c(if (dark) 0x1c2027 else 0xffffff)
    val card2 = c(if (dark) 0x232832 else 0xf6f8fb)
    val line = c(if (dark) 0x2b313b else 0xe1e6ec)
    val text = c(if (dark) 0xe6eaef else 0x16202b)
    val muted = c(if (dark) 0x8d97a3 else 0x5f6b78)
    val accent = c(if (dark) 0x2fd38a else 0x16a56b)
    val accentText = c(if (dark) 0x062016 else 0xffffff)
    val blue = c(if (dark) 0x4c9dff else 0x1f6fe0)
    val warn = c(if (dark) 0xffc24b else 0x9a5e00)      // σκουρότερο από του υπολογιστή: μικρά γράμματα σε λευκό
    val risk = c(if (dark) 0xff6a6a else 0xd42e37)
    val sel = c(if (dark) 0x1f3a2e else 0xdff4ea)
    val input = c(if (dark) 0x11141a else 0xffffff)

    private fun c(rgb: Int) = rgb or (0xFF shl 24)
}

/** Μικρά εργαλεία για οθόνες χωρίς εξωτερικές βιβλιοθήκες. */
class Ui(val host: Activity, val dark: Boolean) {
    val c = Colors(dark)
    private val density = host.resources.displayMetrics.density
    fun dp(v: Number) = (v.toFloat() * density + 0.5f).toInt()

    fun box(color: Int, radius: Int = 10, stroke: Int? = null) = GradientDrawable().apply {
        setColor(color)
        cornerRadius = dp(radius).toFloat()
        if (stroke != null) setStroke(dp(1), stroke)
    }

    fun label(text: CharSequence = "", size: Int = 15, color: Int = c.text, bold: Boolean = false): TextView = Label(host).apply {
        textSize = size.toFloat()
        this.text = text
        setTextColor(color)
        if (bold) typeface = Typeface.create("sans-serif-medium", Typeface.BOLD)
        setLineSpacing(0f, 1.12f)
    }

    val largeText = host.resources.configuration.fontScale > 1.3f

    fun muted(text: CharSequence = "") = label(text, 14, c.muted)
    fun title(text: CharSequence = "") = label(text, 18, bold = true).apply { heading(this) }

    fun heading(v: View) { if (Build.VERSION.SDK_INT >= 28) v.isAccessibilityHeading = true }

    fun column(vararg views: View, gap: Int = 8) = LinearLayout(host).apply {
        orientation = LinearLayout.VERTICAL
        for (v in views) add(v, gap)
    }

    fun row(vararg views: View) = LinearLayout(host).apply {
        gravity = Gravity.CENTER_VERTICAL
        for (v in views) addView(v)
    }

    fun LinearLayout.add(v: View, gap: Int = 8, width: Int = MATCH_PARENT) =
        addView(v, LinearLayout.LayoutParams(width, WRAP_CONTENT).apply { if (childCount > 0) topMargin = dp(gap) })

    fun weighted(v: View, weight: Float = 1f, left: Int = 0) = v.apply {
        layoutParams = LinearLayout.LayoutParams(0, WRAP_CONTENT, weight).apply { leftMargin = dp(left) }
    }

    fun card(vararg views: View, gap: Int = 10) = column(*views, gap = gap).apply {
        background = box(c.card, 14, c.line)
        setPadding(dp(16), dp(16), dp(16), dp(16))
    }

    /** Στο κέντρο, με πλάτος έως max dp, ώστε οι γραμμές να διαβάζονται σε μεγάλες οθόνες. */
    fun centered(v: View, max: Int): ViewGroup = object : FrameLayout(host) {
        override fun onMeasure(w: Int, h: Int) {
            val room = MeasureSpec.getSize(w)
            val side = maxOf(0, (room - dp(max)) / 2)
            if (paddingLeft != side) setPadding(side, 0, side, 0)
            super.onMeasure(w, h)
        }
    }.apply { addView(v) }

    fun sep() = View(host).apply {
        setBackgroundColor(c.line)
        layoutParams = LinearLayout.LayoutParams(MATCH_PARENT, dp(1))
        minimumHeight = dp(1)
    }

    enum class Kind { NORMAL, PRIMARY, DANGER }

    fun button(text: String, kind: Kind = Kind.NORMAL, icon: Int = 0, click: () -> Unit) = Button(host).apply {
        isAllCaps = false
        stateListAnimator = null
        textSize = 15f
        minHeight = dp(48)
        minimumHeight = dp(48)
        minWidth = dp(48)
        minimumWidth = dp(48)
        typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
        setPadding(dp(16), dp(8), dp(16), dp(8))
        style(this, text, kind, icon)
        setOnClickListener { click() }
    }

    fun style(b: Button, text: String, kind: Kind, icon: Int) {
        val fg = when (kind) { Kind.PRIMARY -> c.accentText; Kind.DANGER -> c.risk; else -> c.text }
        b.text = text
        b.setTextColor(fg)
        val shape = when (kind) {
            Kind.PRIMARY -> box(c.accent)
            Kind.DANGER -> box(c.card, 10, c.risk)
            else -> box(c.card2, 10, c.line)
        }
        b.background = RippleDrawable(ColorStateList.valueOf(fg and 0x33FFFFFF), shape, box(-1))
        if (icon != 0) {
            val d = host.getDrawable(icon)!!.mutate().apply { setTint(fg); setBounds(0, 0, dp(20), dp(20)) }
            b.setCompoundDrawablesRelative(d, null, null, null)
            b.compoundDrawablePadding = dp(8)
        } else b.setCompoundDrawablesRelative(null, null, null, null)
    }

    /** Πεδίο που ανοίγει λίστα επιλογών. */
    fun <T> select(name: String, options: List<Pair<T, String>>, current: T, pick: (T) -> Unit): Button {
        val now = options.firstOrNull { it.first == current }?.second ?: options[0].second
        return button(now) {
            AlertDialog.Builder(host).setTitle(name)
                .setSingleChoiceItems(options.map { it.second }.toTypedArray(), options.indexOfFirst { it.first == current }) { d, i ->
                    d.dismiss()
                    pick(options[i].first)
                }.setNegativeButton(tr("Άκυρο", "Cancel"), null).show()
        }.apply {
            contentDescription = "$name: $now"
            gravity = Gravity.CENTER_VERTICAL or Gravity.START
            background = RippleDrawable(ColorStateList.valueOf(c.text and 0x33FFFFFF), box(c.input, 10, c.line), box(-1))
            val d = host.getDrawable(R.drawable.ic_down)!!.mutate().apply { setTint(c.muted); setBounds(0, 0, dp(18), dp(18)) }
            setCompoundDrawablesRelative(null, null, d, null)
        }
    }

    fun slider(name: String, lo: Int, hi: Int, value: Int, change: (Int) -> Unit) = SeekBar(host).apply {
        max = hi - lo
        progress = value - lo
        contentDescription = name
        minimumHeight = dp(48)
        progressTintList = ColorStateList.valueOf(c.accent)
        thumbTintList = ColorStateList.valueOf(c.accent)
        progressBackgroundTintList = ColorStateList.valueOf(c.muted)
        setPadding(dp(14), dp(12), dp(14), dp(12))
        setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(s: SeekBar, p: Int, user: Boolean) { if (user) change(p + lo) }
            override fun onStartTrackingTouch(s: SeekBar) = Unit
            override fun onStopTrackingTouch(s: SeekBar) = Unit
        })
    }

    fun ask(text: String, yes: String, no: String = tr("Άκυρο", "Cancel"), answer: (Boolean) -> Unit): AlertDialog =
        AlertDialog.Builder(host).setMessage(text).setPositiveButton(yes) { _, _ -> answer(true) }
            .setNegativeButton(no) { _, _ -> answer(false) }.setOnCancelListener { answer(false) }.show()

    fun tell(text: String) { AlertDialog.Builder(host).setMessage(text).setPositiveButton(tr("Εντάξει", "OK"), null).show() }
}

/** Σχηματική κυματομορφή της ρύθμισης: τι φτάνει στο αριστερό και τι στο δεξί αυτί. */
class Scope(ctx: Context, private val ui: Ui) : View(ctx) {
    var spec: Spec? = null
        set(v) { if (field != v) { field = v; invalidate() } }
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND }

    init { importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO }

    private fun signals(n: Int): List<DoubleArray> {
        val s = spec!!
        fun make(f: (Double) -> Double) = DoubleArray(n) { f(it / (n - 1.0)) }
        fun wave(cycles: Int, t: Double) = sin(2 * PI * cycles * t)
        return when (s.kind) {
            PT -> listOf(make { wave(4, it) })
            AM -> listOf(make { wave(36, it) * (1 - s.depth * (0.5 + 0.5 * cos(4 * PI * it))) })
            MB -> listOf(make { 0.5 * (wave(36, it) + wave(38, it)) })
            BB -> listOf(make { wave(9, it) }, make { wave(10, it) })
            else -> {
                val r = java.util.Random(4)
                var low = 0.0
                val x = DoubleArray(n / 4 + 1) { r.nextGaussian().let { g -> if (s.kind == PN) { low = 0.85 * low + 0.4 * g; low } else g } }
                val peak = x.maxOf { abs(it) }
                listOf(DoubleArray(n) { x[it / 4] / peak })
            }
        }
    }

    override fun onDraw(canvas: Canvas) {
        if (spec == null || width < 8) return
        val sig = signals(width)
        val rh = height.toFloat() / sig.size
        for ((i, x) in sig.withIndex()) {
            val mid = rh * (i + 0.5f)
            paint.color = ui.c.line
            paint.strokeWidth = ui.dp(1).toFloat()
            canvas.drawLine(0f, mid, width.toFloat(), mid, paint)
            paint.color = if (i == 0) ui.c.accent else ui.c.blue
            paint.strokeWidth = ui.dp(2).toFloat()
            val p = Path()
            for ((k, v) in x.withIndex()) {
                val y = mid - (v * (rh / 2 - ui.dp(3))).toFloat()
                if (k == 0) p.moveTo(0f, y) else p.lineTo(k.toFloat(), y)
            }
            canvas.drawPath(p, paint)
        }
    }
}

fun ViewGroup.LayoutParams.margins(l: Int, t: Int, r: Int, b: Int) = apply { (this as ViewGroup.MarginLayoutParams).setMargins(l, t, r, b) }

/** Ο τόνος του αρχικού «Έ», «Ή» ή «Ό» προεξέχει αριστερά από το γράμμα και η TextView τον κόβει: η γραμμή αρχίζει λίγο πιο μέσα. */
@android.annotation.SuppressLint("AppCompatCustomView", "ViewConstructor")
class Label(context: android.content.Context) : TextView(context) {
    override fun setText(text: CharSequence?, type: BufferType?) {
        if (text.isNullOrEmpty() || text[0] !in "ΆΈΉΊΌΎΏ") return super.setText(text, type)
        val t = android.text.SpannableString(text)
        t.setSpan(android.text.style.LeadingMarginSpan.Standard((textSize * 0.14f).toInt() + 1, 0), 0, t.length, 0)
        super.setText(t, BufferType.SPANNABLE)
    }
}
