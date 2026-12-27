package io.github.demosthenesk.tonos

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.graphics.Color
import android.media.AudioDeviceCallback
import android.media.AudioDeviceInfo
import android.media.AudioManager
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.view.KeyEvent
import android.view.View
import android.view.ViewGroup.LayoutParams.MATCH_PARENT
import android.view.ViewGroup.LayoutParams.WRAP_CONTENT
import android.view.WindowInsets
import android.view.WindowInsetsController
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.window.OnBackInvokedCallback
import android.window.OnBackInvokedDispatcher
import kotlin.math.min

enum class Screen { PLAYER, CATALOGUE, MINE, EXPORT, SETTINGS, INFO, ENTRY, EVIDENCE }

/** Πού βρίσκεται ο χρήστης. Κρατιέται σε περιστροφή, αλλαγή γλώσσας και θέματος. */
object Nav {
    var screen = Screen.PLAYER
    var entry = ""
    var search = ""
    var kind = ""
    var use = ""
    var grade = ""
    var band = -1
    var listAt = 0
    var listTop = 0
    var exportMinutes = 5
    var exportLevel = -18
    var exportBits = 24
    val scroll = HashMap<Screen, Int>()
    var explain = ""                          // βαθμός που θα έρθει στην κορυφή της «Τεκμηρίωσης»
    var evidenceFrom = Screen.CATALOGUE       // από πού άνοιξε
    val parent get() = when (screen) { Screen.INFO -> Screen.SETTINGS; Screen.ENTRY -> Screen.CATALOGUE; Screen.EVIDENCE -> evidenceFrom; else -> Screen.PLAYER }
    fun tab(rail: Boolean) = when (screen) { Screen.INFO -> Screen.SETTINGS; Screen.ENTRY -> Screen.CATALOGUE
        Screen.EVIDENCE -> if (rail) screen else Screen.CATALOGUE; else -> screen }
}

class MainActivity : Activity() {
    lateinit var ui: Ui private set
    private lateinit var content: FrameLayout
    private lateinit var strip: LinearLayout
    private lateinit var stripText: TextView
    private lateinit var navBox: LinearLayout
    private var page: Page? = null
    private var dialog: AlertDialog? = null
    var wide = false; private set

    override fun onCreate(state: Bundle?) {
        Player.init(this)
        val dark = Player.prefs.getString("theme", "dark") != "light"
        setTheme(if (dark) R.style.Dark else R.style.Light)
        super.onCreate(state)
        volumeControlStream = AudioManager.STREAM_MUSIC
        ui = Ui(this, dark)
        build()
        if (!Player.prefs.getBoolean("welcome_done", false)) welcome()
    }

