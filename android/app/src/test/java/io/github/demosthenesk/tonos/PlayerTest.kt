package io.github.demosthenesk.tonos

import android.app.Application
import android.content.Intent
import android.media.AudioManager
import android.net.Uri
import android.os.Looper
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.shadows.ShadowAlertDialog
import java.io.File

/** Κανόνες αναπαραγωγής και ασφάλειας, στην παλιότερη και σε νεότερη έκδοση. Ο ήχος πηγαίνει σε εικονική έξοδο. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [24, 28, 33, 35])
class PlayerTest {
    private val app: Application get() = RuntimeEnvironment.getApplication()
    private fun idle() = shadowOf(Looper.getMainLooper()).idle()

    @Before fun start() {
        // Το αντικείμενο Player ζει όσο η διεργασία· κάθε τεστ έχει νέα εφαρμογή.
        Player::class.java.getDeclaredField("app").apply { isAccessible = true }.set(null, null)
        Player::class.java.getDeclaredField("interrupted").apply { isAccessible = true }.set(Player, "")
        Player.init(app)
        Player.confirmHigh = null
        Player.onError = null
        Player.load("cat:pt-440")
        Player.setVolume(20)
        Nav.screen = Screen.PLAYER
    }

    @After fun end() {
        Player.stop(fade = 0.0)
        val open = Player::class.java.getDeclaredField("open").apply { isAccessible = true }
        for (i in 1..400) { idle(); if (!open.getBoolean(Player)) break; Thread.sleep(10) }
        assertFalse("το νήμα του ήχου δεν έκλεισε", open.getBoolean(Player))
        idle()
    }

    @Test fun playShowsNotificationAndStops() {
        Player.play()
        idle()
        assertTrue(Player.playing)
        assertEquals(PlaybackService::class.java.name, shadowOf(app).nextStartedService.component!!.className)
        val s = Robolectric.buildService(PlaybackService::class.java, Intent(app, PlaybackService::class.java)).create().startCommand(0, 1)
        val n = shadowOf(s.get()).lastForegroundNotification
        assertNotNull(n)
        assertTrue(n.extras.getString("android.title")!!.contains("440 Hz"))
        assertEquals(1, n.actions.size)
        s.withIntent(Intent(app, PlaybackService::class.java).setAction("stop")).startCommand(0, 2)
        assertFalse(Player.playing)
        s.destroy()
    }

    /** Σήμα βαθμού → εξήγηση του ίδιου βαθμού → φιλτραρισμένος κατάλογος, και πίσω. */
    @Test @Config(sdk = [24, 35], qualifiers = "w360dp-h740dp-xhdpi") fun gradeBadgesOpenTheExplanation() {
        fun views(v: View): List<View> = listOf(v) + if (v is ViewGroup) (0 until v.childCount).flatMap { views(v.getChildAt(it)) } else emptyList()
        Player.load("cat:pt-528")
        for (from in listOf(Screen.PLAYER, Screen.ENTRY)) for (g in listOf("C", "N", "D")) {
            Nav.screen = from
            Nav.entry = "pt-528"
            Robolectric.buildActivity(MainActivity::class.java).use { ctl ->
                val a = ctl.setup().get()
                idle()
                fun shown() = views(a.findViewById(android.R.id.content))
                val badge = shown().filterIsInstance<Button>().first { it.text.toString() == g }
                assertTrue(badge.isFocusable && badge.contentDescription.contains(g) && badge.contentDescription.length > 12)
                badge.performClick()
                idle()
                assertEquals(Screen.EVIDENCE, Nav.screen)
                val scroll = shown().filterIsInstance<android.widget.ScrollView>().last()
                val title = shown().filterIsInstance<android.widget.TextView>().first { it.text.startsWith("$g  ·") }
                val y = IntArray(2).also { title.getLocationInWindow(it) }[1] - IntArray(2).also { scroll.getLocationInWindow(it) }[1]
                assertTrue("$g: $y", y in 0..200)
                val card = title.parent as View
                views(card).filterIsInstance<Button>().single().performClick()
                idle()
                assertEquals(Screen.CATALOGUE, Nav.screen)
                assertEquals(g, Nav.grade)
                val n = Catalogue.entries.count { g in it.grade }
                a.window.decorView.apply {
                    measure(View.MeasureSpec.makeMeasureSpec(width, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(height, View.MeasureSpec.EXACTLY))
                    layout(0, 0, width, height)
                }
                val texts = shown().filterIsInstance<android.widget.TextView>().map { it.text.toString() }
                assertTrue("$from $g $n: $texts", texts.any { it.startsWith("$n ") })
                Nav.grade = ""
            }
        }
    }

    @Test fun headphonesAndCallsStopTheSound() {
        Player.play()
        app.sendBroadcast(Intent(AudioManager.ACTION_AUDIO_BECOMING_NOISY))
        idle()
        assertFalse(Player.playing)
        assertEquals("headphones", Player.interrupted)
        Player.play()
        assertTrue(Player.playing)
        shadowOf(app.getSystemService(AudioManager::class.java)).lastAudioFocusRequest.let { r ->
            (r.listener ?: Player::class.java.getDeclaredField("focus").apply { isAccessible = true }.get(Player) as AudioManager.OnAudioFocusChangeListener)
                .onAudioFocusChange(AudioManager.AUDIOFOCUS_LOSS_TRANSIENT)
        }
        assertFalse(Player.playing)
        assertEquals("focus", Player.interrupted)
    }

    @Test fun highToneNeedsOneConfirmation() {
        var asked = 0
        var yes = false
        Player.confirmHigh = { asked++; it(yes) }
        Player.load("cat:pt-9000")
        Player.play()
        assertFalse(Player.playing)
        yes = true
        Player.play()
        assertTrue(Player.playing)
        assertEquals(2, asked)
        Player.load("cat:pt-18000")
        assertEquals(2, asked)
        assertEquals(18000.0, Player.spec.freq, 0.0)
    }

    @Test fun refusedHighToneKeepsTheOldOneWhilePlaying() {
        Player.confirmHigh = { it(false) }
        Player.play()
        Player.load("cat:pt-9000")
        assertEquals(440.0, Player.spec.freq, 0.0)
        assertTrue(Player.playing)
    }

    @Test fun levels() {
        Player.load("cat:pt-18000")
        Player.setVolume(100)
        Player.setCeiling(-6)
        assertEquals(-30.0, Player.levelDb!!, 1e-9)
        Player.load("cat:pt-9000")
        assertEquals(20, Player.volume)
        assertTrue(Player.volumeReset)
        Player.setVolume(100)
        assertEquals(-18.0, Player.levelDb!!, 1e-9)
        Player.load("cat:pt-440")
        assertEquals(20, Player.volume)
        Player.setVolume(100)
        assertEquals(-6.0, Player.levelDb!!, 1e-9)
    }

    @Test fun phoneVolumeIsShownAndExplained() {
        val am = app.getSystemService(AudioManager::class.java)
        app.getSharedPreferences("tonos", 0).edit().putBoolean("welcome_done", true).apply()
        I18n.lang = "en"
        Player.setDeviceVolume(0)
        assertEquals(0, am.getStreamVolume(AudioManager.STREAM_MUSIC))
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        val a = ctl.get()
        fun shown(t: String) = all(a.window.decorView).filterIsInstance<android.widget.TextView>().any { it.isShown && it.text.contains(t) }
        assertTrue(shown("The phone is at zero"))
        Player.setDeviceVolume(3)
        assertTrue(shown("The phone is set low"))
        Player.setDeviceVolume(Player.deviceMax)
        assertFalse(shown("The phone is"))
        Player.prefs.edit().putBoolean("high_tone_ok", true).apply()
        Player.load("cat:pt-18000")
        Player.setDeviceVolume(3)
        assertFalse("δεν προτείνεται αύξηση σε τόνο που ίσως δεν ακούγεται", shown("The phone is"))
        ctl.pause().stop().destroy()
    }

    @Test fun lowFrequencyBecomesModulation() {
        Player.setFreq(7.83)
        assertEquals(AM, Player.spec.kind)
        assertTrue(Player.auto)
        Player.setFreq(100.0)
        assertEquals(PT, Player.spec.kind)
        Player.setKind(PT)
        Player.setFreq(5.0)
        assertEquals(PT, Player.spec.kind)
        Player.makeAudible()
        assertEquals(AM, Player.spec.kind)
    }

    @Test fun savedThingsSurviveRestart() {
        Player.setFreq(123.456)
        Player.saveUser("Δοκιμή «1»")
        Player.setMinutes(45)
        Player::class.java.getDeclaredField("app").apply { isAccessible = true }.set(null, null)
        Player.setVolumeForTest()
        Player.init(app)
        assertEquals(123.456, Player.spec.freq, 1e-9)
        assertEquals(45, Player.minutes)
        assertEquals("Δοκιμή «1»", Player.userPresets().single().first)
        Player.deleteUser("Δοκιμή «1»")
        assertTrue(Player.userPresets().isEmpty())
    }

    private fun Player.setVolumeForTest() = setVolume(20)

    private fun all(v: View): Sequence<View> = sequence { yield(v); if (v is ViewGroup) for (i in 0 until v.childCount) yieldAll(all(v.getChildAt(i))) }

    @Test fun firstRunTypingRotationAndBack() {
        I18n.lang = "en"
        val ctl = Robolectric.buildActivity(MainActivity::class.java).setup()
        val a = ctl.get()
        idle()
        assertNotNull("μήνυμα ασφάλειας στην πρώτη εκκίνηση", ShadowAlertDialog.getLatestAlertDialog())
        ShadowAlertDialog.getLatestAlertDialog().getButton(-1).performClick()
        idle()
        assertTrue(Player.prefs.getBoolean("welcome_done", false))
        fun views() = all(a.window.decorView)
        views().filterIsInstance<EditText>().first().setText("528,5")
        views().filterIsInstance<Button>().first { it.text == "Play" }.performClick()
        idle()
        assertEquals(528.5, Player.spec.freq, 0.0)
        assertTrue(Player.playing)
        a.go(Screen.INFO)
        ctl.recreate()
        idle()
        assertTrue("η περιστροφή δεν σταματά τον ήχο", Player.playing)
        assertEquals(Screen.INFO, Nav.screen)
        if (android.os.Build.VERSION.SDK_INT < 33) {
            @Suppress("DEPRECATION")
            ctl.get().onBackPressed()
            assertEquals(Screen.SETTINGS, Nav.screen)
        }
        ctl.pause().stop().destroy()
        assertTrue("συνεχίζει με κλειστή οθόνη", Player.playing)
    }

    @Test fun exportWritesAFile() {
        val f = File(app.cacheDir, "t.wav")
        Exporter.start(app, Uri.fromFile(f), Spec(PT, 1000.0), 1, -18, 16)
        for (i in 1..1500) { idle(); if (!Exporter.running) break; Thread.sleep(20) }
        assertEquals("ok", Exporter.result.first)
        assertEquals(44L + 60 * 48000 * 4, f.length())
    }
}
