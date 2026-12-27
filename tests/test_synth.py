"""Φασματικοί έλεγχοι της μηχανής ήχου. Τίποτε δεν ακούγεται."""
import wave

import numpy as np
import pytest

from tonos.output import export_wav
from tonos.synth import (AM, BB, MB, PN, PT, SAMPLE_RATE as SR, WN, KINDS, Spec, Synth, volume_to_amp)


def steady(spec, seconds, amp=1.0, sr=SR):
    """Σταθερό τμήμα, αφού ολοκληρωθεί η έναρξη."""
    s = Synth(spec, amp, sr, seed=1)
    s.start()
    s.render(int(1.6 * sr))
    return s.render(int(seconds * sr)).astype(float)


def peaks(x, count):
    """Συχνότητες των ισχυρότερων κορυφών, με παραβολική παρεμβολή (ακρίβεια πολύ καλύτερη από ένα bin)."""
    pad = 4
    m = np.abs(np.fft.rfft(x * np.hanning(x.size), x.size * pad))
    out = []
    for _ in range(count):
        k = int(m.argmax())
        a, b, c = np.log(m[k - 1:k + 2] + 1e-30)
        out.append((k + 0.5 * (a - c) / (a - 2 * b + c)) * SR / (x.size * pad))
        m[max(0, k - 5 * pad):k + 5 * pad] = 0
    return sorted(out)


@pytest.mark.parametrize("f", [20, 40, 110, 174, 432, 440, 528, 963.5, 1000])
def test_pure_tone_frequency(f):
    x = steady(Spec(PT, f), 4)
    for ch in (0, 1):
        assert peaks(x[:, ch], 1)[0] == pytest.approx(f, abs=0.005)


@pytest.mark.parametrize("f", [0.1, 0.25, 1.5, 7.83])
def test_infrasonic_tone_period(f):
    x = steady(Spec(PT, f), 3 / f)[:, 0]
    # προσαρμογή ημιτόνου ελαχίστων τετραγώνων: το υπόλοιπο πρέπει να είναι αμελητέο
    t = np.arange(x.size) / SR
    a = np.stack([np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)], 1)
    res = x - a @ np.linalg.lstsq(a, x, rcond=None)[0]
    assert np.abs(res).max() < 1e-4


@pytest.mark.parametrize("beat,carrier,centered,left,right", [
    (6, 250, False, 250, 256), (0.25, 250, False, 250, 250.25), (3, 174, False, 174, 177),
    (6, 340, True, 337, 343), (10, 340, True, 335, 345), (16, 340, True, 332, 348),
    (57.3, 373, False, 373, 430.3)])
def test_binaural_channels(beat, carrier, centered, left, right):
    x = steady(Spec(BB, beat, carrier, centered), 4)
    l, r = peaks(x[:, 0], 1)[0], peaks(x[:, 1], 1)[0]
    assert (l, r) == (pytest.approx(left, abs=0.005), pytest.approx(right, abs=0.005))
    # κάθε κανάλι έχει έναν μόνο τόνο: καμία διαρροή του άλλου
    for ch, f in ((0, left), (1, right)):
        t = np.arange(x.shape[0]) / SR
        a = np.stack([np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)], 1)
        res = x[:, ch] - a @ np.linalg.lstsq(a, x[:, ch], rcond=None)[0]
        assert np.abs(res).max() < 1e-3


def test_monaural_beat_has_both_tones_in_each_ear():
    x = steady(Spec(MB, 40, 110, True), 4)
    assert np.array_equal(x[:, 0], x[:, 1])
    assert peaks(x[:, 0], 2) == pytest.approx([90, 130], abs=0.01)


