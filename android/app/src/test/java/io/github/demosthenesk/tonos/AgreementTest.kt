package io.github.demosthenesk.tonos

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.Base64
import kotlin.math.abs

fun loadCatalogue() = Catalogue.load { File("src/main/assets/tonos.json").readText() }
fun resource(name: String) = JSONArray(AgreementTest::class.java.getResource("/$name")!!.readText()).let { a -> (0 until a.length()).map { a.getJSONObject(it) } }

/** Η εφαρμογή Android συμφωνεί με εκείνη του υπολογιστή. Τα δείγματα τα βγάζει το android/export_data.py. */
class AgreementTest {
    init { loadCatalogue() }

    @Test fun textsAndRules() {
        val rows = resource("texts.json")
        assertTrue(rows.size > 200)
        for (r in rows) {
            val s = Spec.fromJson(r.getJSONObject("spec"))
            for (lang in listOf("el", "en")) {
                I18n.lang = lang
                val (text, warn) = advice(s, r.getBoolean("auto"))
                val want = r.getJSONArray(lang)
                assertEquals(want.getString(0), headline(s))
                assertEquals(want.getString(1), describe(s))
                assertEquals("$s", want.getString(2), text)
                assertEquals("$s", want.getBoolean(3), warn)
                assertEquals(want.getString(4), outOfReach(44100))
                assertEquals(want.getString(5) to want.getString(6), headphoneNote(s) ?: ("" to ""))
            }
            assertEquals(r.getInt("risk"), s.risk())
            assertEquals(r.getBoolean("low"), s.low())
            assertEquals(r.getInt("headphones"), s.headphones())
            assertEquals(r.getDouble("ceiling"), s.ceiling(), 0.0)
            assertEquals(r.getDouble("highest"), s.highest(), 1e-9)
            assertEquals(r.getJSONArray("tones").getDouble(1), s.tones().second, 1e-9)
            for (i in 0..5) assertEquals(r.getJSONArray("weights").getDouble(i), s.weights()[i], 1e-12)
        }
    }

    private fun expected(r: JSONObject): FloatArray {
        val b = ByteBuffer.wrap(Base64.getDecoder().decode(r.getString("samples"))).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer()
        return FloatArray(b.remaining()).also { b.get(it) }
    }

    @Test fun samplesMatchTheDesktop() {
        val rows = resource("sound.json")
        assertEquals(19, rows.size)
        for (r in rows) {
            val sr = r.getInt("rate")
            val specs = r.getJSONArray("specs").let { a -> (0 until a.length()).map { Spec.fromJson(a.getJSONObject(it)) } }
            val want = expected(r)
            val got = FloatArray(want.size)
            val timer = r.getString("name") == "timer"
            val syn = if (timer) Synth(specs[0], 0.5, sr, 0.01, 0.1) else Synth(specs[0], 0.25, sr, 0.02, 0.03)
            if (timer) syn.setTimer(0.5)
            syn.start()
            val block = if (timer) 512 else 256
            val buf = FloatArray(2 * block)
            for (i in 0 until want.size / buf.size) {
                if (!timer) {
                    if (i % 5 == 4 && i / 5 + 1 < specs.size) syn.setSpec(specs[i / 5 + 1])
                    if (i == 6) syn.setAmplitude(0.1)
                    if (i == 16) syn.stop()
                }
                syn.render(buf, block)
                buf.copyInto(got, i * buf.size)
            }
            var worst = 0f
            for (i in want.indices) worst = maxOf(worst, abs(want[i] - got[i]))
            println("${r.getString("name")} $sr: μέγιστη διαφορά $worst")
            assertTrue("${r.getString("name")} $sr: $worst", worst < 2e-7f)
            assertTrue(want.maxOf { abs(it) } > 0.05f)
        }
    }

