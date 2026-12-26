"""Μετατρέπει τον κώδικα του Tonos σε Python 3.4, την τελευταία που τρέχει σε Windows XP.

    python3 convert.py ΦΑΚΕΛΟΣ_SOURCE ΦΑΚΕΛΟΣ_ΕΞΟΔΟΥ        (Python 3.9 ή νεότερη)

Ο κώδικας του προγράμματος μένει ένας. Εδώ αλλάζει μόνο ό,τι δεν καταλαβαίνει η παλιά Python (f-strings, σημειώσεις
τύπων, [*a, *b]), και οι λίγες γραμμές του CHANGES. Το qt.py αντικαθίσταται από το xp/qt.py. Αν μια γραμμή του CHANGES
δεν βρεθεί ακριβώς μία φορά, η μετατροπή σταματά.
"""
import ast
import shutil
import sys
from pathlib import Path

here = Path(__file__).parent
CHANGES = {
    "tonos/app.py": [("        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)\n",
                      "        pass\n")],                                          # υπάρχει από τα Windows 7 και μετά
    "tonos/ui/icons.py": [                                                       # η Qt 4 δεν έχει devicePixelRatio
        ("scale: float = 2.0", "scale: float = 1.0"), ("    px.setDevicePixelRatio(scale)\n", ""),
        ("_render_app(size * 2)", "_render_app(size)"), ("    px.setDevicePixelRatio(2)\n", "")],
    "tonos/ui/style.py": [('"Inter", "Segoe UI",', '"Segoe UI", "Tahoma",'),
                          (" letter-spacing: .5px;", "")],
}


class Old(ast.NodeTransformer):
    def visit_JoinedStr(self, node):
        """f"{a:.1f} b" -> "{:.1f} b".format(a)"""
        def build(values):
            text, args = "", []
            for v in values:
                if isinstance(v, ast.Constant):
                    text += v.value.replace("{", "{{").replace("}", "}}")
                    continue
                spec = ""
                args.append(self.visit(v.value))
                if v.format_spec:
                    for s in v.format_spec.values:
                        if isinstance(s, ast.Constant):
                            spec += s.value
                        else:
                            args.append(self.visit(s.value))
                            spec += "{}"
                text += "{" + (f"!{chr(v.conversion)}" if v.conversion != -1 else "") + (f":{spec}" if spec else "") + "}"
            return text, args
        text, args = build(node.values)
        return ast.Call(ast.Attribute(ast.Constant(text), "format", ast.Load()), args, [])

    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Attribute) and node.func.attr == "isascii":        # από την Python 3.7
            return ast.parse(f"all(ord(_c) < 128 for _c in {ast.unparse(node.func.value)})", mode="eval").body
        return node

    def visit_AnnAssign(self, node):
        self.generic_visit(node)
        return ast.Assign([node.target], node.value) if node.value else ast.Pass()

    def visit_ClassDef(self, node):
        fields = [(n.target.id, ast.unparse(n.annotation)) for n in node.body if isinstance(n, ast.AnnAssign)]
        self.generic_visit(node)
        if fields:                                          # οι dataclasses διαβάζουν τα πεδία, με τη σειρά τους
            node.body.append(ast.parse(f"__annotations__ = _Ordered({fields!r})").body[0])
        return node

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        node.returns = None
        for a in [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs, node.args.vararg, node.args.kwarg]:
            if a:
                a.annotation = None
        node.args.args, node.args.posonlyargs = [*node.args.posonlyargs, *node.args.args], []
        return node

    def visit_ImportFrom(self, node):
        return None if node.module == "__future__" else node

    def _joined(self, node, kind):
        self.generic_visit(node)
        if not isinstance(node.ctx, ast.Load) or not any(isinstance(e, ast.Starred) for e in node.elts):
            return node
        parts = [ast.Call(ast.Name(kind, ast.Load()), [e.value], []) if isinstance(e, ast.Starred)
                 else (ast.List if kind == "list" else ast.Tuple)([e], ast.Load()) for e in node.elts]
        out = parts[0]
        for p in parts[1:]:
            out = ast.BinOp(out, ast.Add(), p)
        return out

    # Πριν από την Python 3.7 τα λεξικά δεν κρατούν τη σειρά τους, και η διεπαφή βασίζεται σε αυτήν (π.χ. γραμμές φόρμας).
    def visit_Dict(self, node):
        self.generic_visit(node)
        assert None not in node.keys, "{**a} is not supported"
        pairs = [ast.Tuple([k, v], ast.Load()) for k, v in zip(node.keys, node.values)]
        return ast.Call(ast.Name("_Ordered", ast.Load()), [ast.List(pairs, ast.Load())] if pairs else [], [])

    def visit_DictComp(self, node):
        self.generic_visit(node)
        pair = ast.Tuple([node.key, node.value], ast.Load())
        return ast.Call(ast.Name("_Ordered", ast.Load()), [ast.GeneratorExp(pair, node.generators)], [])

    def visit_List(self, node):
        return self._joined(node, "list")

    def visit_Tuple(self, node):
        return self._joined(node, "tuple")


def convert(text):
    tree = Old().visit(ast.parse(text))
    has_doc = ast.get_docstring(tree) is not None
    tree.body[has_doc:has_doc] = ast.parse("from collections import OrderedDict as _Ordered").body
    ast.fix_missing_locations(tree)
    return "# -*- coding: utf-8 -*-\n" + ast.unparse(tree) + "\n"


def main(src, out):
    for p in [*sorted((src / "tonos").rglob("*.py")), src / "packaging/launch.py"]:
        name = p.relative_to(src).as_posix()
        text = p.read_text(encoding="utf-8")
        if name == "tonos/qt.py":
            continue
        for old, new in CHANGES.get(name, []):
            assert text.count(old) == 1, f"{name}: {old!r} found {text.count(old)} times"
            text = text.replace(old, new)
        if name == "tonos/__init__.py":
            text += "\nimport tonos_xp\n"             # πριν από κάθε άλλο κομμάτι του προγράμματος
        target = out / ("launch.py" if name.endswith("launch.py") else name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(convert(text), encoding="utf-8")
    shutil.copy(here / "qt.py", out / "tonos/qt.py")
    for f in ("tonos_xp.py", "miniaudio.py", "dataclasses.py"):
        shutil.copy(here / f, out / f)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
