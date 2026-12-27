package io.github.demosthenesk.tonos

import android.annotation.SuppressLint
import android.content.Context
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.provider.DocumentsContract
import android.provider.OpenableColumns
import java.io.BufferedOutputStream
import java.io.IOException
import kotlin.concurrent.thread
import kotlin.math.min

/** Εξαγωγή WAV στο αρχείο που διάλεξε ο χρήστης με τον επιλογέα του συστήματος. Δεν χρειάζεται άδεια αποθήκευσης. */
@SuppressLint("StaticFieldLeak")
object Exporter {
    var onChange: (() -> Unit)? = null
    var running = false; private set
    var progress = 0.0; private set
    /** (ok, cancelled ή error, λεπτομέρεια) */
    var result = "" to ""; private set
    @Volatile private var cancelled = false
    private val main = Handler(Looper.getMainLooper())

    fun cancel() { cancelled = true }

    fun start(context: Context, uri: Uri, spec: Spec, minutes: Int, levelDb: Int, bits: Int) {
        if (running) return
        val app = context.applicationContext
        running = true
        cancelled = false
        progress = 0.0
        result = "" to ""
        onChange?.invoke()
        thread(name = "tonos-wav") {
            var last = 0L
            val r = try {
                val out = app.contentResolver.openOutputStream(uri, "wt") ?: throw IOException("openOutputStream")
                val ok = BufferedOutputStream(out, 1 shl 16).use { s ->
                    writeWav(s, spec, minutes * 60, dbToAmp(min(levelDb.toDouble(), spec.ceiling())), bits, { p ->
                        val now = System.nanoTime()
                        if (now - last > 100_000_000) {
                            last = now
                            main.post { progress = p; onChange?.invoke() }
                        }
                    }, { cancelled })
                }
                if (ok) "ok" to name(app, uri) else "cancelled" to ""
            } catch (e: IOException) { "error" to (e.message ?: "")
            } catch (e: SecurityException) { "error" to (e.message ?: "") }
            if (r.first != "ok") try { DocumentsContract.deleteDocument(app.contentResolver, uri) } catch (_: Exception) {}
            main.post {
                running = false
                result = r
                onChange?.invoke()
            }
        }
    }

    private fun name(c: Context, uri: Uri): String = try {
        c.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use {
            if (it.moveToFirst()) it.getString(0) else null
        } ?: ""
    } catch (_: RuntimeException) { "" }
}