    private fun build() {
        val cfg: Configuration = resources.configuration
        val rail = cfg.screenWidthDp >= 600
        wide = cfg.screenWidthDp >= 840
        bars()
        content = FrameLayout(this).apply { id = View.generateViewId() }
        stripText = ui.label("", 14, ui.c.text)
        strip = ui.row(ui.weighted(stripText), ui.button(tr("Διακοπή", "Stop"), Ui.Kind.DANGER, R.drawable.ic_stop) { Player.stop() }).apply {
            setBackgroundColor(ui.c.sel)
            setPadding(ui.dp(16), ui.dp(4), ui.dp(8), ui.dp(4))
        }
        navBox = LinearLayout(this).apply {
            orientation = if (rail) LinearLayout.VERTICAL else LinearLayout.HORIZONTAL
            setBackgroundColor(ui.c.side)
        }
        val main = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(content, LinearLayout.LayoutParams(MATCH_PARENT, 0, 1f))
            addView(strip, LinearLayout.LayoutParams(MATCH_PARENT, WRAP_CONTENT))
        }
        val root = LinearLayout(this).apply { setBackgroundColor(ui.c.side) }
        content.setBackgroundColor(ui.c.bg)
        if (rail) {
            val scroll = android.widget.ScrollView(this).apply { addView(navBox); isVerticalScrollBarEnabled = false; isFillViewport = true }
            root.addView(scroll, LinearLayout.LayoutParams(ui.dp(if (wide) 200 else 104), MATCH_PARENT))
            root.addView(main, LinearLayout.LayoutParams(0, MATCH_PARENT, 1f))
        } else {
            root.orientation = LinearLayout.VERTICAL
            root.addView(main, LinearLayout.LayoutParams(MATCH_PARENT, 0, 1f))
            root.addView(navBox, LinearLayout.LayoutParams(MATCH_PARENT, WRAP_CONTENT))
        }
        setContentView(root)
        root.setOnApplyWindowInsetsListener { v, i ->
            var typing = false
            if (Build.VERSION.SDK_INT >= 30) {
                val b = i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout() or WindowInsets.Type.ime())
                typing = i.isVisible(WindowInsets.Type.ime())
                v.setPadding(b.left, b.top, b.right, b.bottom)
            } else @Suppress("DEPRECATION")
                v.setPadding(i.systemWindowInsetLeft, i.systemWindowInsetTop, i.systemWindowInsetRight, i.systemWindowInsetBottom)
            if (!rail) navBox.visibility = if (typing) View.GONE else View.VISIBLE       // χώρος για το πεδίο πάνω από το πληκτρολόγιο
            i
        }
        nav(rail)
        show()
    }

    private fun bars() {
        @Suppress("DEPRECATION")
        if (Build.VERSION.SDK_INT < 35) {
            window.statusBarColor = ui.c.side
            window.navigationBarColor = if (ui.dark || Build.VERSION.SDK_INT >= 27) ui.c.side else Color.BLACK
        }
        if (Build.VERSION.SDK_INT < 30) {
            @Suppress("DEPRECATION")
            if (!ui.dark) window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or
                if (Build.VERSION.SDK_INT >= 27) View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR else 0
            return
        }
        window.setDecorFitsSystemWindows(false)      // ίδια συμπεριφορά παντού: από το Android 15 είναι υποχρεωτική
        val both = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS
        window.decorView.post { window.insetsController?.setSystemBarsAppearance(if (ui.dark) 0 else both, both) }
    }

    private fun nav(rail: Boolean) {
        navBox.removeAllViews()
        if (rail) navBox.setPadding(ui.dp(8), ui.dp(12), ui.dp(8), ui.dp(12))
        val items = listOf(
            Triple(Screen.PLAYER, R.drawable.ic_wave, tr("Ήχος", "Player")),
            Triple(Screen.CATALOGUE, R.drawable.ic_list, tr("Κατάλογος", "Catalogue")),
            Triple(Screen.EVIDENCE, R.drawable.ic_evidence, tr("Τεκμηρίωση", "Evidence")),
            Triple(Screen.MINE, R.drawable.ic_star, tr("Δικές μου", "Mine")),
            Triple(Screen.EXPORT, R.drawable.ic_download, tr("Εξαγωγή", "Export")),
            Triple(Screen.SETTINGS, R.drawable.ic_settings, tr("Ρυθμίσεις", "Settings")))
            .filter { rail || it.first != Screen.EVIDENCE }     // σε στενή οθόνη έξι λέξεις δεν χωρούν: ανοίγει από τον «Κατάλογο»
        for ((s, icon, text) in items) {
            val on = Nav.tab(rail) == s
            val side = rail && wide
            val color = if (on) ui.c.accent else ui.c.muted
            val t = ui.label(text, 12, if (on) ui.c.text else ui.c.muted, on).apply {
                // Η μπάρα δεν μεγαλώνει απεριόριστα με τα μεγάλα γράμματα του συστήματος, και οι λέξεις χωρούν ολόκληρες.
                val room = ui.dp(if (side) 140 else if (rail) 84 else resources.configuration.screenWidthDp / 5 - 10)
                var dip = (if (side) 15f else 12f) * min(resources.configuration.fontScale, if (side) 1.3f else 1.1f)
                setPadding(0, 0, 0, 0)
                do setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, dip).also { dip -= 0.5f } while (paint.measureText(text.toString()) > room && dip > 8)
                isSingleLine = true
                ellipsize = android.text.TextUtils.TruncateAt.END
                gravity = Gravity.CENTER
            }
            val b = LinearLayout(this).apply {
                orientation = if (side) LinearLayout.HORIZONTAL else LinearLayout.VERTICAL
                gravity = if (side) Gravity.CENTER_VERTICAL else Gravity.CENTER
                addView(ImageView(this@MainActivity).apply { setImageResource(icon); setColorFilter(color) }, LinearLayout.LayoutParams(ui.dp(24), ui.dp(24)))
                addView(t, LinearLayout.LayoutParams(WRAP_CONTENT, WRAP_CONTENT).margins(if (side) ui.dp(12) else 0, 0, 0, 0))
                background = android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(ui.c.text and 0x22FFFFFF),
                    if (on) ui.box(ui.c.sel) else null, ui.box(-1))
                setPadding(ui.dp(if (side) 12 else 2), ui.dp(8), ui.dp(2), ui.dp(8))
                minimumHeight = ui.dp(52)
                isSelected = on
                contentDescription = text
                setOnClickListener { go(s) }
            }
            navBox.addView(b, if (rail) LinearLayout.LayoutParams(MATCH_PARENT, WRAP_CONTENT).margins(0, 0, 0, ui.dp(4))
                else LinearLayout.LayoutParams(0, WRAP_CONTENT, 1f).margins(ui.dp(2), ui.dp(4), ui.dp(2), ui.dp(4)))
        }
    }

    fun go(s: Screen, entry: String = Nav.entry) {
        page?.leave()
        if (s == Screen.ENTRY && entry != Nav.entry) Nav.scroll.remove(Screen.ENTRY)
        if (s == Screen.EVIDENCE && Nav.screen != s) {
            Nav.evidenceFrom = Nav.screen
            Nav.scroll.remove(s)
        }
        Nav.screen = s
        Nav.entry = entry
        currentFocus?.let {
            getSystemService(android.view.inputmethod.InputMethodManager::class.java).hideSoftInputFromWindow(it.windowToken, 0)
        }
        nav(resources.configuration.screenWidthDp >= 600)
        show()
    }

    private fun show() {
        content.removeAllViews()
        page = when (Nav.screen) {
            Screen.PLAYER -> PlayerPage(this)
            Screen.CATALOGUE -> CataloguePage(this)
            Screen.MINE -> MinePage(this)
            Screen.EXPORT -> ExportPage(this)
            Screen.SETTINGS -> SettingsPage(this)
            Screen.INFO -> InfoPage(this)
            Screen.EVIDENCE -> EvidencePage(this)
            Screen.ENTRY -> EntryPage(this, Catalogue.byId[Nav.entry] ?: Catalogue.entries[0])
        }
        content.addView(page!!.view, FrameLayout.LayoutParams(MATCH_PARENT, MATCH_PARENT))
        page!!.sync()
        status()
        back()
    }

    private fun status() {
        strip.visibility = if (Player.playing && Nav.screen != Screen.PLAYER) View.VISIBLE else View.GONE
        stripText.text = tr("Παίζει: ", "Playing: ") + headline(Player.spec)
    }

    // -- πίσω: από τις εσωτερικές οθόνες στη γονική τους και μετά έξω από την εφαρμογή
    private var backCallback: Any? = null      // OnBackInvokedCallback, άγνωστη κλάση πριν το Android 13

    private fun back() {
        if (Build.VERSION.SDK_INT < 33) return       // εκεί καλείται η onBackPressed
        val inside = Nav.screen != Screen.PLAYER
        if (inside && backCallback == null) {
            val b = OnBackInvokedCallback { go(Nav.parent) }
            onBackInvokedDispatcher.registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, b)
            backCallback = b
        } else if (!inside && backCallback != null) {
            onBackInvokedDispatcher.unregisterOnBackInvokedCallback(backCallback as OnBackInvokedCallback)
            backCallback = null
        }
    }

    @Deprecated("Android 12 και παλαιότερα")
    @Suppress("DEPRECATION")
    @SuppressLint("GestureBackNavigation")
    override fun onBackPressed() = if (Nav.screen != Screen.PLAYER) go(Nav.parent) else super.onBackPressed()

    /** Φυσικό πληκτρολόγιο: Ctrl+Space έναρξη ή διακοπή, όπως στον υπολογιστή. */
    override fun onKeyShortcut(code: Int, e: KeyEvent): Boolean =
        if (code == KeyEvent.KEYCODE_SPACE) { Player.toggle(); true } else super.onKeyShortcut(code, e)

    // -- σύνδεση με τον Player ---------------------------------------------------------
    private val devices = object : AudioDeviceCallback() {
        override fun onAudioDevicesAdded(a: Array<out AudioDeviceInfo>?) { page?.sync() }
        override fun onAudioDevicesRemoved(a: Array<out AudioDeviceInfo>?) { page?.sync() }
    }

    /** Τα πλήκτρα έντασης του κινητού αλλάζουν και τη ρύθμιση που φαίνεται στην οθόνη. */
    private val deviceVolume = object : android.database.ContentObserver(android.os.Handler(android.os.Looper.getMainLooper())) {
        override fun onChange(self: Boolean) { page?.tick() }
    }

    override fun onStart() {
        super.onStart()
        contentResolver.registerContentObserver(android.provider.Settings.System.CONTENT_URI, true, deviceVolume)
        Player.onSpec = { page?.sync(); status() }
        Player.onState = { page?.tick(); status() }
        Player.onError = { if (!isFinishing) ui.tell(it) }
        Player.confirmHigh = { answer -> showOnce { ui.ask(Catalogue.highToneQuestion(), tr("Κατάλαβα", "I understand")) { answer(it) } } }
        Exporter.onChange = { page?.tick() }
        getSystemService(AudioManager::class.java).registerAudioDeviceCallback(devices, null)
        page?.sync()
        status()
    }

    override fun onStop() {
        contentResolver.unregisterContentObserver(deviceVolume)
        page?.leave()
        Player.onSpec = null
        Player.onState = null
        Player.onError = null
        Player.confirmHigh = null
        Exporter.onChange = null
        getSystemService(AudioManager::class.java).unregisterAudioDeviceCallback(devices)
        super.onStop()
    }

    override fun onDestroy() {
        dialog?.dismiss()
        super.onDestroy()
    }

    private fun showOnce(make: () -> AlertDialog) {
        if (dialog?.isShowing != true) dialog = make()
    }

    private fun welcome() = showOnce {
        val body = ui.column(*Catalogue.safety.map { ui.label("•  " + tr(it)) }.toTypedArray())
        body.setPadding(ui.dp(24), ui.dp(12), ui.dp(24), ui.dp(4))
        AlertDialog.Builder(this).setTitle(tr("Πριν ξεκινήσετε", "Before you start"))
            .setView(android.widget.ScrollView(this).apply { addView(body) }).setCancelable(false)
            .setPositiveButton(tr("Κατάλαβα", "I understand")) { _, _ -> Player.prefs.edit().putBoolean("welcome_done", true).apply() }.show()
    }

    /** Η ειδοποίηση έχει το κουμπί διακοπής. Αν ο χρήστης αρνηθεί, ο ήχος παίζει κανονικά χωρίς αυτήν. */
    fun askNotifications() {
        if (Build.VERSION.SDK_INT >= 33 && !Player.prefs.getBoolean("notifications_asked", false) &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            Player.prefs.edit().putBoolean("notifications_asked", true).apply()
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 2)
        }
    }

    override fun onRequestPermissionsResult(code: Int, p: Array<out String>, r: IntArray) {
        super.onRequestPermissionsResult(code, p, r)
        if (Player.playing) PlaybackService.update(this)
    }

    // -- εξαγωγή ---------------------------------------------------------------------
    fun export() {
        val s = Player.spec
        val name = "Tonos ${s.kind}" + (if (s.kind in NOISE_KINDS) "" else " " + num(s.freq).replace(',', '.') + "Hz") + " ${Nav.exportMinutes}min.wav"
        val i = Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("audio/x-wav").putExtra(Intent.EXTRA_TITLE, name)
        try {
            @Suppress("DEPRECATION")
            startActivityForResult(i, 1)
        } catch (_: android.content.ActivityNotFoundException) {
            ui.tell(tr("Αυτή η συσκευή δεν έχει επιλογέα αρχείων.", "This device has no file picker."))
        }
    }

    @Deprecated("Χωρίς AndroidX δεν υπάρχει νεότερος τρόπος")
    @Suppress("DEPRECATION")
    override fun onActivityResult(request: Int, result: Int, data: Intent?) {
        super.onActivityResult(request, result, data)
        val uri = data?.data
        if (request == 1 && result == RESULT_OK && uri != null)
            Exporter.start(this, uri, Player.spec, Nav.exportMinutes, Nav.exportLevel, Nav.exportBits)
    }
}
