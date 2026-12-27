package io.github.demosthenesk.tonos

import android.annotation.SuppressLint
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.SharedPreferences
import android.media.AudioAttributes
import android.media.AudioDeviceInfo
import android.media.AudioFocusRequest
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioTrack
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.Process
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject
import kotlin.concurrent.thread
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.min

const val START_VOLUME = 20
const val LOUD_VOLUME = 60
val CEILINGS = listOf(-24, -18, -12, -6)
const val DEFAULT_CEILING = -12
const val MAX_MINUTES = 180
private const val LONG_LISTEN = 3_600_000L
private const val BREAK_RESET = 600_000L

/**
 * Τρέχουσα ρύθμιση, αναπαραγωγή και αποθηκευμένες ρυθμίσεις. Ζει όσο η διεργασία, άρα η περιστροφή και η αλλαγή γλώσσας
 * δεν αγγίζουν τον ήχο. Όλα καλούνται από το κύριο νήμα· μόνο η σύνθεση τρέχει σε δικό της.
 */
@SuppressLint("StaticFieldLeak")                     // κρατά μόνο το applicationContext
object Player {
    private lateinit var app: Context
    lateinit var prefs: SharedPreferences private set
    private val main = Handler(Looper.getMainLooper())

    var onSpec: (() -> Unit)? = null
    var onState: (() -> Unit)? = null
    var onError: ((String) -> Unit)? = null
    /** Δείχνει την προειδοποίηση των υψηλών τόνων και καλεί την απάντηση. */
    var confirmHigh: ((answer: (Boolean) -> Unit) -> Unit)? = null

    var spec = Spec(); private set
    var preset: String? = null; private set          // "cat:id" ή "user:όνομα"
    var auto = false; private set
    private var chosenKind = false
    var volume = START_VOLUME; private set
    var volumeReset = false; private set
    var minutes = 15; private set
    /** Γιατί σταμάτησε χωρίς να το ζητήσει ο χρήστης: "", "headphones" ή "focus". */
    var interrupted = ""; private set

    private var listened = 0L
    private var clock = 0L
    private var pausedAt = 0L

    fun init(context: Context) {
        if (::app.isInitialized) return
        app = context.applicationContext
        prefs = app.getSharedPreferences("tonos", Context.MODE_PRIVATE)
        Catalogue.load { app.assets.open("tonos.json").use { it.readBytes().toString(Charsets.UTF_8) } }
        I18n.lang = prefs.getString("language", null)
            ?: android.content.res.Resources.getSystem().configuration.locales[0].language
        minutes = prefs.getInt("timer_minutes", 15).coerceIn(0, MAX_MINUTES)
        val last = prefs.getString("last_spec", null)
        if (last == null) {
            preset = "cat:" + Catalogue.defaultId
            spec = Catalogue.byId.getValue(Catalogue.defaultId).spec!!
        } else spec = try { Spec.fromJson(JSONObject(last)) } catch (_: JSONException) { Spec() }
    }

    // -- στάθμη -----------------------------------------------------------------
    val ceiling get() = prefs.getInt("ceiling_db", DEFAULT_CEILING).let { if (it in CEILINGS) it else DEFAULT_CEILING }
    private val amplitude get() = volumeToAmp(volume, min(ceiling.toDouble(), spec.ceiling()))
    val levelDb get() = amplitude.let { if (it > 0) 20 * log10(it) else null }
    val longListening get() = listened > LONG_LISTEN

    fun setVolume(percent: Int) {
        volume = percent.coerceIn(0, 100)
        volumeReset = false
        synth?.setAmplitude(amplitude)
        onState?.invoke()
    }

