"""Το μέρος της βιβλιοθήκης dataclasses (Python 3.7) που χρησιμοποιεί το Tonos, για την Python 3.4."""


class FrozenInstanceError(AttributeError):
    pass


class Field:
    def __init__(self, name, kind):
        self.name, self.type = name, kind


def field(default):
    return default


def fields(obj):
    return obj.__dataclass_fields__


def asdict(obj):
    return {f.name: getattr(obj, f.name) for f in fields(obj)}


def replace(obj, **changes):
    values = asdict(obj)
    values.update(changes)
    return type(obj)(**values)


def _refuse(self, name, value=None):
    raise FrozenInstanceError("cannot change field {!r}".format(name))


def dataclass(cls=None, **options):
    unknown = set(options) - {"frozen"}
    if unknown:
        raise TypeError("not supported here: {}".format(sorted(unknown)))

    def wrap(cls):
        names = list(cls.__annotations__)                    # OrderedDict από το convert.py
        required = [n for n in names if not hasattr(cls, n)]
        if required != names[:len(required)]:
            raise TypeError("a field without a default follows one with a default")
        cls.__dataclass_fields__ = tuple(Field(n, cls.__annotations__[n]) for n in names)

        def init(self, *args, **kwargs):
            if len(args) > len(names):
                raise TypeError("too many arguments")
            values = dict(zip(names, args))
            for k, v in kwargs.items():
                if k in values or k not in names:
                    raise TypeError("unexpected argument {!r}".format(k))
                values[k] = v
            for n in names:
                if n not in values and n in required:
                    raise TypeError("missing argument {!r}".format(n))
                object.__setattr__(self, n, values[n] if n in values else getattr(cls, n))
            if hasattr(self, "__post_init__"):
                self.__post_init__()

        def key(self):
            return tuple(getattr(self, n) for n in names)

        cls.__init__ = init
        cls.__repr__ = lambda self: "{}({})".format(
            type(self).__name__, ", ".join("{}={!r}".format(n, getattr(self, n)) for n in names))
        cls.__eq__ = lambda self, other: key(self) == key(other) if type(other) is type(self) else NotImplemented
        if options.get("frozen"):
            cls.__hash__ = lambda self: hash(key(self))
            cls.__setattr__, cls.__delattr__ = _refuse, _refuse
        else:
            cls.__hash__ = None
        return cls
    return wrap if cls is None else wrap(cls)