@pytest.mark.parametrize("rate,carrier", [(0.8, 250), (7.83, 250), (40, 1000), (90, 1000)])
def test_am_sidebands_and_rate(rate, carrier):
    x = steady(Spec(AM, rate, carrier), 10)
    assert np.array_equal(x[:, 0], x[:, 1])
    assert peaks(x[:, 0], 3) == pytest.approx([carrier - rate, carrier, carrier + rate], abs=0.02)
    # η περιβάλλουσα (αναλυτικό σήμα) επαναλαμβάνεται με τον ζητούμενο ρυθμό
    m = np.fft.fft(x[:, 0])
    m[m.size // 2:] = 0
    env = np.abs(np.fft.ifft(2 * m))
    assert peaks(env - env.mean(), 1)[0] == pytest.approx(rate, abs=0.02)


def test_am_never_modulates_faster_than_half_the_carrier():
    assert Spec(AM, 1000, 250).clean().tones() == (2000, 2000)


def test_centered_beat_keeps_low_tone_audible():
    assert Spec(BB, 100, 30, True).clean().tones() == (20, 120)


def slope(x, lo=30, hi=10000):
    p = sum(np.abs(np.fft.rfft(b * np.hanning(b.size))) ** 2 for b in x.reshape(-1, 1 << 14))
    f = np.fft.rfftfreq(1 << 14, 1 / SR)
    edges = np.geomspace(lo, hi, 20)
    pts = [(np.sqrt(a * b), p[(f >= a) & (f < b)].mean()) for a, b in zip(edges, edges[1:])]
    lx, ly = np.log2([a for a, _ in pts]), 10 * np.log10([b for _, b in pts])
    return np.polyfit(lx, ly, 1)[0]


def test_noise_spectra():
    n = (1 << 14) * 80 / SR
    assert slope(steady(Spec(WN), n)[:, 0]) == pytest.approx(0, abs=0.2)
    assert slope(steady(Spec(PN), n)[:, 0]) == pytest.approx(-3.01, abs=0.25)


def test_background_noise_keeps_tones():
    x = steady(Spec(BB, 6, 340, True, noise="pink", noise_level=0.3), 4)
    assert peaks(x[:, 0], 1)[0] == pytest.approx(337, abs=0.05)
    assert peaks(x[:, 1], 1)[0] == pytest.approx(343, abs=0.05)


ALL = [Spec(PT, 1000), Spec(PT, 5), Spec(BB, 6), Spec(MB, 10), Spec(AM, 40, 1000), Spec(WN), Spec(PN),
       Spec(BB, 10, 340, True, noise="pink", noise_level=0.5), Spec(AM, 0.8, noise="white", noise_level=0.9)]


@pytest.mark.parametrize("spec", ALL, ids=lambda s: f"{s.kind}-{s.freq}-{s.noise}")
def test_no_clipping_at_full_scale(spec):
    assert np.abs(steady(spec, 5)).max() <= 1.0


def test_random_live_changes_never_clip_or_click():
    """Συνεχείς αλλαγές, και στη μέση άλλων μεταβάσεων: μέσα στα όρια και χωρίς άλμα μεταξύ δειγμάτων."""
    rng = np.random.default_rng(3)
    s = Synth(Spec(PT, 440), 1.0, seed=1)
    s.start()
    out = [s.render(int(1.6 * SR))]
    tonal = [k for k in KINDS if k not in (WN, PN)]
    for _ in range(200):
        s.set_spec(Spec(str(rng.choice(tonal)), float(rng.uniform(0.1, 1000)), float(rng.uniform(20, 1000)),
                        bool(rng.integers(2))))
        s.set_amplitude(float(rng.uniform(0, 1)))
        out.append(s.render(int(rng.integers(64, 9000))))
    x = np.concatenate(out)
    assert np.abs(x).max() <= 1.0
    # Μέγιστη κλίση ημιτόνου 2000 Hz πλήρους πλάτους, συν περιθώριο για τις μεταβάσεις.
    # Ένα πραγματικό κλικ (άλμα φάσης ή πλάτους) θα έφτανε ως το 2.
    assert np.abs(np.diff(x, axis=0)).max() < 2 * np.pi * 2000 / SR * 1.15


def test_frequency_change_is_phase_continuous():
    s = Synth(Spec(PT, 100), 1.0)
    s.start()
    a = s.render(int(1.6 * SR))
    s.set_spec(Spec(PT, 130))
    x = np.concatenate([a[-SR // 2:], s.render(SR)])[:, 0].astype(float)
    # Η δεύτερη διαφορά ημιτόνου 130 Hz φράσσεται από το ω². Ασυνέχεια φάσης ή κλίσης θα την πολλαπλασίαζε.
    assert np.abs(np.diff(x, 2)).max() < (2 * np.pi * 130 / SR) ** 2 * 1.2 + 1e-6
    assert peaks(x[-SR // 2:], 1)[0] == pytest.approx(130, abs=0.05)


def test_fades_are_smooth_and_reach_silence():
    s = Synth(Spec(PT, 200), 1.0)
    s.start()
    on = s.render(2 * SR)[:, 0]
    s.stop()
    off = s.render(2 * SR)[:, 0]
    assert np.abs(on[:SR // 100]).max() < 1e-3
    assert np.abs(on[-SR // 10:]).max() == pytest.approx(1, abs=0.01)
    assert not off[int(1.0 * SR) + 2:].any() and s.idle
    x = np.concatenate([on, off]).astype(float)
    assert np.abs(np.diff(x, 2)).max() < (2 * np.pi * 200 / SR) ** 2 * 1.1 + 1e-6
    env = [np.abs(on[i:i + 480]).max() for i in range(0, on.size, 480)]
    assert all(b >= a - 1e-3 for a, b in zip(env, env[1:]))


def test_restart_during_fade_out_does_not_jump():
    s = Synth(Spec(PT, 50), 1.0)
    s.start()
    x = [s.render(int(1.6 * SR))]
    s.stop()
    x.append(s.render(SR // 2))
    s.start()
    x.append(s.render(2 * SR))
    x = np.concatenate(x)[:, 0]
    assert np.abs(np.diff(x)).max() < 2 * np.pi * 50 / SR * 1.05


@pytest.mark.parametrize("seconds,block", [(60, 2880), (60, 777), (3, 2880), (8, 512)])
def test_timer_ends_on_time(seconds, block):
    s = Synth(Spec(PT, 200), 1.0)
    s.set_timer(seconds)
    s.start()
    x = np.concatenate([s.render(block) for _ in range(int((seconds + 2) * SR / block))])[:, 0]
    last = np.nonzero(x)[0][-1] / SR
    assert s.timer_finished and s.idle
    assert seconds - 0.05 < last <= seconds + 0.001
    assert np.abs(np.diff(x)).max() < 2 * np.pi * 200 / SR * 1.05


def test_block_size_does_not_matter():
    a, b = Synth(Spec(AM, 7.83), 1.0), Synth(Spec(AM, 7.83), 1.0)
    a.start(), b.start()
    x = a.render(96_000)
    y = np.concatenate([b.render(n) for n in [1, 7, 500, 4096, 91_396]])
    assert np.abs(x - y).max() < 1e-6


def test_long_run_keeps_frequency():
    """Μία ώρα αναπαραγωγής: η φάση δεν ξεφεύγει."""
    s = Synth(Spec(BB, 6), 1.0)
    s.start()
    s.render(2 * SR)
    p0 = s._phase.copy()
    s._phase = p0
    for _ in range(3600 * SR // 8000):
        s.render(8000)
    # 250 και 256 Hz επί 3600 s είναι ακέραιος αριθμός κύκλων, άρα η φάση επιστρέφει στην αρχική
    d = np.angle(np.exp(1j * (s._phase - p0)))
    assert np.abs(d).max() < 1e-5


def test_volume_is_capped():
    assert volume_to_amp(100, -12) == pytest.approx(0.251, abs=0.001)
    assert volume_to_amp(500, -12) == volume_to_amp(100, -12)
    assert volume_to_amp(20, -12) < 0.011


def test_garbage_settings_become_valid():
    s = Spec.from_dict({"kind": "??", "freq": "nan", "carrier": 1e9, "noise": 5, "extra": 1})
    assert s == Spec(PT, 440, 1000)
    assert Spec.from_dict([1]) == Spec() and Spec.from_dict(None) == Spec()


@pytest.mark.parametrize("bits", [16, 24])
def test_wav_export(tmp_path, bits):
    p = tmp_path / "δοκιμή.wav"
    assert export_wav(str(p), Spec(BB, 10, 340, True), 6, 0.25, bits)
    with wave.open(str(p)) as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()) == (2, bits // 8, SR, 6 * SR)
        raw = np.frombuffer(w.readframes(6 * SR), np.uint8).reshape(-1, bits // 8)
    v = np.zeros((raw.shape[0], 4), np.uint8)
    v[:, 4 - bits // 8:] = raw
    x = v.view("<i4").reshape(-1, 2) / 2 ** 31
    assert np.abs(x).max() == pytest.approx(0.25, abs=0.001)
    assert np.abs(x[[0, -1]]).max() < 1e-4
    mid = x[2 * SR:4 * SR]
    assert peaks(mid[:, 0], 1)[0] == pytest.approx(335, abs=0.01)
    assert peaks(mid[:, 1], 1)[0] == pytest.approx(345, abs=0.01)


def test_wav_cancel_leaves_nothing(tmp_path):
    p = tmp_path / "x.wav"
    p.write_bytes(b"keep")
    assert not export_wav(str(p), Spec(), 60, 0.1, cancelled=lambda: True)
    assert p.read_bytes() == b"keep" and list(tmp_path.iterdir()) == [p]


HIGH = [1250, 1414, 2828, 5657, 8000, 11200, 12500, 15000, 16000, 18000, 20000, 21000, 22000]


@pytest.mark.parametrize("sr", [44_100, 48_000, 96_000])
@pytest.mark.parametrize("f", HIGH)
def test_high_tones_are_exact_and_clean(f, sr):
    """Σωστή συχνότητα και πλάτος, και τίποτε άλλο στο φάσμα: ούτε αναδίπλωση ούτε είδωλα."""
    x = steady(Spec(PT, f), 2, sr=sr)
    assert np.array_equal(x[:, 0], x[:, 1])
    m = np.abs(np.fft.rfft(x[:, 0] * np.blackman(len(x)))) / (0.42 * len(x) / 2)
    k = int(m.argmax())
    assert k * sr / len(x) == pytest.approx(f, abs=0.5) and m[k] == pytest.approx(1, abs=0.01)
    m[k - 20:k + 20] = 0
    assert 20 * np.log10(m.max()) < -100


def test_tone_above_the_device_limit_is_silent_not_aliased():
    s = Synth(Spec(PT, 1000), 1.0, seed=1)
    s.set_rate(32_000)
    s.start()
    s.render(2 * 32_000)
    s.set_spec(Spec(PT, 18_000))
    s.render(32_000)
    assert s.too_high and not s.render(32_000).any()
    s.set_spec(Spec(PT, 15_000))
    s.render(32_000)
    assert not s.too_high and np.abs(s.render(32_000)).max() == pytest.approx(1, abs=0.01)
    assert Spec(AM, 1000, 1000).highest() == 3000 and Spec(BB, 10, 340).highest() == 350 and Spec(WN).highest() == 0


def test_rate_change_keeps_durations():
    s = Synth(Spec(PT, 200), 1.0)
    s.set_rate(44_100)
    s.set_timer(3)
    s.start()
    x = s.render(5 * 44_100)[:, 0]
    assert 2.95 < np.nonzero(x)[0][-1] / 44_100 <= 3.001


def test_limits_depend_on_the_kind():
    assert Spec(PT, 5e4).clean().freq == 22_000 and Spec(BB, 5e4).clean().freq == 1000
    assert [Spec(PT, f).ceiling() for f in (7999, 8000, 16_000)] == [0, -18, -30]
    assert [Spec(PT, f).risk() for f in (5, 440, 8000, 16_000)] == [2, 0, 1, 2] and Spec(AM, 5).risk() == 0


def test_live_changes_through_the_whole_range_never_clip():
    rng = np.random.default_rng(5)
    s = Synth(Spec(PT, 440), 1.0, 44_100, seed=1)
    s.start()
    for f in rng.uniform(20, 22_000, 100):
        s.set_spec(Spec(PT, float(f)))
        assert np.abs(s.render(int(rng.integers(64, 9000)))).max() <= 1.0
