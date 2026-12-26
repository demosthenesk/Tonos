"""Η miniaudio δεν διατίθεται για Python 3.4. Εδώ το μέρος της που χρησιμοποιεί το Tonos, πάνω στην PortAudio
(sounddevice), που τρέχει σε Windows XP."""
import enum
import threading
import time

__version__ = "sounddevice"


class Backend(enum.Enum):
    NULL = 0


class SampleFormat(enum.Enum):
    FLOAT32 = 1


_open = 0


def _sd():
    import sounddevice                       # η PortAudio ξεκινά εδώ, όχι στην εκκίνηση του προγράμματος
    return sounddevice


def _host(sd):
    """Το ίδιο σύστημα ήχου για τη λίστα και την αναπαραγωγή: το προεπιλεγμένο της PortAudio (MME στα XP)."""
    apis = sd.query_hostapis()
    return next((a for a in apis if a["default_output_device"] >= 0), None)


class Devices:
    def __init__(self):
        sd = _sd()
        if not _open:                        # η PortAudio βλέπει νέες συσκευές μόνο όταν ξεκινά από την αρχή
            sd._terminate()
            sd._initialize()
        self._api = _host(sd)
        self.backend = self._api["name"] if self._api else "null"

    def get_playbacks(self):
        if not self._api:
            return []
        sd = _sd()
        found = [(i, sd.query_devices(i)) for i in self._api["devices"]]
        return [{"id": i, "name": d["name"]} for i, d in found if d["max_output_channels"] >= 2]


class PlaybackDevice:
    def __init__(self, output_format=None, nchannels=2, sample_rate=48000, buffersize_msec=60, device_id=None,
                 callback_periods=6, backends=None, app_name=""):
        global _open
        self._rate, self._block = sample_rate, int(sample_rate * buffersize_msec / 1000)
        self._gen = self._stream = self._thread = None
        self._run = False
        if backends and Backend.NULL in backends:
            self.backend = "Null"
            return
        sd = _sd()
        api = _host(sd)
        if api is None:
            self.backend = "null"
            return
        self.backend = api["name"]
        self._stream = sd.RawOutputStream(
            samplerate=sample_rate, blocksize=self._block, device=api["default_output_device"] if device_id is None else device_id,
            channels=nchannels, dtype="float32", latency=buffersize_msec * callback_periods / 1000.0, callback=self._fill)
        _open += 1

    def _fill(self, out, frames, when, status):
        out[:] = self._gen.send(frames)

    def start(self, generator):
        self._gen = generator
        if self._stream is not None:
            self._stream.start()
            return
        self._run = True
        self._thread = threading.Thread(target=self._silent, daemon=True)
        self._thread.start()

    def _silent(self):
        due = time.monotonic()
        while self._run:
            self._gen.send(self._block)
            due += self._block / float(self._rate)
            time.sleep(max(0, due - time.monotonic()))

    def close(self):
        global _open
        self._run = False
        if self._thread is not None:
            self._thread.join(2)
            self._thread = None
        stream, self._stream = self._stream, None
        if stream is not None:
            stream.close()
            _open -= 1
