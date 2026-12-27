package io.github.demosthenesk.tonos

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayOutputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.log10
import kotlin.math.sqrt

class SynthTest {
    init { loadCatalogue() }

    private fun Synth.take(n: Int): FloatArray {
        val out = FloatArray(2 * n)
        val b = FloatArray(2 * 1024)
        var i = 0
        while (i < n) {
            val k = minOf(1024, n - i)
            render(b, k)
            b.copyInto(out, 2 * i, 0, 2 * k)
            i += k
        }
        return out
    }

    private fun FloatArray.channel(c: Int) = DoubleArray(size / 2) { this[2 * it + c].toDouble() }

    /** Πλάτος ανά συχνότητα, με παράθυρο Blackman. Επιστρέφει (βήμα Hz, πλάτη). */
    private fun spectrum(x: DoubleArray, sr: Int): Pair<Double, DoubleArray> {
        val n = Integer.highestOneBit(x.size)
        val re = DoubleArray(n) { val a = 2 * PI * it / n; x[it] * (0.42 - 0.5 * cos(a) + 0.08 * cos(2 * a)) }
        val im = DoubleArray(n)
        Pink.fft(re, im)
        return sr.toDouble() / n to DoubleArray(n / 2) { sqrt(re[it] * re[it] + im[it] * im[it]) / (0.42 * n / 2) }
    }

    @Test fun pureTonesHaveNoFalseTones() {
        for (sr in listOf(44100, 48000, 96000)) for (f in listOf(20.0, 440.0, 1000.0, 8000.0, 12500.0, 16000.0, 20000.0, 22000.0)) {
            val s = Synth(Spec(PT, f), 1.0, sr)
            s.start()
            s.take(2 * sr)
            val (step, m) = spectrum(s.take(1 shl 16).channel(0), sr)
            val top = m.indices.maxByOrNull { m[it] }!!
            assertEquals("$f στα $sr", f, top * step, step)
            assertTrue("$f: ${m[top]}", m[top] in 0.87..1.01)    // το Blackman χάνει έως 1,1 dB ανάμεσα σε δύο βήματα
            val rest = m.indices.filter { abs(it - top) > 24 }.maxOf { m[it] }
            assertTrue("$f στα $sr: ${20 * log10(rest)} dB", rest < 1e-5)
        }
    }

    @Test fun outOfReachIsSilent() {
        val s = Synth(Spec(PT, 15000.0), 1.0, 22050)
        assertTrue(s.tooHigh)
        s.start()
        assertEquals(0f, s.take(44100).maxOf { abs(it) }, 0f)
        s.setSpec(Spec(PT, 1000.0))
        assertFalse(s.tooHigh)
        assertTrue(s.take(22050).maxOf { abs(it) } > 0.5f)
    }

    @Test fun binauralEarsDiffer() {
        val s = Synth(Spec(BB, 10.0, 340.0), 0.5, 48000)
        s.start()
        s.take(96000)
        val x = s.take(1 shl 17)
        for ((c, f) in listOf(0 to 340.0, 1 to 350.0)) {
            val (step, m) = spectrum(x.channel(c), 48000)
            assertEquals(f, m.indices.maxByOrNull { m[it] }!! * step, step)
            val other = ((690 - f) / step).toInt()
            assertTrue((other - 3..other + 3).maxOf { m[it] } < 1e-4)
        }
    }

    @Test fun noise() {
        Pink.table(48000)
        for (k in NOISE_KINDS) {
            val s = Synth(Spec(k), 1.0, 48000)
            s.start()
            s.take(96000)
            val x = s.take(1 shl 18)
            assertTrue(x.maxOf { abs(it) } <= 1f)
            assertEquals(x[1000], x[1001], 0f)
            val (step, m) = spectrum(x.channel(0), 48000)
            fun power(lo: Int, hi: Int) = 10 * log10((lo until hi).let { r -> (r.first / step).toInt()..(r.last / step).toInt() }.map { m[it] * m[it] }.average())
            val slope = power(100, 200) - power(6400, 12800)
            assertEquals(k, if (k == PN) 18.06 else 0.0, slope, 1.5)      // 3 dB ανά οκτάβα στον ροζ
        }
    }

    @Test fun noClicksWhenSettingsChange() {
        Pink.table(48000)
        val s = Synth(Spec(PT, 200.0), 0.5, 48000)
        s.start()
        s.take(96000)
        var last = s.take(480).channel(1).last()
        val list = listOf(Spec(BB, 10.0, 200.0), Spec(AM, 40.0, 200.0), Spec(PT, 300.0, noise = "pink", noiseLevel = 0.05), Spec(MB, 5.0, 220.0), Spec(PT, 250.0))
        for (x in list) {
            s.setSpec(x)
            for (v in s.take(9600).channel(1)) {
                assertTrue("άλμα ${abs(v - last)}", abs(v - last) < 0.045)
                last = v
            }
        }
    }

    @Test fun timerAndFades() {
        val s = Synth(Spec(PT, 1000.0), 0.5, 48000)
        s.setTimer(10.0)
        s.start()
        assertTrue(s.take(480).maxOf { abs(it) } < 0.01f)
        s.take(480_000 - 480 - 4800)
        assertTrue(s.timerFinished)
        assertTrue(s.take(4800).maxOf { abs(it) } < 0.01f)
        assertTrue(s.idle)
        assertEquals(0f, s.take(4800).maxOf { abs(it) }, 0f)
    }

    @Test fun levels() {
        assertEquals(-18.0, 20 * log10(volumeToAmp(100, minOf(-6.0, Spec(PT, 9000.0).ceiling()))), 1e-9)
        assertEquals(-30.0, 20 * log10(volumeToAmp(100, minOf(-6.0, Spec(PT, 17000.0).ceiling()))), 1e-9)
        assertEquals(0.0, volumeToAmp(0, -12.0), 0.0)
        assertEquals(RATE_MAX, Spec(BB, 5000.0).clean().freq, 0.0)
        assertEquals(FREQ_MAX, Spec(PT, 50000.0).clean().freq, 0.0)
    }

    @Test fun wav() {
        for (bits in listOf(16, 24)) {
            val o = ByteArrayOutputStream()
            assertTrue(writeWav(o, Spec(BB, 10.0, 340.0), 4, 0.125, bits))
            val b = o.toByteArray()
            val frame = 2 * bits / 8
            assertEquals(44 + 4 * 48000 * frame, b.size)
            val h = ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN)
            assertEquals(b.size - 8, h.getInt(4))
            assertEquals(48000, h.getInt(24))
            assertEquals(bits, h.getShort(34).toInt())
            fun sample(i: Int, c: Int): Double {
                val p = 44 + i * frame + c * bits / 8
                return if (bits == 16) h.getShort(p) / 32767.0
                else ((b[p].toInt() and 255) or ((b[p + 1].toInt() and 255) shl 8) or (b[p + 2].toInt() shl 16)) / 8388607.0
            }
            for ((c, f) in listOf(0 to 340.0, 1 to 350.0)) {
                val (step, m) = spectrum(DoubleArray(1 shl 16) { sample(60_000 + it, c) }, 48000)
                val top = m.indices.maxByOrNull { m[it] }!!
                assertEquals(f, top * step, step)
                assertEquals(0.125, m[top], 0.006)
            }
            assertTrue(abs(sample(0, 0)) < 1e-3 && abs(sample(4 * 48000 - 1, 1)) < 1e-3)
        }
        assertFalse(writeWav(ByteArrayOutputStream(), Spec(), 4, 0.1, 24, cancelled = { true }))
    }
}
