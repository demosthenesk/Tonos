#!/usr/bin/env python3
"""Βγάζει τον κατάλογο, τα κοινά κείμενα και τα δείγματα ελέγχου από τον κώδικα της εφαρμογής του υπολογιστή.

    python3 android/export_data.py            γράφει τα αρχεία
    python3 android/export_data.py --check    1 αν διαφέρουν από τον κώδικα

Έτσι οι δύο εφαρμογές έχουν μία πηγή. Το tests/test_android.py και τα τεστ της Kotlin ελέγχουν ότι συμφωνούν.
"""
import base64
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import numpy as np

from tonos import VERSION, i18n
from tonos import evidence  # noqa: E402
from tonos.presets import (BY_ID, CHAKRA_MORE, CHAKRA_NOTE, DEFAULT_ID, GRADES, INFO_ENTRIES, NOISE_USES, SOURCES, SOURCES_NOTE, USE_NAMES, USE_STATUS, USE_STIMULUS, USES,
                           Preset, all_entries, uses_of)
from tonos.synth import AM, BB, KINDS, MB, PN, PT, WN, Spec, Synth
from tonos.texts import advice, describe, headline, headphone_note, high_tone_question, kind_help, kind_name, out_of_reach, safety_points, use_line, uses_note

ASSET = HERE / "app/src/main/assets/tonos.json"
TEXTS = HERE / "app/src/test/resources/texts.json"
USE_TEXTS = HERE / "app/src/test/resources/uses.json"
SOUND = HERE / "app/src/test/resources/sound.json"


def both(f, *a):
    out = []
    before = i18n.language()
    for lang in ("el", "en"):
        i18n.set_language(lang)
        out.append(f(*a))
    i18n.set_language(before)
    return out


def spec_dict(s):
    return s.to_dict()


def uses(items):
    return [[tag, status, list(refs)] for tag, status, refs in items]


def asset():
    entries = []
    for e in all_entries():
        d = {"id": e.id, "grade": list(e.grade), "finding": list(e.finding), "sources": list(e.sources),
             "gradeNote": list(e.grade_note), "uses": uses(USES[e.id]), "studied": getattr(e, "studied", "")}
        if isinstance(e, Preset):
            d.update(spec=spec_dict(e.spec), claim=list(e.claim), note=list(e.note), carrier=e.carrier)
        else:
            d.update(range=list(e.range), code=e.code, why=list(e.why), sort=e.sort)
        entries.append(d)
    codes = list(KINDS) + sorted({e.code for e in INFO_ENTRIES})
    return {"version": VERSION, "default": DEFAULT_ID,
            "grades": {k: list(v) for k, v in GRADES.items()},
            "sources": {str(k): list(v) for k, v in SOURCES.items()},
            "kinds": {k: both(kind_name, k) for k in codes},
            "kindHelp": {k: both(kind_help, k) for k in KINDS},
            "safety": [list(p) for p in zip(*both(safety_points))],
            "highTone": both(high_tone_question),
            "useNames": {k: list(v) for k, v in USE_NAMES.items()}, "useStatus": {k: list(v) for k, v in USE_STATUS.items()},
            "useStimulus": {k: list(v) for k, v in USE_STIMULUS.items()}, "noiseUses": uses(NOISE_USES),
            "chakraNote": list(CHAKRA_NOTE), "chakraMore": {k: list(v) for k, v in CHAKRA_MORE.items()}, "sourcesNote": list(SOURCES_NOTE),
            "evidence": evidence_page(), "entries": entries}


def specs():
    out = [e.spec for e in all_entries() if isinstance(e, Preset)]
    for f in (0.1, 5, 19.999, 20, 90, 149.9, 150, 440.125, 7999.9, 8000, 15999, 16000, 22000):
        out.append(Spec(PT, f))
    for k in (BB, MB, AM):
        for f in (0.5, 10, 40, 41.5, 300, 1000):
            for c in (20, 250, 1000):
                out += [Spec(k, f, c), Spec(k, f, c, centered=True)]
    for k in KINDS:
        out += [Spec(k, 100, 200, noise="white"), Spec(k, 6.3, 333.333, noise="pink", noise_level=0.5)]
    return out


