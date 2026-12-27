"""Προεπιλογές, ελεγκτής και διεπαφή. Η έξοδος ήχου είναι εικονική: δεν ακούγεται τίποτε."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from tonos.qt import QApplication, QEventLoop, QLabel, QPushButton, QTimer, Qt, shiboken
try:
    from PySide6.QtTest import QTest
except ImportError:
    from PySide2.QtTest import QTest

from tonos import i18n, presets
from tonos.controller import Controller, Settings
from tonos.presets import BY_ID, GRADES, PRESETS, SOURCES
from tonos.synth import AM, BB, MB, PN, PT, Spec
from tonos.ui.main_window import MainWindow


@pytest.fixture(scope="session")
def app():
    a = QApplication.instance() or QApplication([])
    a.setStyle("Fusion")
    return a


@pytest.fixture
def ctl(app, tmp_path, monkeypatch):
    monkeypatch.setenv("TONOS_CONFIG_DIR", str(tmp_path / "ρυθμίσεις"))
    s = Settings()
    s.set("language", "el")
    c = Controller(s, null_audio=True)
    yield c
    c.shutdown()


@pytest.fixture
def win(ctl):
    w = MainWindow(ctl)
    w.show()
    w.activateWindow()
    yield w
    w.close()
    shiboken.delete(w)


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


# -- προεπιλογές
def test_presets_are_valid_and_sourced():
    assert len(BY_ID) == len(PRESETS)
    for e in presets.all_entries():
        assert e.grade and set(e.grade) <= set(GRADES)
        assert set(e.sources) <= set(SOURCES)
        assert e.sources or e.grade == ("Ø",)
    for p in PRESETS:
        assert p.spec == p.spec.clean()
        assert p.spec.kind != PT or p.spec.freq >= 20, "προεπιλογή που δεν ακούγεται"
        assert (p.carrier in ("source", "app")) == (p.spec.kind in (BB, MB, AM)), p.id


@pytest.mark.parametrize("id,tones", [
    ("bb-6-340", (337, 343)), ("bb-10-340", (335, 345)), ("bb-16-340", (332, 348)), ("bb-6-250", (250, 256)),
    ("bb-3-174", (174, 177)), ("bb-40-creative", (320, 360)), ("mb-6", (107, 113)), ("mb-10", (105, 115)),
    ("mb-40", (90, 130)), ("bb-4.53", (373, 377.53))])
def test_study_protocols(id, tones):
    assert BY_ID[id].spec.tones() == pytest.approx(tones)


def test_source_corrections_are_present():
    assert "πολλαπλών συγκρίσεων" in BY_ID["bb-10-340"].finding[0]
    assert "multiple comparisons" in BY_ID["bb-10-340"].finding[1]
    assert "p = 0,05" in BY_ID["pt-432"].finding[0] and "p = 0.05" in BY_ID["pt-432"].finding[1]


# -- ελεγκτής
def test_low_custom_frequency_becomes_audible_and_back(ctl):
    ctl.edit(freq=7.83)
    assert (ctl.spec.kind, ctl.spec.freq, ctl.spec.carrier, ctl.auto) == (AM, 7.83, 250, True)
    ctl.edit(freq=50)
    assert (ctl.spec.kind, ctl.auto) == (PT, False)


def test_explicit_pure_tone_is_respected(ctl):
    ctl.edit(kind=PT)
    ctl.edit(freq=5)
    assert ctl.spec.kind == PT
    ctl.make_audible()
    assert ctl.spec.kind == AM


def test_beat_rate_above_20_stays_a_beat(ctl):
    ctl.load("cat", "bb-16-340")
    ctl.edit(freq=40)
    assert ctl.spec.kind == BB and ctl.preset is None


def test_play_change_stop(ctl):
    ctl.play()
    wait(700)
    assert ctl.state == "playing" and ctl.synth.level > 0 and ctl.synth.remaining < 15 * 60
    ctl.edit(kind=BB)
    ctl.set_volume(0)
    wait(500)
    assert ctl.synth.level == 0 and ctl.state == "playing"
    ctl.stop()
    assert ctl.state == "stopping"
    wait(1200)
    assert ctl.state == "stopped"
    wait(1300)
    assert not ctl.output.is_open and not ctl.timer.isActive()


def test_process_exits_even_while_playing():
    code = ("import time; from tonos.output import Output; from tonos.synth import Synth; "
            "o = Output(Synth(), null=True); o.start(); time.sleep(0.3)")
    assert subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).parent.parent, timeout=15).returncode == 0


def test_settings_survive_restart_but_volume_does_not(ctl):
    ctl.edit(freq=123.456)
    ctl.save_user("Δοκιμή")
    ctl.set_volume(90)
    ctl.set_minutes(40)
    again = Controller(Settings(), null_audio=True)
    assert again.spec.freq == 123.456 and again.minutes == 40 and again.volume == 20
    assert again.user_spec("Δοκιμή") == ctl.spec
    again.delete_user("Δοκιμή")
    assert Settings().get("user_presets") == []


def test_damaged_settings_are_kept_aside(tmp_path):
    p = tmp_path / "settings.json"
    p.write_text("{not json", encoding="utf-8")
    assert Settings(p).data == {}
    assert (tmp_path / "settings.damaged.json").read_text(encoding="utf-8") == "{not json"


def test_hostile_settings_do_not_crash(app, tmp_path):
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"last_spec": {"freq": "x"}, "user_presets": [1, {"name": 3}, {"name": "ok"}],
                             "timer_minutes": -4, "ceiling_db": 99, "theme": "?", "language": "xx",
                             "export_minutes": "?"}), encoding="utf-8")
    c = Controller(Settings(p), null_audio=True)
    w = MainWindow(c)
    assert (c.ceiling, c.minutes, len(c.user_presets)) == (-12, 0, 1)
    w.close()


def test_export_runs_in_background(ctl, tmp_path):
    path = tmp_path / "ήχος.wav"
    ctl.start_export(str(path), 1, -18, 24)
    t = time.monotonic()
    while ctl.export and time.monotonic() - t < 30:
        wait(50)
    assert ctl.export_result == ("ok", str(path))
    assert path.stat().st_size == 44 + 60 * 48_000 * 6


def test_export_error_is_reported(ctl):
    ctl.start_export("/δεν/υπάρχει/x.wav", 1, -18, 24)
    while ctl.export:
        wait(50)
    assert ctl.export_result[0] == "error"


# -- διεπαφή
def type_into(spin, text):
    spin.setFocus()
    spin.selectAll()
    QTest.keyClicks(spin, text)
    QTest.keyClick(spin, Qt.Key_Return)


@pytest.mark.parametrize("lang", ["el", "en"])
@pytest.mark.parametrize("text,value", [("7,83", 7.83), ("7.83", 7.83), ("0,1", 0.1), ("0.05", 0.1), ("5000", 5000),
                                        ("1.000", 1000), ("1,000", 1000), ("528", 528), ("432.125", 432.125),
                                        ("12.500", 12500), ("12,500", 12500), ("22.000", 22000), ("99999", 22000),
                                        ("1.414", 1.414), ("12500,5", 12500.5)])
def test_custom_field_accepts_both_separators(win, ctl, lang, text, value):
    i18n.set_language(lang)
    win.build()
    type_into(win.pages["player"].freq, text)
    assert ctl.spec.freq == value


def test_typing_does_not_pass_through_intermediate_values(win, ctl):
    seen = []
    ctl.specChanged.connect(lambda: seen.append(ctl.spec.freq))
    type_into(win.pages["player"].freq, "100")
    assert set(seen) == {100}


def test_language_switch_keeps_sound_and_page(win, ctl):
    ctl.play()
    wait(500)
    device, played = ctl.output._dev, ctl.synth.played
    win.go("settings")
    page = win.pages["settings"]
    page.lang.setCurrentIndex(page.lang.findData("en"))
    page.lang.activated.emit(page.lang.currentIndex())
    wait(500)
    assert ctl.output._dev is device and ctl.state == "playing" and ctl.synth.played > played
    assert win.current == "settings" and win.nav["player"][0].text().strip() == "Player"
    assert Settings().get("language") == "en"
    greek = [w.text() for w in win.findChildren(QLabel) + win.findChildren(QPushButton)
             if any("\u0370" <= c <= "\u03ff" for c in w.text())]
    assert greek == []


def test_rebuild_does_not_starve_the_audio_thread(win, ctl):
    """Ο buffer της εξόδου χωρά 0,36 s. Μεγαλύτερο κενό στην τροφοδοσία θα ακουγόταν ως διακοπή."""
    beats, render = [], ctl.synth.render

    def spy(n):
        beats.append(time.monotonic())
        return render(n)
    ctl.synth.render = spy
    ctl.play()
    wait(300)
    for i in range(6):
        i18n.set_language("en" if i % 2 else "el")
        ctl.settings.set("theme", "light" if i % 3 else "dark")
        win.build()
        wait(100)
    gaps = [b - a for a, b in zip(beats, beats[1:])]
    assert max(gaps) < 0.25, max(gaps)


def test_catalogue_search_and_open(win, ctl):
    p = win.pages["catalogue"]
    p.search.setText("40")
    names = [p.list.item(i).text().split("\n")[0] for i in range(p.list.count())]
    assert "40 Hz" in names and "340 Hz" not in names
    for q in ("ύπνος", "υπνος", "ΎΠΝΟΥ", "40Hz", "0,25", "0.25"):
        p.search.setText(q)
        assert p.list.count() > 0, q
    p.search.setText("schumann")
    assert p.list.count() == 1 and not p.load_button.isVisibleTo(p)
    p._load()
    assert ctl.preset == ("cat", "pt-440")      # μη ηχητική καταχώριση: δεν φορτώνεται
    p.search.setText("")
    p.grade.setCurrentIndex(p.grade.findData("N"))
    p.fill()
    assert all("N" in p.entries[p.list.item(i).data(Qt.UserRole)].grade for i in range(p.list.count()))


def test_every_preset_loads_in_the_player(win, ctl):
    player = win.pages["player"]
    for p in PRESETS:
        ctl.load("cat", p.id)
        assert ctl.spec == p.spec and player.freq.value() == p.spec.freq
        assert player.preset_combo.currentData() is not None
        assert tuple(player.preset_combo.currentData()) == ("cat", p.id)


def test_noise_disables_frequency(win, ctl):
    ctl.edit(kind=PN)
    assert not win.pages["player"].freq.isEnabled()
    assert Spec(PN).clean().weights().sum() == 1


def test_escape_stops(win, ctl):
    ctl.play()
    wait(200)
    QTest.keyClick(win, Qt.Key_Escape)
    assert not ctl.synth.gate


@pytest.fixture
def portable(tmp_path, monkeypatch):
    """Σαν να τρέχει το .exe στα Windows, από φάκελο με ελληνικά και κενό στο όνομα."""
    from tonos import controller
    monkeypatch.delenv("TONOS_CONFIG_DIR")
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    monkeypatch.setattr(controller.sys, "platform", "win32")
    exe = tmp_path / "Φορητά εργαλεία" / "Tonos.exe"
    exe.parent.mkdir()
    monkeypatch.setattr(controller.sys, "executable", str(exe))
    monkeypatch.setattr(controller.sys, "frozen", True, raising=False)
    monkeypatch.setattr(controller.sys, "_MEIPASS", str(tmp_path / "unpacked"), raising=False)
    return exe.parent


def test_portable_exe_keeps_everything_beside_itself(app, portable, tmp_path, monkeypatch):
    from tonos import controller
    from tonos.ui.style import stylesheet
    data = portable / "Tonos-data"
    assert controller.config_dir() == data and controller.can_save(data)
    assert list(data.iterdir()) == []
    Settings().set("language", "el")
    stylesheet("dark")
    assert [p.name for p in data.iterdir()] == ["settings.json"]
    assert not (tmp_path / "appdata").exists()
    moved = portable.rename(tmp_path / "E")
    monkeypatch.setattr(controller.sys, "executable", str(moved / "Tonos.exe"))
    assert Settings().get("language") == "el"
    monkeypatch.delattr(controller.sys, "frozen")                             # από τον κώδικα δεν αλλάζει τίποτε
    assert controller.config_dir() == tmp_path / "appdata" / "Tonos"


def test_portable_exe_in_read_only_folder(app, portable, tmp_path):
    from tonos import controller
    from tonos.ui.pages import SettingsPage, not_saved_text
    (portable / "Tonos-data").write_text("")                                  # εκεί δεν γίνεται να γραφτεί
    assert not controller.can_save(controller.config_dir())
    c = Controller(null_audio=True)
    try:
        assert c.settings.set("theme", "light") is False
        page = SettingsPage(c, "dark")
        assert not_saved_text() in [w.text() for w in page.findChildren(QLabel)]
        assert page.folder.text() == str(portable / "Tonos-data")
    finally:
        c.shutdown()
    assert not (tmp_path / "appdata").exists()


@pytest.mark.parametrize("answer", [True, False])
def test_old_settings_are_offered_once_and_kept(app, portable, tmp_path, monkeypatch, answer):
    from tonos import controller
    from tonos.ui import pages
    old = tmp_path / "appdata" / "Tonos" / "settings.json"
    old.parent.mkdir(parents=True)
    old.write_text(json.dumps({"language": "en", "user_presets": [{"name": "α"}]}), encoding="utf-8")
    before = old.read_bytes()
    monkeypatch.setattr(pages, "ask", lambda *a, **k: answer)
    pages.offer_import(Settings(), controller.old_settings())
    assert Settings().get("language") == ("en" if answer else None)
    assert controller.old_settings() is None                                  # δεν ξαναρωτά
    assert old.read_bytes() == before


class NullWriter:
    """Ό,τι βάζει η παλιά PyInstaller στο sys.stderr όταν δεν υπάρχει κονσόλα."""
    softspace = 0
    encoding = "UTF-8"

    def write(*args):
        pass

    def flush(*args):
        pass


class BadFile(NullWriter):
    def __init__(self, number):
        self.number = number

    def fileno(self):
        if self.number is None:
            raise OSError("closed")
        return self.number

    def write(*args):
        raise OSError("closed")


@pytest.mark.parametrize("stream", [None, NullWriter(), BadFile(None), BadFile(-1), BadFile(-2)])
@pytest.mark.parametrize("fails", [False, True])
def test_launcher_without_console(stream, fails, tmp_path, monkeypatch):
    import faulthandler
    import runpy
    import tonos.app

    def main():
        if fails:
            raise RuntimeError("δοκιμαστικό σφάλμα")
        return 0

    was_on = faulthandler.is_enabled()
    monkeypatch.setattr(tonos.app, "main", main)
    monkeypatch.setattr(sys, "argv", ["Tonos.exe", "--self-test"])
    monkeypatch.setattr(sys, "executable", str(tmp_path / "Tonos.exe"))
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    monkeypatch.setattr(sys, "stdout", stream)
    monkeypatch.setattr(sys, "stderr", stream)
    launcher = Path(__file__).parent.parent / "packaging/launch.py"
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(str(launcher))
    monkeypatch.undo()
    if was_on:
        faulthandler.enable(sys.__stderr__)
    assert stop.value.code == int(fails)
    error = tmp_path / "Tonos-error.txt"
    assert error.exists() == fails
    assert not fails or "δοκιμαστικό σφάλμα" in error.read_text(encoding="utf-8")


# Τρέχει ολόκληρο το πρόγραμμα και κάνει κάτι όσο φαίνεται ένα μήνυμα.
WHILE_OPEN = """
import os, signal, sys
from tonos.qt import QApplication, QMessageBox, QTimer
from tonos.ui import pages
from tonos.app import main
cls = {dialog}
show = cls.exec

