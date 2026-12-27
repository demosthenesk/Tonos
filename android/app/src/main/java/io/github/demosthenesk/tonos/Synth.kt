package io.github.demosthenesk.tonos

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

private const val PARAM_GLIDE = 0.08
private const val TIMER_FADE = 5.0
private const val TWO_PI = 2 * PI

fun dbToAmp(db: Double) = 10.0.pow(db / 20)

/** Τετραγωνική καμπύλη: λεπτότερος έλεγχος στις χαμηλές στάθμες. */
fun volumeToAmp(percent: Int, ceilingDb: Double): Double {
    val v = min(100, max(0, percent)) / 100.0
    return dbToAmp(ceilingDb) * v * v
}

/** Διάνυσμα παραμέτρων που πηγαίνει στον στόχο του με καμπύλη smoothstep. */
private class Glide(value: DoubleArray, n: Double) {
    private val n = max(1, n.toInt())
    private var pos = this.n
    private var start = value.copyOf()
    var target = value.copyOf()
        private set
    private val delta = DoubleArray(value.size)

    private fun shape(p: Int): Double {
        val s = p.toDouble() / n
        return s * s * (3 - 2 * s)
    }

    fun to(t: DoubleArray) {
        if (t.contentEquals(target)) return
        val k = shape(pos)
        start = DoubleArray(t.size) { start[it] + (target[it] - start[it]) * k }
        target = t.copyOf()
        for (i in t.indices) delta[i] = target[i] - start[i]
        pos = 0
    }

    fun jump(t: DoubleArray) {
        start = t.copyOf()
        target = t.copyOf()
        pos = n
    }

    /** Οι τιμές του επόμενου δείγματος. */
    fun next(out: DoubleArray) {
        if (pos >= n) {
            target.copyInto(out)
            return
        }
        pos++
        val k = shape(pos)
        for (i in out.indices) out[i] = start[i] + delta[i] * k
    }

    /** Κάποιο βάρος είναι ή θα γίνει μη μηδενικό. */
    fun uses(i: Int) = target[i] != 0.0 || (pos < n && start[i] != 0.0)
}

/** Ροζ θόρυβος, ισχύς 1/f από τα 20 Hz, φτιαγμένος στο πεδίο της συχνότητας: ο πίνακας ενώνεται στα άκρα του χωρίς ραφή. */
object Pink {
    private const val BITS = 20
    private val cache = HashMap<Int, FloatArray>()

    @Synchronized
    fun table(sr: Int): FloatArray = cache.getOrPut(sr) { build(sr) }

    fun ready(sr: Int): FloatArray? = synchronized(cache) { cache[sr] }

    private fun build(sr: Int): FloatArray {
        val n = 1 shl BITS
        val rng = java.util.Random(20261226)
        val re = DoubleArray(n)
        val im = DoubleArray(n)
        val first = (20.0 * n / sr).toInt() + 1
        for (k in first until n / 2) {
            val m = 1 / sqrt(k.toDouble())
            val p = TWO_PI * rng.nextDouble()
            re[k] = m * cos(p)
            im[k] = m * sin(p)
            re[n - k] = re[k]
            im[n - k] = -im[k]
        }
        fft(re, im)
        var peak = 0.0
        for (x in re) peak = max(peak, abs(x))
        val out = FloatArray(n) { (re[it] / peak).toFloat() }
        synchronized(cache) { cache[sr] = out }
        return out
    }