    // Η ένταση του ίδιου του κινητού (πολυμέσα) χαμηλώνει κι άλλο ό,τι στέλνει το Tonos.
    val deviceMax get() = audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC).coerceAtLeast(1)
    val deviceVolume get() = audio.getStreamVolume(AudioManager.STREAM_MUSIC)

    fun setDeviceVolume(v: Int) {
        try {
            audio.setStreamVolume(AudioManager.STREAM_MUSIC, v.coerceIn(0, deviceMax), 0)
        } catch (_: SecurityException) {             // το «Μην ενοχλείτε» μπορεί να το απαγορεύει
        }
        onState?.invoke()
    }

    fun setCeiling(db: Int) {
        prefs.edit().putInt("ceiling_db", db).apply()
        setVolume(volume)
    }

    fun setMinutes(m: Int) {
        minutes = m.coerceIn(0, MAX_MINUTES)
        prefs.edit().putInt("timer_minutes", minutes).apply()
        synth?.let { if (it.gate) it.setTimer(timerSeconds()) }
        onState?.invoke()
        if (playing) PlaybackService.start(app)      // ανανεώνει και το όριο του wake lock
    }

    private fun timerSeconds() = if (minutes == 0) null else minutes * 60.0

    // -- αναπαραγωγή ---------------------------------------------------------------
    @Volatile private var synth: Synth? = null
    private val lock = Any()
    private var open = false                         // υπάρχει νήμα εξόδου που δεν έχει αποφασίσει να κλείσει

    val playing get() = synth?.gate == true
    val stopping get() = synth?.let { !it.gate && !it.idle } ?: false
    val remaining get() = synth?.remaining
    val timerFinished get() = synth?.timerFinished == true
    val outputRate get() = synth?.sr ?: nativeRate()
    val tooHigh get() = synth?.tooHigh ?: (spec.highest() >= 0.499 * nativeRate())

    private fun nativeRate() = AudioTrack.getNativeOutputSampleRate(AudioManager.STREAM_MUSIC).takeIf { it > 0 } ?: SAMPLE_RATE

    fun toggle() = if (playing) stop() else play()

    private fun guard(s: Spec, go: () -> Unit) {
        val ask = confirmHigh
        if (s.ceiling() == 0.0 || prefs.getBoolean("high_tone_ok", false)) go()
        else ask?.invoke { yes ->
            if (yes) {
                prefs.edit().putBoolean("high_tone_ok", true).apply()
                go()
            } else onSpec?.invoke()                  // η διεπαφή δείχνει ξανά αυτό που ισχύει
        }
    }

    fun play(): Unit = guard(spec) { startPlaying() }

    private fun startPlaying() {
        if (playing) return
        interrupted = ""
        if (!requestFocus()) {
            onError?.invoke(tr("Ο ήχος χρησιμοποιείται τώρα από κλήση ή άλλη εφαρμογή. Δοκιμάστε ξανά σε λίγο.",
                "The sound is in use by a call or another app. Try again in a moment."))
            return
        }
        synchronized(lock) {
            if (!open) {
                synth = Synth(spec, amplitude, nativeRate())
                open = true
                thread(name = "tonos-audio") { run(synth!!) }
            }
            preparePink()
            synth!!.run {
                setSpec(spec)
                setAmplitude(amplitude)
                setTimer(timerSeconds())
                start()
            }
        }
        val now = SystemClock.elapsedRealtime()
        if (pausedAt > 0 && now - pausedAt > BREAK_RESET) listened = 0
        clock = now
        app.registerReceiver(noisy, IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY))
        registered = true
        try {
            PlaybackService.start(app)
        } catch (e: RuntimeException) {              // το σύστημα δεν επέτρεψε την υπηρεσία: χωρίς αυτήν ο ήχος θα κοβόταν
            stop()
            onError?.invoke(tr("Το Android δεν επέτρεψε την αναπαραγωγή. Ανοίξτε την εφαρμογή και δοκιμάστε ξανά.",
                "Android did not allow playback. Open the app and try again."))
        }
        main.removeCallbacks(tick)
        main.postDelayed(tick, 250)
        onState?.invoke()
    }

    fun stop(why: String = "", fade: Double = 1.0) {
        if (!playing) return
        interrupted = why
        synth?.stop(fade)
        ended()
        onState?.invoke()
    }

    private var registered = false

    /** Η αναπαραγωγή τελείωσε από οποιαδήποτε αιτία. Η ουρά του ήχου σβήνει μόνη της. */
    private fun ended() {
        pausedAt = SystemClock.elapsedRealtime()
        if (registered) app.unregisterReceiver(noisy)
        registered = false
        abandonFocus()
    }

    private val tick = object : Runnable {
        override fun run() {
            val now = SystemClock.elapsedRealtime()
            if (playing) listened += now - clock
            else if (registered) ended()             // έληξε ο χρονοδιακόπτης
            clock = now
            onState?.invoke()
            if (synchronized(lock) { open }) main.postDelayed(this, 250)
        }
    }

    private fun run(s: Synth) {
        Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO)
        val block = 1024
        val buf = FloatArray(2 * block)
        var track: AudioTrack? = null
        var failed = false
        try {
            track = newTrack(s.sr)
            var silent = 0
            var retries = 0
            while (true) {
                s.render(buf, block)
                val n = track!!.write(buf, 0, buf.size, AudioTrack.WRITE_BLOCKING)
                if (n < 0) {                         // η έξοδος άλλαξε ή χάθηκε: νέα προσπάθεια, αλλιώς σφάλμα
                    track.release()
                    if (++retries > 3) throw IllegalStateException("AudioTrack $n")
                    track = newTrack(s.sr)
                }
                silent = if (s.idle) silent + block else 0
                // Μετά το σβήσιμο γράφεται σιωπή όσο χωρά ο buffer, ώστε να ακουστεί όλη η ουρά.
                if (silent > track.bufferSizeInFrames + s.sr / 10 && synchronized(lock) { if (s.idle) open = false; !open }) break
            }
        } catch (_: RuntimeException) {              // IllegalState, IllegalArgument, UnsupportedOperation του AudioTrack
            failed = true
        } finally {
            try { track?.stop() } catch (_: IllegalStateException) {}
            track?.release()
        }
        if (failed) {
            s.stop(0.0)
            s.render(buf, 1)
            synchronized(lock) { open = false }
        }
        main.post {
            if (failed) {
                if (registered) ended()
                onError?.invoke(tr("Η έξοδος ήχου δεν άνοιξε ή σταμάτησε να ανταποκρίνεται.",
                    "The audio output did not open or stopped responding."))
            }
            if (!synchronized(lock) { open }) PlaybackService.stop(app)
            onState?.invoke()
        }
    }

    private val attributes: AudioAttributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
        .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()

    private fun newTrack(rate: Int): AudioTrack {
        val format = AudioFormat.Builder().setSampleRate(rate).setEncoding(AudioFormat.ENCODING_PCM_FLOAT)
            .setChannelMask(AudioFormat.CHANNEL_OUT_STEREO).build()
        val least = AudioTrack.getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_FLOAT)
        val t = AudioTrack.Builder().setAudioAttributes(attributes).setAudioFormat(format)
            .setBufferSizeInBytes(max(2 * least, rate / 4 * 8)).setTransferMode(AudioTrack.MODE_STREAM).build()
        t.play()
        return t
    }

    private fun preparePink() {
        val s = synth ?: return
        if (spec.usesPink && Pink.ready(s.sr) == null) thread(name = "tonos-pink") { Pink.table(s.sr) }
    }

    // -- άλλες εφαρμογές, κλήσεις, ακουστικά ---------------------------------------------
    private val audio get() = app.getSystemService(AudioManager::class.java)
    private val focus = AudioManager.OnAudioFocusChangeListener {
        // Δεν ξαναρχίζει μόνος του: ένας τόνος που επιστρέφει απροειδοποίητα στο αυτί μετά από κλήση είναι ενοχλητικός.
        if (it == AudioManager.AUDIOFOCUS_LOSS || it == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) stop("focus", 0.15)
    }
    private var focusRequest: AudioFocusRequest? = null

    @Suppress("DEPRECATION")
    private fun requestFocus() = AudioManager.AUDIOFOCUS_REQUEST_GRANTED == if (Build.VERSION.SDK_INT >= 26) {
        val r = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(attributes)
            .setOnAudioFocusChangeListener(focus, main).build()
        focusRequest = r
        audio.requestAudioFocus(r)
    } else audio.requestAudioFocus(focus, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN)

    @Suppress("DEPRECATION")
    private fun abandonFocus() {
        if (Build.VERSION.SDK_INT >= 26) focusRequest?.let { audio.abandonAudioFocusRequest(it) }
        else audio.abandonAudioFocus(focus)
        focusRequest = null
    }

    private val noisy = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) = stop("headphones", 0.05)
    }

    fun headphones(): Boolean = audio.getDevices(AudioManager.GET_DEVICES_OUTPUTS).any { it.type in HEADPHONES }

    // Σταθερές νεότερων εκδόσεων: ενσωματώνονται ως αριθμοί, και σε παλιότερο Android απλώς δεν εμφανίζονται.
    @SuppressLint("InlinedApi")
    private val HEADPHONES = setOf(AudioDeviceInfo.TYPE_WIRED_HEADPHONES, AudioDeviceInfo.TYPE_WIRED_HEADSET,
        AudioDeviceInfo.TYPE_BLUETOOTH_A2DP, AudioDeviceInfo.TYPE_USB_DEVICE, AudioDeviceInfo.TYPE_USB_HEADSET, AudioDeviceInfo.TYPE_BLE_HEADSET)

    // -- επιλογή συχνότητας -------------------------------------------------------------
    private fun change(new: Spec, newPreset: String?, newAuto: Boolean, newChosen: Boolean) {
        val s = new.clean()
        val apply = {
            // Όποιος ανέβασε την ένταση σε τόνο που δεν άκουγε δεν πρέπει να ακούσει ξαφνικά δυνατά τον επόμενο.
            // Το ίδιο από χαμηλό τόνο, που τα μικρά ηχεία σχεδόν δεν αποδίδουν, σε πιο ψηλό.
            if ((s.risk() < spec.risk() || spec.low() && !s.low()) && volume > START_VOLUME) {
                volume = START_VOLUME
                volumeReset = true
            }
            spec = s
            preset = newPreset
            auto = newAuto
            chosenKind = newChosen
            preparePink()
            synth?.setAmplitude(amplitude)
            synth?.setSpec(s)
            prefs.edit().putString("last_spec", s.toJson().toString()).apply()
            onSpec?.invoke()
            if (playing) PlaybackService.update(app)
        }
        if (playing) guard(s) { apply() } else apply()
    }

    fun load(key: String) {
        val s = if (key.startsWith("cat:")) Catalogue.byId[key.drop(4)]?.spec
            else userPresets().firstOrNull { it.first == key.drop(5) }?.second
        if (s != null) change(s, key, false, false)
    }

    fun setKind(kind: String) = edit(spec.copy(kind = kind), kindChosen = true)

    fun setFreq(freq: Double) {
        val s = spec.copy(freq = freq)
        when {
            s.kind == PT && freq < AUDIBLE_MIN && !chosenKind ->
                edit(s.copy(kind = AM, carrier = DEFAULT_CARRIER, depth = 1.0), nowAuto = true)
            auto && freq >= AUDIBLE_MIN -> edit(s.copy(kind = PT), nowAuto = false)
            else -> edit(s)
        }
    }

    fun edit(s: Spec, nowAuto: Boolean = auto, kindChosen: Boolean = false) {
        val a = nowAuto && !kindChosen
        if (s.clean() != spec) change(s, null, a, chosenKind || kindChosen)
        else {
            auto = a
            chosenKind = chosenKind || kindChosen
            onSpec?.invoke()
        }
    }

    fun makeAudible() = edit(spec.copy(kind = AM, carrier = DEFAULT_CARRIER, depth = 1.0), kindChosen = true)

    // -- ρυθμίσεις του χρήστη -----------------------------------------------------------
    fun userPresets(): List<Pair<String, Spec>> = try {
        val a = JSONArray(prefs.getString("user_presets", "[]"))
        (0 until a.length()).mapNotNull { a.optJSONObject(it) }.filter { it.optString("name").isNotEmpty() }
            .map { it.getString("name") to Spec.fromJson(it.optJSONObject("spec")) }
    } catch (_: JSONException) { emptyList() }

    private fun store(items: List<Pair<String, Spec>>) {
        val a = JSONArray()
        for ((name, s) in items) a.put(JSONObject().put("name", name).put("spec", s.toJson()))
        prefs.edit().putString("user_presets", a.toString()).apply()
    }

    fun saveUser(name: String) {
        val items = userPresets().toMutableList()
        val i = items.indexOfFirst { it.first == name }
        if (i < 0) items.add(name to spec) else items[i] = name to spec
        store(items)
        preset = "user:$name"
        onSpec?.invoke()
    }

    fun deleteUser(name: String) {
        store(userPresets().filter { it.first != name })
        if (preset == "user:$name") preset = null
        onSpec?.invoke()
    }
}