def shown(self):
    app = QApplication.instance()
    win = self.parent()
    QTimer.singleShot(400, lambda: {action})
    return show(self)

cls.exec = shown
{more}
sys.exit(main(["--null-audio"]))
"""


def run_program(folder, dialog, action, more="", **env):
    code = WHILE_OPEN.format(dialog=dialog, action=action, more=more)
    env = dict(os.environ, TONOS_CONFIG_DIR=str(folder), **env)
    assert subprocess.call([sys.executable, "-c", code], cwd=str(Path(__file__).parent.parent), env=env, timeout=20) == 0
    saved = folder / "settings.json"
    return json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else {}


SIGTERM = "os.kill(os.getpid(), signal.SIGTERM)"
if sys.platform == "win32":
    SIGTERM = "signal.getsignal(signal.SIGTERM)()"


@pytest.mark.parametrize("name, action, done", [
    ("close", "win.close()", None),
    ("quit", "app.quit()", None),
    ("signal", SIGTERM, None),
    ("reject", "(self.reject(), QTimer.singleShot(400, win.close))", None),
    ("accept", "(self.accept(), QTimer.singleShot(400, win.close))", True),
])
def test_closing_during_the_first_message_ends_the_process(name, action, done, tmp_path):
    assert run_program(tmp_path, "pages.Welcome", action).get("welcome_done") == done


@pytest.mark.parametrize("action", ["win.close()", "app.quit()", SIGTERM])
def test_closing_during_a_question_ends_the_process(action, tmp_path):
    (tmp_path / "settings.json").write_text('{"welcome_done": true, "language": "el"}', encoding="utf-8")
    more = """