def texts():
    rows = []
    for s in specs():
        for auto in (False, True):
            el, en = both(lambda: [headline(s), describe(s), *advice(s, auto), out_of_reach(44100), *(headphone_note(s) or ("", ""))])
            rows.append({"spec": spec_dict(s), "auto": auto, "el": el, "en": en, "tones": list(s.tones()),
                         "risk": s.risk(), "low": s.low(), "headphones": s.headphones(), "ceiling": s.ceiling(), "highest": s.highest(), "weights": list(s.weights())})
    return rows


# Ό,τι δεν έχει τυχαιότητα συγκρίνεται δείγμα προς δείγμα: ίδιες εντολές, ίδια μπλοκ, ίδιοι αριθμοί.
SCRIPTS = {
    "tone": [Spec(PT, 440)], "tone-high": [Spec(PT, 12500)], "tone-22k": [Spec(PT, 22000)], "tone-low": [Spec(PT, 5)],
    "binaural": [BY_ID["bb-0.25"].spec, Spec(BB, 10, 340)], "centered": [Spec(BB, 40, 250, centered=True), Spec(BB, 7, 250)],
    "monaural": [Spec(MB, 6, 200)], "modulation": [Spec(AM, 40, 250, depth=0.6), Spec(AM, 800, 250)],
    "change": [Spec(PT, 300), Spec(AM, 30), Spec(BB, 8), Spec(PT, 15000)],
}


def play(script, sr):
    syn = Synth(script[0], 0.25, sr, fade_in=0.02, fade_out=0.03, seed=1)
    syn.start()
    blocks = []
    for i in range(24):
        if i % 5 == 4 and i // 5 + 1 < len(script):
            syn.set_spec(script[i // 5 + 1])
        if i == 6:
            syn.set_amplitude(0.1)
        if i == 16:
            syn.stop()
        blocks.append(syn.render(256))
    return np.concatenate(blocks)


def sound():
    rows = []
    for name, script in SCRIPTS.items():
        for sr in (44100, 48000):
            x = play(script, sr)
            rows.append({"name": name, "rate": sr, "specs": [spec_dict(s) for s in script],
                         "samples": base64.b64encode(x.astype("<f4").tobytes()).decode()})
    syn = Synth(Spec(PT, 1000), 0.5, 48000, fade_in=0.01, fade_out=0.1, seed=1)
    syn.set_timer(0.5)
    syn.start()
    x = np.concatenate([syn.render(512) for _ in range(50)])
    rows.append({"name": "timer", "rate": 48000, "specs": [spec_dict(Spec(PT, 1000))],
                 "samples": base64.b64encode(x.astype("<f4").tobytes()).decode()})
    return rows


def use_texts(spec, entry=None):
    items, studied, found = uses_of(spec, entry)
    return [": ".join(use_line(u, studied)) for u in items] + [uses_note(items, found)]


def use_rows():
    """Τι γράφει το πεδίο «Εφαρμογές»: για κάθε καταχώριση και για ρυθμίσεις χωρίς προεπιλογή."""
    rows = []
    for e in all_entries():
        el, en = both(use_texts, None, e)
        rows.append({"id": e.id, "el": el, "en": en})
    for s in specs():
        el, en = both(use_texts, s)
        rows.append({"spec": spec_dict(s), "el": el, "en": en})
    return rows


def evidence_page():
    """Η σελίδα «Τεκμηρίωση», ίδια με του υπολογιστή."""
    return {"intro": evidence.INTRO, "combinedIntro": evidence.COMBINED_INTRO, "uses": evidence.USES_INFO,
            "grades": [{"code": g, "title": t, "not": n, "entry": e, "example": x, "sources": r, "count": evidence.grade_counts(g)}
                       for g, (t, n, e, x, r) in evidence.GRADE_INFO.items()],
            "combined": [{"entry": e, "text": t, "sources": r} for e, t, r in evidence.COMBINED]}


def dump(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n"


FILES = {ASSET: asset, TEXTS: texts, USE_TEXTS: use_rows}

if __name__ == "__main__":
    if "--check" in sys.argv:
        bad = [p.name for p, f in FILES.items() if not p.exists() or p.read_text(encoding="utf-8") != dump(f())]
        print("διαφέρουν: " + ", ".join(bad) if bad else "συμφωνούν")
        sys.exit(bool(bad))
    for p, f in {**FILES, SOUND: sound}.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(dump(f()), encoding="utf-8")
        print(p.name, p.stat().st_size)