    @Test fun catalogue() {
        assertEquals(105, Catalogue.entries.size)
        assertEquals(85, Catalogue.entries.count { it.spec != null })
        for (e in Catalogue.entries) {
            assertTrue(e.sources.all { it in Catalogue.sources })
            assertEquals(2, e.finding.size)
            assertTrue(e.spec != null || e.why.size == 2)
        }
        I18n.lang = "el"
        assertEquals(listOf("pt-12500"), Catalogue.search("12.500").map { it.id })
        assertTrue(Catalogue.search("ΎΠΝΟΣ").isNotEmpty())
        assertFalse(Catalogue.search("40").any { it.spec?.freq == 340.0 })
        assertEquals(20, Catalogue.search("", kind = "info").size)
        assertTrue(Catalogue.search("40hz").isNotEmpty())
        assertTrue(Catalogue.search("", band = 4).all { it.sort >= 16_000 })
        assertTrue(Catalogue.search("", grade = "D").all { "D" in it.grade })
        assertEquals(emptyList<Entry>(), Catalogue.search("δενυπάρχει"))
    }

    /** Το πεδίο «Εφαρμογές» γράφει ό,τι και στον υπολογιστή, για κάθε καταχώριση και για δικές μας ρυθμίσεις. */
    @Test fun uses() {
        val rows = JSONArray(javaClass.getResource("/uses.json")!!.readText())
        assertTrue(rows.length() > 200)
        for (i in 0 until rows.length()) {
            val r = rows.getJSONObject(i)
            val e = r.optString("id").takeIf { it.isNotEmpty() }?.let { Catalogue.byId.getValue(it) }
            for (lang in listOf("el", "en")) {
                I18n.lang = lang
                val u = Catalogue.usesOf(r.optJSONObject("spec")?.let(Spec::fromJson), e)
                val got = u.list.map { useLine(it, u.studied).let { (a, b) -> "$a: $b" } } + usesNote(u)
                val want = r.getJSONArray(lang)
                assertEquals((0 until want.length()).map { want.getString(it) }, got)
            }
        }
        I18n.lang = "el"
        assertEquals(setOf("pt-852"), Catalogue.search("", use = "intuition").map { it.id }.toSet())
        assertTrue("αναζήτηση στην άλλη γλώσσα", Catalogue.search("intuition").any { it.id == "pt-852" })
    }

    /** Κάθε βαθμός έχει εξήγηση, και τα πλήθη είναι ίδια με του υπολογιστή και με το φίλτρο του καταλόγου. */
    @Test fun grades() {
        val rows = JSONObject(java.io.File("src/main/assets/tonos.json").readText()).getJSONObject("evidence").getJSONArray("grades")
        assertEquals(Catalogue.entries.flatMap { it.grade }.toSet(), Catalogue.gradeInfo.map { it.code }.toSet())
        for ((i, g) in Catalogue.gradeInfo.withIndex()) {
            val want = rows.getJSONObject(i).getJSONArray("count")
            val found = Catalogue.search("", grade = g.code)
            assertEquals(want.getInt(0), found.size)
            assertEquals(want.getInt(1), found.count { it.spec != null })
            assertTrue(g.code in Catalogue.byId.getValue(g.entry).grade)
        }
    }

    @Test fun numbers() {
        for ((t, v) in listOf("7,83" to 7.83, "7.83" to 7.83, "12.500" to 12500.0, "12,500" to 12500.0, "1.000" to 1000.0, "0,1" to 0.1,
            "22000" to 22000.0, "0.125" to 0.125, "7.830" to 7830.0, " 5 " to 5.0)) assertEquals(t, v, parseFrequency(t, FREQ_MAX)!!, 1e-9)
        assertEquals(12.5, parseFrequency("12.500", RATE_MAX)!!, 1e-9)
        for (t in listOf("", ".", "1.2.3", "abc", "-5", "1e3")) assertNull(t, parseFrequency(t, FREQ_MAX))
        I18n.lang = "el"
        assertEquals("7,83 Hz", hz(7.83))
        assertEquals("22000 Hz", hz(22000.0))
        assertEquals("10 Hz", hz(10.0))
        assertEquals("0,1 Hz", hz(0.1))
    }
}
