package io.github.demosthenesk.tonos

import android.graphics.Bitmap
import android.graphics.Canvas
import android.os.Looper
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.ImageView
import android.widget.TextView
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.ParameterizedRobolectricTestRunner
import org.robolectric.Robolectric
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.Locale

/** Όλες οι οθόνες σε δύο γλώσσες και θέματα, σε κινητό, οριζόντια, tablet και με μεγάλα γράμματα. Εικόνες στο build/screens. */
@RunWith(ParameterizedRobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35])
class ScreensTest(private val name: String, private val size: String, private val font: Float) {
    companion object {
        @JvmStatic @ParameterizedRobolectricTestRunner.Parameters(name = "{0}")
        fun sizes() = listOf<Array<Any>>(arrayOf("phone", "w360dp-h740dp-xhdpi", 1f), arrayOf("small-large-text", "w320dp-h600dp-xhdpi", 1.6f),
            arrayOf("landscape", "w740dp-h360dp-land-xhdpi", 1f), arrayOf("tablet", "w1100dp-h760dp-land-hdpi", 1f))
    }

    @Before fun reset() {
        RuntimeEnvironment.setQualifiers("+$size")
        RuntimeEnvironment.setFontScale(font)
        Player.init(RuntimeEnvironment.getApplication())
    }

    private fun all(v: View): Sequence<View> = sequence {
        yield(v)
        if (v is ViewGroup) for (i in 0 until v.childCount) yieldAll(all(v.getChildAt(i)))
    }

    private fun check(where: String, root: View) {
        val shown = all(root).filter { it.isShown && it.width > 0 }.toList()
        for (v in shown) {
            if (v is TextView && v.text.isNotEmpty()) {
                val l = v.layout ?: continue
                for (i in 0 until l.lineCount) assertEquals("$where: κομμένο «${v.text}»", 0, l.getEllipsisCount(i))
                assertTrue("$where: δεν χωρά καθ' ύψος «${v.text}» ${l.height} > ${v.height}",
                    l.height <= v.height - v.compoundPaddingTop - v.compoundPaddingBottom + 1 || v.isSingleLineText())
                if (I18n.lang == "en" && v.text.any { it in '\u0370'..'\u03ff' }) assertTrue("$where: ελληνικά «${v.text}»", v.text.toString() == "Ελληνικά")
            }
            if (v is Button || (v.isClickable && v !is TextView && v !is ImageView)) assertTrue("$where: μικρός στόχος $v",
                v.height >= 48 * v.resources.displayMetrics.density - 1)
        }
    }

    private fun TextView.isSingleLineText() = maxLines == 1

    @Test fun screens() {
        val dir = File("build/screens/$name").apply { mkdirs() }
        Player.prefs.edit().clear().putBoolean("welcome_done", true).putBoolean("high_tone_ok", true).apply()
        val cases = listOf("player" to { Player.load("cat:pt-440"); Nav.screen = Screen.PLAYER },
            "player-beat" to { Player.load("cat:bb-10-340"); Player.setVolume(80) }, "player-high" to { Player.load("cat:pt-18000"); Player.setVolume(80) },
            "player-90" to { Player.load("cat:pt-90") }, "player-uses" to { Player.load("cat:pt-528") }, "player-chakra" to { Player.load("cat:pt-963") }, "player-noise" to { Player.setKind(PN) },
            "player-low" to { Player.load("cat:am-0.1") },
            "catalogue" to { Nav.screen = Screen.CATALOGUE; Nav.search = "" }, "catalogue-90" to { Nav.search = "90" }, "catalogue-chakra" to { Nav.search = "chakra" }, "catalogue-search" to { Nav.search = "12.500" },
            "entry" to { Nav.screen = Screen.ENTRY; Nav.entry = "pt-432" }, "entry-info" to { Nav.entry = "info-vhf" },
            "evidence" to { Nav.screen = Screen.EVIDENCE; Nav.evidenceFrom = Screen.ENTRY; Nav.explain = "" }, "evidence-n" to { Nav.explain = "N" },
            "mine-empty" to { Nav.search = ""; for ((n, _) in Player.userPresets()) Player.deleteUser(n); Nav.screen = Screen.MINE },
            "mine" to { Player.load("cat:bb-10-340"); Player.saveUser("Test 10"); Player.load("cat:pt-12500"); Player.saveUser("Test 12500") },
            "export" to { Nav.screen = Screen.EXPORT }, "settings" to { Nav.screen = Screen.SETTINGS }, "info" to { Nav.screen = Screen.INFO })
        for (lang in listOf("el", "en")) for (theme in listOf("dark", "light")) {
            I18n.lang = lang
            Player.prefs.edit().putString("theme", theme).putString("language", lang).apply()
            Player.setVolume(20)
            for ((n, prepare) in cases) {
                prepare()
                Nav.scroll.clear()
                Robolectric.buildActivity(MainActivity::class.java).use { ctl ->
                    val a = ctl.setup().get()
                    shadowOf(Looper.getMainLooper()).idle()
                    val root = a.findViewById<ViewGroup>(android.R.id.content).getChildAt(0)
                    check("$name $lang $theme $n", root)
                    fun save(v: View, file: String) {
                        val b = Bitmap.createBitmap(v.width, v.height, Bitmap.Config.ARGB_8888)
                        v.draw(Canvas(b))
                        File(dir, "$lang-$theme-$file.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }
                    }
                    save(root, n)
                    // ολόκληρη η σελίδα, για να φαίνονται και όσα είναι πιο κάτω
                    all(root).filterIsInstance<android.widget.ScrollView>().lastOrNull()?.getChildAt(0)
                        ?.takeIf { it.height > root.height && it.height * it.width < 14_000_000 }?.let { save(it, "$n-full") }
                }
            }
        }
    }

    /** Κάθε γράμμα ξαναφορτώνει τα αποτελέσματα. Το πεδίο πρέπει να κρατά την εστίαση ως το τέλος της λέξης. */
    @Test fun searchKeepsFocusWhileTyping() {
        Player.prefs.edit().clear().putBoolean("welcome_done", true).apply()
        I18n.lang = "el"; Nav.screen = Screen.CATALOGUE; Nav.search = ""; Nav.use = ""
        Robolectric.buildActivity(MainActivity::class.java).use { ctl ->
            val a = ctl.setup().get()
            val root = a.findViewById<ViewGroup>(android.R.id.content).getChildAt(0)
            fun settle() {
                shadowOf(Looper.getMainLooper()).idle()
                root.measure(View.MeasureSpec.makeMeasureSpec(root.width, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(root.height, View.MeasureSpec.EXACTLY))
                root.layout(root.left, root.top, root.right, root.bottom)
            }
            settle()
            val field = all(root).filterIsInstance<android.widget.EditText>().first()
            assertTrue("$name: το πληκτρολόγιο δεν ανοίγει μόνο του", !field.hasFocus())
            field.requestFocus()
            for (ch in "chakra") {
                (root.findFocus() as android.widget.EditText).append(ch.toString())
                settle()
                assertTrue("$name: χάθηκε η εστίαση μετά το «$ch»", field.hasFocus())
            }
            assertEquals("chakra", Nav.search)
            assertEquals(7, Catalogue.search(Nav.search).size)
        }
        Nav.search = ""
    }
}
