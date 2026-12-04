#!/usr/bin/env python3
"""Generate the AxoSim API pages from a pinned revision of the source, without importing it.

Signatures, defaults, constants and command-line options are read with AST parsing from
``git show <revision>:<path>``; the descriptions and examples are written by hand in
``axosim_api_spec.py``. The generator fails when a documented parameter, method, attribute, constant
or option does not exist at the revision, when an existing parameter, field or option has no
description, and when a public class, function or method of a documented module is not documented.

    python scripts/generate-api.py --source ../AxoSim --revision <commit>
"""
from __future__ import annotations

import argparse
import ast
import json
import subprocess
from pathlib import Path

REPOSITORY = "https://github.com/Axym-Labs/axosim"
OUT = Path(__file__).resolve().parent.parent / "src/content/docs/api"


import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from axosim_api_spec import PAGES, RELEASED  # noqa: E402

# Public names of the documented modules that are not documented, each for a reason; the coverage
# check fails for any other undocumented public class, function or method.
INTERNAL = "experimental component, not used by the released models"
UNDOCUMENTED = {
    **{("src/axosim/neuron/models.py", name): INTERNAL for name in (
        "GRU", "LEM", "ELM", "SLSTM", "FirstOutput", "mixer", "Block", "CellEmbedding", "tied_sites",
        "ExponentialFilters", "Branches", "DBNN", "Members", "MinGRU",
        "Neuron.synaptic_input", "Neuron.for_cell", "Neuron.delayed", "Neuron.closed_loop", "Neuron.fit_threshold")},
    ("src/axosim/neuron/data.py", "Traces.ids"): "documented as an attribute (property)",
    ("src/axosim/neuron/network.py", "Graph.neurons"): "documented as an attribute (property)",
}

# ---------------------------------------------------------------------------------------------


class Source:
    def __init__(self, checkout: Path, revision: str):
        self.checkout, self.revision = checkout, revision
        self.commit = git(checkout, "rev-parse", f"{revision}^{{commit}}").strip()
        self.trees: dict[str, ast.Module] = {}

    def tree(self, path: str) -> ast.Module:
        if path not in self.trees:
            self.trees[path] = ast.parse(git(self.checkout, "show", f"{self.commit}:{path}"))
        return self.trees[path]

    def link(self, path: str, node: ast.AST) -> str:
        start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
        return f"{REPOSITORY}/blob/{self.commit}/{path}#L{start}-L{node.end_lineno}"


def git(checkout: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(checkout), *args], check=True, capture_output=True, text=True).stdout


def find(tree: ast.Module | ast.ClassDef, name: str) -> ast.AST:
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == name:
            return node
    raise SystemExit(f"{name} not found")


def is_dataclass(node: ast.ClassDef) -> bool:
    return any((isinstance(d, ast.Name) and d.id == "dataclass") or (isinstance(d, ast.Call) and getattr(d.func, "id", "") == "dataclass")
               for d in node.decorator_list)


def parameters(node: ast.AST) -> list[dict]:
    """Name, annotation, default and kind of every parameter, without self and cls."""
    if isinstance(node, ast.ClassDef):
        if is_dataclass(node):
            return [{"name": item.target.id, "annotation": ast.unparse(item.annotation),
                     "default": None if item.value is None else ast.unparse(item.value), "kind": "field"}
                    for item in node.body if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name)]
        node = find(node, "__init__")
    args = node.args
    positional = args.posonlyargs + args.args
    defaults = [None] * (len(positional) - len(args.defaults)) + list(args.defaults)
    out = []
    for arg, default in zip(positional, defaults):
        if arg.arg in ("self", "cls"):
            continue
        out.append({"name": arg.arg, "annotation": ast.unparse(arg.annotation) if arg.annotation else None,
                    "default": None if default is None else ast.unparse(default), "kind": "positional"})
    if args.vararg:
        out.append({"name": args.vararg.arg, "annotation": None, "default": None, "kind": "varargs"})
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        out.append({"name": arg.arg, "annotation": ast.unparse(arg.annotation) if arg.annotation else None,
                    "default": None if default is None else ast.unparse(default), "kind": "keyword"})
    if args.kwarg:
        out.append({"name": args.kwarg.arg, "annotation": None, "default": None, "kind": "kwargs"})
    return out


