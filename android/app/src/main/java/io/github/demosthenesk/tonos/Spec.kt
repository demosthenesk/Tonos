package io.github.demosthenesk.tonos

import org.json.JSONObject
import kotlin.math.max
import kotlin.math.min

const val SAMPLE_RATE = 48_000
const val FREQ_MIN = 0.1
const val FREQ_MAX = 22_000.0
const val RATE_MAX = 1000.0
const val CARRIER_MIN = 20.0
const val CARRIER_MAX = 1000.0
const val LOW_TONE = 150.0
const val AUDIBLE_MIN = 20.0
const val DEFAULT_CARRIER = 250.0
const val HIGH_TONE = 8000.0
const val VERY_HIGH_TONE = 16_000.0

const val PT = "PT"
const val BB = "BB"
const val MB = "MB"
const val AM = "AM"
const val WN = "WN"
const val PN = "PN"
val KINDS = listOf(PT, BB, MB, AM, WN, PN)
val BEAT_KINDS = setOf(BB, MB, AM)
val NOISE_KINDS = setOf(WN, PN)

/** Τι ακούγεται. Ίδιοι κανόνες με το tonos/synth.py· τα τεστ συγκρίνουν τα δύο. */
data class Spec(
    val kind: String = PT,
    val freq: Double = 440.0,
    val carrier: Double = DEFAULT_CARRIER,
    val centered: Boolean = false,
    val depth: Double = 1.0,
    val noise: String = "none",
    val noiseLevel: Double = 0.3,
) {
    fun clean() = Spec(
        if (kind in KINDS) kind else PT,
        clamp(freq, FREQ_MIN, if (kind in BEAT_KINDS) RATE_MAX else FREQ_MAX, 440.0),
        clamp(carrier, CARRIER_MIN, CARRIER_MAX, DEFAULT_CARRIER),
        centered,
        clamp(depth, 0.05, 1.0, 1.0),
        if (noise == "white" || noise == "pink") noise else "none",
        clamp(noiseLevel, 0.0, 0.9, 0.3),
    )

    /** (χαμηλός, υψηλός) τόνος που παράγεται πραγματικά, σε Hz. */
    fun tones(): Pair<Double, Double> = when (kind) {
        PT -> freq to freq
        AM -> max(carrier, 2 * freq).let { it to it }
        BB, MB -> max(if (centered) carrier - freq / 2 else carrier, CARRIER_MIN).let { it to it + freq }
        else -> carrier to carrier
    }

    fun highest() = if (kind in NOISE_KINDS) 0.0 else tones().second + if (kind == AM) freq else 0.0

    /** Πόσο εύκολα παίζει δυνατά χωρίς να ακούγεται: 0 καθόλου, 1 από 8 kHz, 2 από 16 kHz ή κάτω από 20 Hz. */
    fun risk() = when {
        kind != PT -> 0
        freq >= VERY_HIGH_TONE || freq < AUDIBLE_MIN -> 2
        freq >= HIGH_TONE -> 1
        else -> 0
    }

    /** Ό,τι ακούγεται είναι κάτω από τα 150 Hz. Κρίνει ο τόνος που παίζει, όχι ο ρυθμός. */
    fun low() = kind !in NOISE_KINDS && tones().second < LOW_TONE

    /** Ακουστικά: 2 απαραίτητα (διωτικό), 1 συνιστώνται (χαμηλός τόνος), 0 χωρίς επισήμανση. */
    fun headphones() = when {
        kind == BB -> 2
        low() && tones().second >= AUDIBLE_MIN -> 1
        else -> 0
    }

    /** Ανώτατη στάθμη σε dBFS για αυτόν τον ήχο. */
    fun ceiling() = when {
        kind != PT || freq < HIGH_TONE -> 0.0
        freq < VERY_HIGH_TONE -> -18.0
        else -> -30.0
    }

    /** Βάρη των σχημάτων με τη σειρά του KINDS. Αθροίζουν στο 1. */
    fun weights(): DoubleArray {
        val w = DoubleArray(6)
        if (kind in NOISE_KINDS) {
            w[KINDS.indexOf(kind)] = 1.0
            return w
        }
        val m = if (noise != "none") noiseLevel else 0.0
        w[KINDS.indexOf(kind)] = 1.0 - m
        if (m > 0) w[if (noise == "white") 4 else 5] = m
        return w
    }

    val usesPink get() = kind == PN || (kind !in NOISE_KINDS && noise == "pink")

    fun toJson(): JSONObject = JSONObject().put("kind", kind).put("freq", freq).put("carrier", carrier)
        .put("centered", centered).put("depth", depth).put("noise", noise).put("noise_level", noiseLevel)

    companion object {
        fun fromJson(d: JSONObject?): Spec = if (d == null) Spec() else Spec(
            d.optString("kind", PT), d.optDouble("freq", 440.0), d.optDouble("carrier", DEFAULT_CARRIER),
            d.optBoolean("centered", false), d.optDouble("depth", 1.0), d.optString("noise", "none"),
            d.optDouble("noise_level", 0.3),
        ).clean()

        private fun clamp(v: Double, lo: Double, hi: Double, default: Double) =
            if (v.isNaN() || v.isInfinite()) default else min(hi, max(lo, v))
    }
}
