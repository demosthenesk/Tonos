"""Όσα χρησιμοποιεί το Tonos και λείπουν από την Python 3.4 και τη NumPy 1.15 (μόνο στο πακέτο για Windows XP)."""
import os
import pathlib

import numpy as np

_mkdir = pathlib.Path.mkdir


def _new_mkdir(self, mode=0o777, parents=False, exist_ok=False):
    try:
        _mkdir(self, mode, parents)
    except FileExistsError:
        if not exist_ok or not self.is_dir():
            raise


def _read_text(self, encoding=None, errors=None):
    with self.open("r", encoding=encoding, errors=errors) as f:
        return f.read()


def _write_text(self, data, encoding=None, errors=None):
    with self.open("w", encoding=encoding, errors=errors) as f:
        return f.write(data)


def _write_bytes(self, data):
    with self.open("wb") as f:
        return f.write(data)


pathlib.Path.mkdir = _new_mkdir
pathlib.Path.write_bytes = _write_bytes
pathlib.Path.read_text = _read_text
pathlib.Path.write_text = _write_text
pathlib.Path.home = classmethod(lambda cls: cls(os.path.expanduser("~")))


def _accept_paths(function):
    """Από την Python 3.6 οι συναρτήσεις του os δέχονται και Path."""
    return lambda *args, **kw: function(*[str(a) if isinstance(a, pathlib.PurePath) else a for a in args], **kw)


for _name in ("replace", "remove", "makedirs", "access"):
    setattr(os, _name, _accept_paths(getattr(os, _name)))


class _Generator:
    """Το μέρος του numpy.random.Generator που χρησιμοποιεί το πρόγραμμα, πάνω στον παλιότερο RandomState."""

    def __init__(self, seed=None):
        self._r = np.random.RandomState(seed)

    def random(self, size=None):
        return self._r.random_sample(size)

    def integers(self, low, high=None, size=None):
        return self._r.randint(low, high, size)

    def uniform(self, low=0.0, high=1.0, size=None):
        return self._r.uniform(low, high, size)

    def normal(self, loc=0.0, scale=1.0, size=None):
        return self._r.normal(loc, scale, size)


np.random.default_rng = _Generator