    /** Επιτόπιος μετασχηματισμός Fourier, μήκος δύναμη του 2. */
    fun fft(re: DoubleArray, im: DoubleArray) {
        val n = re.size
        var j = 0
        for (i in 1 until n) {
            var bit = n shr 1
            while (j and bit != 0) {
                j = j xor bit
                bit = bit shr 1
            }
            j = j xor bit
            if (i < j) {
                re[i] = re[j].also { re[j] = re[i] }
                im[i] = im[j].also { im[j] = im[i] }
            }
        }
        val half = n / 2
        val c = DoubleArray(half) { cos(TWO_PI * it / n) }
        val s = DoubleArray(half) { -sin(TWO_PI * it / n) }
        var len = 2
        while (len <= n) {
            val h = len / 2
            val step = n / len
            for (i in 0 until n step len) for (k in 0 until h) {
                val wr = c[k * step]
                val wi = s[k * step]
                val a = i + k
                val b = a + h
                val xr = re[b] * wr - im[b] * wi
                val xi = re[b] * wi + im[b] * wr
                re[b] = re[a] - xr
                im[b] = im[a] - xi
                re[a] += xr
                im[a] += xi
            }
            len *= 2
        }
    }
}

/**
 * Ίδια μαθηματικά με την κλάση Synth του tonos/synth.py. Η render() καλείται από ένα μόνο νήμα· οι υπόλοιπες μέθοδοι
 * από οποιοδήποτε.
 */
class Synth(spec: Spec, amplitude: Double, val sr: Int, private val fadeIn: Double = 1.5, private val fadeOut: Double = 1.0) {
    @Volatile private var spec = spec.clean()
    @Volatile private var amp = amplitude
    @Volatile var gate = false
        private set
    @Volatile private var env = 0.0
    @Volatile private var outFade = fadeOut
    @Volatile private var timerRequest: DoubleArray? = null
    @Volatile private var remainingSamples = -1L
    @Volatile var timerFinished = false
        private set

    private var applied = this.spec
    private var appliedPink: FloatArray? = Pink.ready(sr)
    private val g = PARAM_GLIDE * sr
    private val freqs = Glide(freqVector(this.spec, null), g)
    private val weights = Glide(weightVector(this.spec), g)
    private val depth = Glide(doubleArrayOf(this.spec.depth), g)
    private val volume = Glide(doubleArrayOf(amp), g)
    private val phase = DoubleArray(3)
    private var noiseState = System.nanoTime() or 1L
    private var pinkPos = 0
    private val f = DoubleArray(3)
    private val w = DoubleArray(6)
    private val d = DoubleArray(1)
    private val v = DoubleArray(1)
    private val sum = DoubleArray(3)

    private fun fits(s: Spec) = s.highest() < 0.499 * sr

    /** Η έξοδος δεν μπορεί να αποδώσει τον τόνο: μένει σιωπηλός αντί να ακουστεί λάθος. */
    val tooHigh get() = !fits(spec)

    private fun freqVector(s: Spec, current: DoubleArray?): DoubleArray {
        if (!fits(s)) return current ?: doubleArrayOf(0.0, 0.0, 0.0)
        val (low, high) = s.tones()
        return doubleArrayOf(low, high, s.freq)
    }

    private fun weightVector(s: Spec): DoubleArray {
        val x = s.weights()
        if (!fits(s)) for (i in 0..3) x[i] = 0.0
        if (Pink.ready(sr) == null) x[5] = 0.0      // ο πίνακας ετοιμάζεται ακόμη: ο θόρυβος μπαίνει ομαλά μόλις υπάρξει
        return x
    }

    fun setSpec(s: Spec) { spec = s.clean() }
    fun setAmplitude(a: Double) { amp = min(1.0, max(0.0, a)) }

    /** Διάρκεια από τώρα μέχρι την πλήρη σιωπή, ή null για συνεχή αναπαραγωγή. */
    fun setTimer(seconds: Double?) { timerRequest = doubleArrayOf(seconds ?: -1.0) }

    fun start() {
        timerFinished = false
        gate = true
    }

    fun stop(fade: Double = fadeOut) {
        outFade = fade
        gate = false
    }

    val idle get() = !gate && env <= 0
    val remaining: Double? get() = remainingSamples.let { if (it < 0) null else it.toDouble() / sr }