from tonos.ui.main_window import MainWindow
real = MainWindow.showEvent
def show_event(self, e):
    real(self, e)
    self.ctl.play()
    QTimer.singleShot(600, lambda: pages.ask(self, "?", "ναι"))
MainWindow.showEvent = show_event
"""
    assert run_program(tmp_path, "QMessageBox", action, more) == {"welcome_done": True, "language": "el"}


def test_sigterm_during_wav_export_does_not_wait_for_an_answer(tmp_path):
    (tmp_path / "settings.json").write_text('{"welcome_done": true}', encoding="utf-8")
    more = """
from tonos.ui.main_window import MainWindow
real = MainWindow.showEvent
def show_event(self, e):
    real(self, e)
    self.ctl.start_export(%r, 60, -20, 16)
    QTimer.singleShot(300, self.close)
MainWindow.showEvent = show_event
""" % str(tmp_path / "x.wav")
    run_program(tmp_path, "QMessageBox", SIGTERM, more)
    assert not [p.name for p in tmp_path.iterdir() if "wav" in p.name]                  # ούτε μισό αρχείο


def test_closing_during_the_import_question_asks_again_next_time(app, portable, tmp_path, monkeypatch):
    from tonos import controller
    from tonos.ui import pages
    old = tmp_path / "appdata" / "Tonos" / "settings.json"
    old.parent.mkdir(parents=True)
    old.write_text(json.dumps({"language": "en"}), encoding="utf-8")
    monkeypatch.setattr(pages, "ask", lambda *a, **k: None)
    assert not pages.offer_import(Settings(), controller.old_settings())
    assert controller.old_settings() == {"language": "en"}


# -- υψηλές συχνότητες
def test_every_catalogue_tone_above_1000_is_present():
    tones = {p.spec.freq for p in PRESETS if p.spec.kind == PT and p.spec.freq > 1000}
    assert tones == {1250, 1414, 1600, 2000, 2500, 2828, 3000, 3150, 3200, 4000, 5000, 5657, 6000, 6300, 6400, 8000,
                     9000, 10000, 11200, 12000, 12500, 14000, 15000, 16000, 17000, 18000, 19000, 20000, 21000, 22000}
    assert sum(e.sort > 1000 for e in presets.INFO_ENTRIES) == 9


def test_beat_rate_field_stops_at_1000(win, ctl):
    ctl.load("cat", "bb-16-340")
    field = win.pages["player"].freq
    type_into(field, "5000")
    assert ctl.spec.freq == 1000 and ctl.spec.kind == BB
    type_into(field, "12.500")                # εδώ δεν μπορεί να σημαίνει 12500
    assert ctl.spec.freq == 12.5


def test_high_value_after_an_automatic_beat_is_a_tone(win, ctl):
    field = win.pages["player"].freq
    type_into(field, "7,83")
    assert ctl.auto
    type_into(field, "9000")
    assert (ctl.spec.kind, ctl.spec.freq, ctl.auto) == (PT, 9000, False)


def test_level_limit_cannot_be_bypassed(ctl):
    ctl.set_ceiling(-6)
    ctl.set_volume(100)
    assert ctl.level_db == pytest.approx(-6)
    for freq, limit in ((8000, -18), (15999, -18), (16000, -30), (22000, -30)):
        ctl.edit(freq=freq)
        ctl.set_volume(100)
        assert ctl.level_db == pytest.approx(limit)
        assert ctl.synth._amp == ctl.amplitude


@pytest.mark.parametrize("silent,audible", [(18000, 440), (18000, 9000), (9000, 3000)])
def test_leaving_an_inaudible_tone_resets_the_volume(win, ctl, silent, audible):
    ctl.edit(freq=silent)
    ctl.set_volume(100)
    ctl.edit(freq=audible)
    page = win.pages["player"]
    assert ctl.volume == 20 and page.volume.value() == 20 and "20%" in page.volume_warn.text()
    assert ctl.synth._amp == ctl.amplitude < 0.011
    ctl.set_volume(30)
    assert "20%" not in page.volume_warn.text()
    ctl.edit(freq=audible + 1)
    assert ctl.volume == 30


def test_first_high_tone_asks_once(ctl):
    asked, answer = [], [False]
    ctl.confirm_high = lambda: asked.append(1) or answer[0]
    ctl.edit(freq=12000)
    ctl.play()
    assert ctl.state == "stopped" and len(asked) == 1
    ctl.edit(freq=440)
    ctl.play()
    ctl.edit(freq=12000)
    assert ctl.spec.freq == 440 and ctl.state == "playing" and len(asked) == 2      # συνεχίζει ό,τι έπαιζε
    ctl.load("cat", "pt-12000")
    assert ctl.spec.freq == 440 and len(asked) == 3
    answer[0] = True
    ctl.load("cat", "pt-12000")
    ctl.edit(freq=17000)
    assert ctl.spec.freq == 17000 and len(asked) == 4 and Settings().get("high_tone_ok") is True


def test_refused_high_tone_returns_the_field(win, ctl):
    ctl.play()
    ctl.confirm_high = lambda: False
    type_into(win.pages["player"].freq, "12000")
    assert ctl.spec.freq == 440 and win.pages["player"].freq.value() == 440


def test_wav_of_a_high_tone_keeps_the_limit(ctl):
    ctl.edit(freq=18000)
    ctl.start_export("/δεν/υπάρχει/x.wav", 1, -12, 24)
    amplitude = ctl.export.args[2]
    while ctl.export:
        wait(20)
    assert amplitude == pytest.approx(10 ** (-30 / 20))


def test_output_uses_the_rate_of_the_device(win, ctl, monkeypatch):
    from tonos import output
    monkeypatch.setattr(output, "native_rate", lambda dev: 32000)
    ctl.settings.set("high_tone_ok", True)
    ctl.edit(freq=17000)
    ctl.play()
    page = win.pages["player"]
    wait(400)
    assert ctl.synth.sr == 32000 and ctl.synth.too_high and ctl.synth.level == 0
    assert "32000 Hz" in page.advice.text() and "Παίζει" not in page.state_label.text()
    ctl.edit(freq=1000)
    wait(2000)
    assert not ctl.synth.too_high and ctl.synth.level > 0 and "32000" not in page.advice.text()


def test_catalogue_bands_and_thousands(win):
    p = win.pages["catalogue"]
    p.search.setText("12.500")
    assert [p.entries[p.list.item(i).data(Qt.UserRole)].id for i in range(p.list.count())] == ["pt-12500"]
    p.search.setText("")
    seen = set()
    for i in range(1, p.band.count()):
        p.band.setCurrentIndex(i)
        p.fill()
        assert p.list.count()
        seen |= {p.entries[p.list.item(k).data(Qt.UserRole)].id for k in range(p.list.count())}
    assert len(seen) == len(p.entries)


def test_settings_of_1_0_3_open(app, tmp_path):
    p = tmp_path / "settings.json"
    spec = {"kind": "BB", "freq": 6.0, "carrier": 250.0, "centered": False, "depth": 1.0, "noise": "none",
            "noise_level": 0.3}
    p.write_text(json.dumps({"language": "el", "theme": "light", "welcome_done": True, "ceiling_db": -18,
                             "timer_minutes": 30, "last_spec": spec, "user_presets": [{"name": "α", "spec": spec}]}),
                 encoding="utf-8")
    c = Controller(Settings(p), null_audio=True)
    w = MainWindow(c)
    assert c.spec == c.user_spec("α") == Spec(BB, 6) and (c.ceiling, c.minutes) == (-18, 30)
    w.close()