def signature(qualified: str, params: list[dict], subset: set[str] | None = None, returns: str | None = None) -> str:
    parts, star = [], False
    shown = [p for p in params if subset is None or p["name"] in subset]
    for p in shown:
        if p["kind"] == "keyword" and not star:
            parts.append("*")
            star = True
        prefix = {"varargs": "*", "kwargs": "**"}.get(p["kind"], "")
        text = prefix + p["name"] + (f": {p['annotation']}" if p["annotation"] else "")
        if p["default"] is not None:
            text += f" = {p['default']}" if p["annotation"] else f"={p['default']}"
        parts.append(text)
    if subset is not None and len(shown) < len(params):
        parts.append("...")
    one_line = f"{qualified}({', '.join(parts)})" + (f" -> {returns}" if returns else "")
    if len(one_line) <= 88:
        return one_line
    body = ",\n".join("    " + part for part in parts)
    return f"{qualified}(\n{body},\n)" + (f" -> {returns}" if returns else "")


def check(kind: str, owner: str, documented, actual, subset: bool = False) -> None:
    documented, actual = set(documented), set(actual)
    missing_in_source = documented - actual
    undocumented = set() if subset else actual - documented
    if missing_in_source or undocumented:
        raise SystemExit(f"{owner}: {kind} not in the source {sorted(missing_in_source)}, undocumented {sorted(undocumented)}")


def assigned_attributes(node: ast.ClassDef) -> set[str]:
    names = set()
    for item in ast.walk(node):
        targets = item.targets if isinstance(item, ast.Assign) else [item.target] if isinstance(item, (ast.AnnAssign, ast.AugAssign)) else []
        for target in targets:
            for element in (target.elts if isinstance(target, ast.Tuple) else [target]):
                if isinstance(element, ast.Attribute) and isinstance(element.value, ast.Name) and element.value.id == "self":
                    names.add(element.attr)
    for item in ast.walk(node):  # buffers: self.register_buffer("name", ...)
        if isinstance(item, ast.Call) and getattr(item.func, "attr", "") == "register_buffer" and item.args:
            names.add(item.args[0].value)
    for item in node.body:
        if isinstance(item, ast.FunctionDef) and any(getattr(d, "id", "") == "property" for d in item.decorator_list):
            names.add(item.name)
        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            names.add(item.target.id)
    return names


def constants(tree: ast.Module) -> dict[str, str]:
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            out[node.targets[0].id] = ast.unparse(node.value)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            out[node.target.id] = ast.unparse(node.value)
    return out


