import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("check_secrets", str(ROOT / "packaging/check_secrets.py"))
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)


def test_source_has_no_secrets():
    assert cs.find(ROOT) == []


def test_finds_keys_passwords_and_git_history(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    (tmp_path / "android-signing").mkdir()
    (tmp_path / "android-signing/password.txt").write_text("abc-secret\n")
    (r / "a.txt").write_text("ok")
    assert cs.find(r) == []
    (r / "x.p12").write_bytes(b"1")
    (r / "notes.md").write_text("the word abc-secret here")
    assert sorted(cs.find(r)) == ["notes.md", "x.p12"]
    (r / "notes.md").unlink()
    git = ["git", "-C", str(r), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    for a in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "1"], ["rm", "-q", "x.p12"], ["commit", "-qm", "2"]):
        subprocess.run(git + a, check=True)
    assert cs.find(r) == ["x.p12 (ιστορικό git)"]


def test_unfinished_wording_stops_publishing(tmp_path):
    (tmp_path / "README.md").write_text("tested")
    assert cs.pending(tmp_path) == []
    (tmp_path / "README.md").write_text("[" + cs.PENDING.decode() + ": x]")
    assert cs.pending(tmp_path) == ["README.md (προσωρινή διατύπωση)"]
