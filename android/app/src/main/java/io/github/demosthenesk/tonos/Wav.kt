package io.github.demosthenesk.tonos

import java.io.OutputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.max
import kotlin.math.min

/** Στερεοφωνικό PCM 48 kHz, 16 ή 24 bit, με ομαλή έναρξη και λήξη. false αν ακυρώθηκε. */
fun writeWav(out: OutputStream, spec: Spec, seconds: Int, amplitude: Double, bits: Int,
             progress: (Double) -> Unit = {}, cancelled: () -> Boolean = { false }): Boolean {
    require(bits == 16 || bits == 24)
    if (spec.usesPink) Pink.table(SAMPLE_RATE)
    val total = seconds * SAMPLE_RATE
    val frame = 2 * bits / 8
    val fade = min(1.5, seconds / 4.0)
    val syn = Synth(spec, amplitude, SAMPLE_RATE, fade, fade)
    val data = total.toLong() * frame
    out.write(ByteBuffer.allocate(44).order(ByteOrder.LITTLE_ENDIAN).put("RIFF".toByteArray()).putInt((36 + data).toInt())
        .put("WAVEfmt ".toByteArray()).putInt(16).putShort(1).putShort(2).putInt(SAMPLE_RATE).putInt(SAMPLE_RATE * frame)
        .putShort(frame.toShort()).putShort(bits.toShort()).put("data".toByteArray()).putInt(data.toInt()).array())
    val rng = java.util.Random()
    val block = 8192
    val x = FloatArray(2 * block)
    val bytes = ByteArray(block * frame)
    val stopAt = total - (fade * SAMPLE_RATE).toInt()
    var done = 0
    syn.start()
    while (done < total) {
        if (cancelled()) return false
        val n = min(block, (if (done < stopAt) stopAt else total) - done)
        if (done >= stopAt) syn.stop(fade)
        syn.render(x, n)
        var p = 0
        for (i in 0 until 2 * n) {
            // Τριγωνικό dither στα 16 bit: χωρίς αυτό οι χαμηλές στάθμες αποκτούν παραμόρφωση κβάντισης.
            val v = if (bits == 16) max(-32768.0, min(32767.0, Math.rint(x[i] * 32767.0 + rng.nextDouble() - rng.nextDouble()))).toInt()
                else max(-8388608.0, min(8388607.0, Math.rint(x[i] * 8388607.0))).toInt()
            bytes[p++] = v.toByte()
            bytes[p++] = (v shr 8).toByte()
            if (bits == 24) bytes[p++] = (v shr 16).toByte()
        }
        out.write(bytes, 0, p)
        done += n
        progress(done.toDouble() / total)
    }
    out.flush()
    return true
}