def cli_options(tree: ast.Module) -> dict[str, dict]:
    """Options of the ``parser.add_argument`` calls in the module's main block."""
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add_argument":
            name = node.args[0].value
            keywords = {k.arg: k.value for k in node.keywords}
            info = {"positional": not name.startswith("-")}
            if "default" in keywords:
                info["default"] = ast.unparse(keywords["default"])
            if "action" in keywords:
                info["action"] = keywords["action"].value
            if "type" in keywords:
                info["type"] = ast.unparse(keywords["type"])
            out[name] = info
    return out


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline(text: str) -> str:
    """Markdown code spans and links inside the HTML of a description list."""
    import re

    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{escape(part[1:-1])}</code>")
        else:
            out.append(re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', escape(part)))
    return "".join(out)


def anchor(*names: str) -> str:
    return "api-" + "-".join(n.lower().strip("_").replace("_", "-") for n in names)


def parameter_list(params: list[dict], descriptions: dict[str, str]) -> list[str]:
    lines = ['<p class="api-label">Parameters</p>', "", '<dl class="api-parameters">']
    for p in params:
        if p["name"] not in descriptions:
            continue
        kind = {"varargs": "*", "kwargs": "**"}.get(p["kind"], "")
        typing = f' <span class="api-type">{escape(p["annotation"])}</span>' if p["annotation"] else ""
        if p["kind"] in ("varargs", "kwargs"):
            default = "optional."
        elif p["default"] is None:
            default = "required." if p["kind"] != "field" else "required."
        else:
            default = f'{"keyword-only, " if p["kind"] == "keyword" else ""}default <code>{escape(p["default"])}</code>.'
        lines.append(f"<dt><code>{kind}{p['name']}</code>{typing}</dt>")
        lines.append(f'<dd><span class="api-default">{default}</span> {inline(descriptions[p["name"]])}</dd>')
    lines += ["</dl>", ""]
    return lines


def returns_list(returns) -> list[str]:
    lines = ['<p class="api-label">Returns</p>', "", '<dl class="api-parameters">']
    for name, typing, text in returns:
        lines.append(f'<dt><code>{escape(name)}</code> <span class="api-type">{escape(typing)}</span></dt>')
        lines.append(f"<dd>{inline(text)}</dd>")
    lines += ["</dl>", ""]
    return lines


def signature_block(code: str, link: str) -> list[str]:
    return ['<div class="api-signature">', "", "```python", code, "```", "", f"[Source]({link})", "", "</div>", ""]


def render_symbol(source: Source, page: dict, symbol: dict) -> list[str]:
    path, module = symbol.get("path", page["path"]), symbol.get("module", page["module"])
    tree = source.tree(path)
    node = find(tree, symbol["name"])
    params = parameters(node)
    subset = symbol.get("subset", False)
    check("parameters", symbol["name"], symbol["params"], [p["name"] for p in params], subset)
    returns_annotation = None
    if isinstance(node, ast.FunctionDef) and node.returns is not None:
        returns_annotation = ast.unparse(node.returns)
    code = signature(f"{module}.{symbol['name']}", params, set(symbol["params"]) if subset else None, returns_annotation)
    lines = [f'<section class="api-symbol" id="{anchor(symbol["name"])}">', "", f"## {symbol['name']}", ""]
    lines += signature_block(code, source.link(path, node))
    lines += [symbol["summary"], ""]
    if symbol.get("body"):
        lines += [symbol["body"], ""]
    if symbol.get("fields_table"):
        lines += field_table(params, symbol["params"])
    elif symbol["params"]:
        lines += parameter_list(params, symbol["params"])
    if symbol.get("returns"):
        lines += returns_list(symbol["returns"])
    if symbol.get("attributes"):
        assert isinstance(node, ast.ClassDef), symbol["name"]
        check("attributes", symbol["name"], symbol["attributes"], assigned_attributes(node), subset=True)
        lines += ['<p class="api-label">Attributes</p>', "", '<dl class="api-attributes">']
        for name, text in symbol["attributes"].items():
            lines += [f"<dt><code>{name}</code></dt>", f"<dd>{inline(text)}</dd>"]
        lines += ["</dl>", ""]
    lines += example_block(symbol)
    for method in symbol.get("methods", []):
        assert isinstance(node, ast.ClassDef), symbol["name"]
        lines += render_method(source, path, module, node, method)
    lines += ["</section>", ""]
    return lines


def example_block(item: dict) -> list[str]:
    if not item.get("example"):
        return []
    lines = ['<p class="api-label">Example</p>', "", "```python", item["example"], "```", ""]
    if item.get("output"):
        lines += ["```text", item["output"], "```", ""]
    return lines


def field_table(params: list[dict], descriptions: dict[str, str]) -> list[str]:
    """Every field of a dataclass with its default, the released models' values and its meaning."""
    names = [p["name"] for p in params]
    for model, config in RELEASED.items():
        check(f"fields of the {model} checkpoint", "ModelConfig", config, names)
    show = lambda value: f"`{value!r}`" if isinstance(value, str) else f"`{value}`"
    lines = ['<p class="api-label">Fields</p>', "",
             "| Field | Default | Small | Medium | Large | Meaning |", "| --- | --- | --- | --- | --- | --- |"]
    for p in params:
        if p["name"] not in descriptions:
            continue
        values = [RELEASED[m][p["name"]] for m in ("small", "medium", "large")]
        default = p["default"]
        cells = [show(v) for v in values]
        text = descriptions[p["name"]].replace("|", "\\|")
        lines.append(f"| `{p['name']}` | `{default}` | {cells[0]} | {cells[1]} | {cells[2]} | {text} |")
    lines.append("")
    return lines


def coverage(source: Source) -> None:
    """Every public class, function and method of a documented module is documented."""
    documented: dict[str, set[str]] = {}
    for page in PAGES:
        for symbol in page["symbols"]:
            names = documented.setdefault(symbol.get("path", page["path"]), set())
            names.add(symbol["name"])
            names.update(f"{symbol['name']}.{m['name']}" for m in symbol.get("methods", []))
    missing = []
    for path, names in documented.items():
        for node in source.tree(path).body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                if node.name not in names and (path, node.name) not in UNDOCUMENTED:
                    missing.append(f"{path}:{node.name}")
                if isinstance(node, ast.ClassDef) and node.name in names:
                    for item in node.body:
                        public = isinstance(item, ast.FunctionDef) and (not item.name.startswith("_") or item.name in ("__call__", "__len__"))
                        key = f"{node.name}.{item.name}" if isinstance(item, ast.FunctionDef) else None
                        if public and key not in names and (path, key) not in UNDOCUMENTED:
                            missing.append(f"{path}:{key}")
    if missing:
        raise SystemExit("undocumented public names: " + ", ".join(missing))


def render_method(source: Source, path: str, module: str, owner: ast.ClassDef, method: dict) -> list[str]:
    node = find(owner, method["name"])
    params = parameters(node)
    check("parameters", f"{owner.name}.{method['name']}", method["params"], [p["name"] for p in params])
    decorators = [ast.unparse(d) for d in node.decorator_list if ast.unparse(d) in ("staticmethod", "classmethod")]
    returns = ast.unparse(node.returns) if node.returns is not None else None
    code = "\n".join(f"@{d}" for d in decorators) + ("\n" if decorators else "")
    code += signature(f"{owner.name}.{method['name']}", params, None, returns)
    lines = [f'<section class="api-method" id="{anchor(owner.name, method["name"])}">', "", f"### {owner.name}.{method['name']}", ""]
    lines += signature_block(code, source.link(path, node))
    lines += [method["summary"], ""]
    if method.get("body"):
        lines += [method["body"], ""]
    if method["params"]:
        lines += parameter_list(params, method["params"])
    if method.get("returns"):
        lines += returns_list(method["returns"])
    lines += example_block(method)
    lines += ["</section>", ""]
    return lines


def render_page(source: Source, page: dict) -> str:
    tree = source.tree(page["path"])
    lines = ["---", f"title: {json.dumps(page['title'])}", f"description: {json.dumps(page['description'])}", "section: API reference",
             f"apiGroup: {page['group']}", f"order: {page['order']}", "---", "", page["intro"], ""]
    lines += [f"Module `{page['module']}`, revision [`{source.commit[:7]}`]({REPOSITORY}/tree/{source.commit}).", ""]
    if page.get("constants"):
        values = constants(tree)
        check("constants", page["module"], page["constants"], values, subset=True)
        lines += ["| Constant | Value | Meaning |", "| --- | --- | --- |"]
        for name, text in page["constants"].items():
            lines.append(f"| `{name}` | `{values[name]}` | {text} |")
        lines.append("")
    for title, text in page.get("sections", []):
        lines += [f"## {title}", "", text, ""]
    for symbol in page["symbols"]:
        lines += render_symbol(source, page, symbol)
    if page.get("cli"):
        cli = page["cli"]
        options = cli_options(tree)
        check("options", cli["command"], cli["options"], options)
        lines += ['<section class="api-symbol" id="api-command-line">', "", "## Command line", "", "```bash",
                  f"{cli['command']} --help", "```", "", cli["summary"], "", '<dl class="api-parameters">']
        for name, text in cli["options"].items():
            info = options[name]
            if info["positional"]:
                note = "required."
            elif info.get("action") == "store_true":
                note = "flag."
            elif name in cli.get("defaults", {}):
                note = f"default {inline(cli['defaults'][name])}."
            elif "default" in info:
                default = info["default"]
                if default.startswith("Path("):
                    default = ast.literal_eval(default[len("Path("):default.index(")")])
                note = f"default <code>{escape(default)}</code>."
            else:
                note = "default <code>None</code>."
            lines += [f"<dt><code>{name}</code></dt>", f'<dd><span class="api-default">{note}</span> {inline(text)}</dd>']
        lines += ["</dl>", "", "</section>", ""]
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the AxoSim API pages from a pinned revision.")
    parser.add_argument("--source", type=Path, default=Path("../AxoSim"), help="AxoSim git checkout")
    parser.add_argument("--revision", default="HEAD", help="commit, branch or tag to document")
    args = parser.parse_args()
    source = Source(args.source.resolve(), args.revision)
    coverage(source)
    OUT.mkdir(parents=True, exist_ok=True)
    for page in PAGES:
        (OUT / f"{page['slug']}.md").write_text(render_page(source, page))
        print(f"wrote api/{page['slug']}.md")
    print(f"revision {source.commit}")


if __name__ == "__main__":
    main()
