import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
# Οι δοκιμές δεν αγγίζουν ποτέ τις πραγματικές ρυθμίσεις ούτε την κάρτα ήχου.
os.environ["TONOS_CONFIG_DIR"] = tempfile.mkdtemp(prefix="tonos-test-")
os.environ["TONOS_NULL_AUDIO"] = "1"
