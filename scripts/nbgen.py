"""Shared helpers for the notebook generators (scripts/make_team_notebooks.py, scripts/make_demo_notebooks.py).

Code cells in the team notebooks are copied from the real source files at generation time (by
function/class name, with `ast`), so the notebooks never drift from src/ and scripts/: edit the
source, then regenerate. `check_coverage()` fails if a top-level function or class in src/ or
scripts/ is not shown in any team notebook.
"""
from __future__ import annotations

import ast
import re
import textwrap
from collections import defaultdict
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
KERNEL = {"name": "xray-tip", "display_name": "Python (xray-tip)", "language": "python"}
GENERATORS = {"scripts/nbgen.py", "scripts/make_team_notebooks.py", "scripts/make_demo_notebooks.py"}
# Generators of the final report and of the final deck's figures (D-025, added 2026-11-28): documents, not
# pipeline code. They are not walked through in the team notebooks, so the coverage check skips them.
DOCUMENT_GENERATORS = {"scripts/make_final_report.py", "scripts/make_final_presentation_figures.py"}

# Every notebook starts with this cell: find the repo root from notebooks/<set>/, run from there.
SETUP = '''\
import os, sys
from pathlib import Path

ROOT = Path.cwd().resolve()
for _ in range(3):  # notebooks live in notebooks/team/ or notebooks/demo/
    if (ROOT / "configs").exists():
        break
    ROOT = ROOT.parent
assert (ROOT / "configs").exists(), "start Jupyter inside the repository"
os.chdir(ROOT)  # every path below is relative to the repo root, like the scripts
for p in (ROOT / "scripts", ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
print("repo root:", ROOT)'''

_USED: dict[str, set[str]] = defaultdict(set)


def md(text: str):
    return nbf.v4.new_markdown_cell(textwrap.dedent(text).strip())


def code(*parts: str):
    """A code cell from one or more text blocks, each dedented on its own and joined by newlines."""
    return nbf.v4.new_code_cell("\n".join(textwrap.dedent(p).strip() for p in parts))


def _module(path: str) -> tuple[list[str], ast.Module]:
    text = (ROOT / path).read_text(encoding="utf-8")
    return text.splitlines(), ast.parse(text)


def _names(node: ast.stmt) -> list[str]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [node.name]
    if isinstance(node, ast.Assign):
        targets = [e for t in node.targets for e in (t.elts if isinstance(t, ast.Tuple) else [t])]
        return [t.id for t in targets if isinstance(t, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    return []


def _segment(lines: list[str], node: ast.stmt) -> str:
    start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
    while start > 1 and lines[start - 2].startswith("#") and not lines[start - 2].startswith("# ----"):
        start -= 1  # keep comment lines directly above a definition
    return "\n".join(lines[start - 1:node.end_lineno])


def _is_docstring(node: ast.stmt) -> bool:
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)


_SKIP = re.compile(r"^(from __future__ |ROOT = |matplotlib\.use\()")


def header(path: str) -> str:
    """Imports and constants of a module up to its first def/class: without the docstring, the
    __future__ import, `ROOT = Path(__file__)...` (the setup cell defines ROOT) and matplotlib.use("Agg")."""
    lines, tree = _module(path)
    out = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            break
        seg = _segment(lines, node)
        if _is_docstring(node) or _SKIP.match(seg):
            continue
        out.append(seg)
        _USED[path].update(_names(node))
    return "\n".join(out)


def src(path: str, *names: str) -> str:
    """Exact source of the named top-level functions, classes or assignments, in the order given."""
    lines, tree = _module(path)
    found = {}
    for node in tree.body:
        for n in _names(node):
            if n in names:
                found[n] = _segment(lines, node)
    missing = set(names) - found.keys()
    assert not missing, f"{path}: not found {missing}"
    _USED[path].update(names)
    return "\n\n\n".join(found[n] for n in names)


def script_body(path: str, replace: dict[str, str]) -> str:
    """A script without a docstring or functions (top-level code), with command-line arguments
    replaced by notebook variables. Each replacement must match, so a changed script fails loudly."""
    lines, tree = _module(path)
    start = tree.body[1].lineno if _is_docstring(tree.body[0]) else 1
    body = "\n".join(lines[start - 1:])
    for old, new in replace.items():
        assert old in body, f"{path}: '{old}' not found; update the generator"
        body = body.replace(old, new)
    _USED[path].update(["<script>"] + [n for node in tree.body for n in _names(node)])  # the whole file is shown
    return body


def mention(path: str) -> str:
    """Count a file as covered when a notebook explains it without copying its code."""
    _USED[path].add("<mentioned>")
    return path


def src_cell(path: str, *names: str, note: str = ""):
    head = f"# Copied from {path}" + (f" ({note})" if note else "")
    return code(head + "\n" + src(path, *names))


def header_cell(path: str, extra: str = ""):
    return code(f"# Imports and constants of {path}\n" + header(path) + (("\n\n" + extra) if extra else ""))


def notebook(cells: list, path: Path) -> None:
    nb = nbf.v4.new_notebook()
    nb.cells = cells
    nb.metadata["kernelspec"] = KERNEL
    nb.metadata["language_info"] = {"name": "python"}
    path.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, path)


def check_coverage() -> list[str]:
    """Top-level functions/classes in src/ and scripts/ that no team notebook shows."""
    missing = []
    files = sorted(ROOT.glob("src/xray_tip/*.py")) + sorted(ROOT.glob("scripts/*.py"))
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        if rel in GENERATORS or rel in DOCUMENT_GENERATORS or f.name == "__init__.py":
            continue
        _, tree = _module(rel)
        defs = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        if not defs and not _USED[rel]:
            missing.append(f"{rel} (script)")
        missing += [f"{rel}:{d}" for d in defs if d not in _USED[rel]]
    return missing


def execute(path: Path, timeout: int = 1800, save: bool = True) -> None:
    """Run a notebook top to bottom with the xray-tip kernel (cwd = its folder)."""
    from nbclient import NotebookClient

    nb = nbf.read(path, as_version=4)
    NotebookClient(nb, timeout=timeout, kernel_name=KERNEL["name"],
                   resources={"metadata": {"path": str(path.parent)}}).execute()
    if save:
        nbf.write(nb, path)