    /** Γράφει n στερεοφωνικά δείγματα στο out, εναλλάξ αριστερό και δεξί. */
    fun render(out: FloatArray, n: Int) {
        timerRequest?.let {
            timerRequest = null
            remainingSamples = if (it[0] <= 0) -1 else (it[0] * sr).toLong()
        }
        val s = spec
        val pink = Pink.ready(sr)
        if (idle) {
            applied = s
            appliedPink = pink
            freqs.jump(freqVector(s, freqs.target))
            weights.jump(weightVector(s))
            depth.jump(doubleArrayOf(s.depth))
            volume.jump(doubleArrayOf(amp))
            phase.fill(0.0)
            out.fill(0f, 0, 2 * n)
            return
        }
        if (s !== applied || pink !== appliedPink) {
            applied = s
            appliedPink = pink
            freqs.to(freqVector(s, freqs.target))
            weights.to(weightVector(s))
            depth.to(doubleArrayOf(s.depth))
        }
        volume.to(doubleArrayOf(amp))

        val tones = (0..3).any(weights::uses)
        val white = weights.uses(4)
        val usePink = weights.uses(5) && pink != null
        val k = TWO_PI / sr
        sum.fill(0.0)
        prepareEnvelope(n)
        for (i in 0 until n) {
            freqs.next(f)
            weights.next(w)
            depth.next(d)
            volume.next(v)
            for (j in 0..2) sum[j] += f[j]
            var left = 0.0
            var right = 0.0
            if (tones) {
                val low = sin(phase[0] + sum[0] * k)
                val high = if (w[1] != 0.0 || w[2] != 0.0) sin(phase[1] + sum[1] * k) else 0.0
                var both = w[0] * low + w[2] * 0.5 * (low + high)
                if (w[3] != 0.0) both += w[3] * low * (1 - d[0] * (0.5 + 0.5 * cos(phase[2] + sum[2] * k)))
                left = both + w[1] * low
                right = both + w[1] * high
            }
            if (white) (w[4] * uniform()).let { left += it; right += it }
            if (usePink) {
                (w[5] * pink!![pinkPos]).let { left += it; right += it }
                pinkPos = (pinkPos + 1) % pink.size
            }
            val a = v[0] * envelope()
            out[2 * i] = (left * a).toFloat()
            out[2 * i + 1] = (right * a).toFloat()
        }
        for (j in 0..2) phase[j] = (phase[j] + sum[j] * k) % TWO_PI
    }

    private fun uniform(): Double {                 // xorshift64*, στο [-1, 1)
        noiseState = noiseState xor (noiseState ushr 12)
        noiseState = noiseState xor (noiseState shl 25)
        noiseState = noiseState xor (noiseState ushr 27)
        return ((noiseState * 2685821657736338717L) ushr 11) * (2.0 / (1L shl 53)) - 1
    }

    // -- sin² περιβάλλουσα έναρξης και λήξης, με τον χρονοδιακόπτη ακριβή στο δείγμα
    private var rising = false
    private var switchAt = -1
    private var index = 0
    private var stepUp = 0.0
    private var stepDown = 0.0
    private var position = 0.0

    private fun prepareEnvelope(n: Int) {
        rising = gate
        switchAt = -1
        index = 0
        val left = remainingSamples
        if (left >= 0) {
            if (rising) {
                val fade = if (env >= 1) min((TIMER_FADE * sr).toLong(), max(1, left)) else (fadeOut * sr).toLong()
                val until = left - fade
                if (until < n) {
                    switchAt = max(0, until).toInt()
                    outFade = fade.toDouble() / sr
                    gate = false
                    timerFinished = true
                }
            }
            remainingSamples = max(0, left - n)
        }
        stepUp = 1 / max(1.0, fadeIn * sr)
        stepDown = 1 / max(1.0, outFade * sr)
        position = env
    }

    private fun envelope(): Double {
        if (index++ == switchAt) rising = false
        position = if (rising) min(1.0, position + stepUp) else max(0.0, position - stepDown)
        if (position < 1e-9) position = 0.0
        env = position
        return if (position >= 1) 1.0 else sin(PI / 2 * position).let { it * it }
    }
}
