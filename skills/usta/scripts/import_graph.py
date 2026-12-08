#!/usr/bin/env python3
"""Build a file-to-file import graph for the usta skill.

Standard library only, Python 3.8+. Supports JavaScript/TypeScript
(import/export/require/dynamic import, tsconfig/jsconfig "paths" aliases),
Java (package + import, same-package references) and Python
(import / from-import, relative imports).

Only dependencies between project files become edges. Imports of outside
packages are counted in "external". Env and other secret files are never read.

Usage:
    python3 import_graph.py <project-root> [--max-files N]

Exit codes: 0 on success; 1 with {"error": ..., "partial": {...}} on failure.
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import sys
from collections import Counter, defaultdict

# Importing a sibling module would write __pycache__/ next to the script, i.e.
# inside the user's project when the skill is installed there. usta never
# writes outside .learn/, so bytecode caching stays off.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan_project import is_secret_file, list_files, read_text, run_git  # noqa: E402

DEFAULT_MAX_FILES = 5000
MAX_SOURCE_BYTES = 512 * 1024

JS_EXTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts")
JS_RESOLVE_EXTS = JS_EXTS + (".json", ".vue", ".svelte")
JAVA_EXTS = (".java",)
PY_EXTS = (".py",)

NODE_BUILTINS = frozenset({
    "assert", "async_hooks", "buffer", "child_process", "cluster", "console", "crypto",
    "dgram", "dns", "events", "fs", "http", "http2", "https", "module", "net", "os",
    "path", "perf_hooks", "process", "querystring", "readline", "stream", "string_decoder",
    "timers", "tls", "tty", "url", "util", "v8", "vm", "worker_threads", "zlib",
})

PY_STDLIB = frozenset(getattr(sys, "stdlib_module_names", ())) or frozenset({
    "abc", "argparse", "asyncio", "base64", "collections", "contextlib", "copy", "csv",
    "dataclasses", "datetime", "decimal", "enum", "functools", "glob", "hashlib", "http",
    "importlib", "io", "itertools", "json", "logging", "math", "os", "pathlib", "pickle",
    "random", "re", "shutil", "socket", "sqlite3", "string", "subprocess", "sys",
    "tempfile", "threading", "time", "typing", "unittest", "urllib", "uuid", "warnings",
})

JS_STATIC_RE = re.compile(
    r"""(?:^|[;\s}])(?:import|export)\s+(?:type\s+)?(?:[\w*{}\s,$]+?\s+from\s+)?["']([^"'\n]+)["']""",
    re.MULTILINE)
JS_DYNAMIC_RE = re.compile(r"""\b(?:require|import)\s*\(\s*["']([^"'\n]+)["']\s*\)""")
JS_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
JS_LINE_COMMENT_RE = re.compile(r"(?m)^\s*//.*$")

JAVA_PACKAGE_RE = re.compile(r"^\s*package\s+([\w.]+)\s*;", re.MULTILINE)
JAVA_IMPORT_RE = re.compile(r"^\s*import\s+(static\s+)?([\w.]+?)(\.\*)?\s*;", re.MULTILINE)

PY_IMPORT_RE = re.compile(r"^[ \t]*import[ \t]+([\w., \t]+)", re.MULTILINE)
PY_FROM_PAREN_RE = re.compile(r"^[ \t]*from[ \t]+(\.*)([\w.]*)[ \t]+import[ \t]*\(([^)]*)\)",
                              re.MULTILINE)
PY_FROM_RE = re.compile(r"^[ \t]*from[ \t]+(\.*)([\w.]*)[ \t]+import[ \t]+([^\n(#]+)",
                        re.MULTILINE)


# --------------------------------------------------------------------------- helpers

def strip_json_comments(text: str) -> str:
    """Remove // and /* */ comments outside strings, then trailing commas."""
    out, i, in_string, n = [], 0, False, len(text)
    while i < n:
        char = text[i]
        if in_string:
            out.append(char)
            if char == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if char == '"':
                in_string = False
        elif char == '"':
            in_string = True
            out.append(char)
        elif text.startswith("//", i):
            end = text.find("\n", i)
            i = n if end == -1 else end
            continue
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        else:
            out.append(char)
        i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def safe_read(root: str, rel: str) -> str | None:
    if is_secret_file(rel.rsplit("/", 1)[-1]):
        return None
    path = os.path.join(root, rel)
    try:
        if os.path.getsize(path) > MAX_SOURCE_BYTES:
            return None
        return read_text(path)
    except (OSError, ValueError):
        return None


def norm(path: str) -> str | None:
    """Normalize a POSIX path; None if it escapes the project root."""
    result = posixpath.normpath(path)
    if result == ".." or result.startswith("../") or result.startswith("/"):
        return None
    return result


# --------------------------------------------------------------------------- JS / TS

class JsResolver:
    def __init__(self, root: str, file_set: set):
        self.file_set = file_set
        self.aliases = []  # (pattern, [targets]) with paths relative to project root
        self.base_url = None
        for name in ("tsconfig.json", "jsconfig.json"):
            if name in file_set:
                self._load_config(root, name)
                break

    def _load_config(self, root: str, rel: str):
        text = safe_read(root, rel)
        if not text:
            return
        try:
            data = json.loads(strip_json_comments(text))
        except ValueError:
            return
        options = data.get("compilerOptions") if isinstance(data, dict) else None
        if not isinstance(options, dict):
            return
        config_dir = posixpath.dirname(rel)
        base = options.get("baseUrl")
        base_dir = norm(posixpath.join(config_dir, base)) if isinstance(base, str) else None
        self.base_url = base_dir
        paths = options.get("paths")
        if isinstance(paths, dict):
            anchor = base_dir if base_dir is not None else (config_dir or ".")
            for pattern, targets in paths.items():
                if isinstance(targets, list):
                    resolved = [posixpath.join(anchor, t) for t in targets if isinstance(t, str)]
                    self.aliases.append((pattern, resolved))

    def try_file(self, base: str | None) -> str | None:
        if base is None:
            return None
        base = norm(base)
        if base is None:
            return None
        candidates = [base]
        candidates += [base + ext for ext in JS_RESOLVE_EXTS]
        candidates += [f"{base}/index{ext}" for ext in JS_RESOLVE_EXTS]
        stem, ext = posixpath.splitext(base)
        if ext in (".js", ".jsx", ".mjs", ".cjs"):
            candidates += [stem + alt for alt in (".ts", ".tsx", ".mts", ".cts")]
        for candidate in candidates:
            if candidate in self.file_set:
                return candidate
        return None

    def resolve(self, spec: str, from_file: str):
        """Return ("internal", path) | ("unresolved", spec) | ("external", name)."""
        if spec.startswith("."):
            target = self.try_file(posixpath.join(posixpath.dirname(from_file), spec))
            return ("internal", target) if target else ("unresolved", spec)
        for pattern, targets in self.aliases:
            if pattern.endswith("*"):
                prefix = pattern[:-1]
                if not spec.startswith(prefix):
                    continue
                rest = spec[len(prefix):]
                for target in targets:
                    found = self.try_file(target.replace("*", rest))
                    if found:
                        return "internal", found
                return "unresolved", spec
            if spec == pattern:
                for target in targets:
                    found = self.try_file(target)
                    if found:
                        return "internal", found
                return "unresolved", spec
        if self.base_url is not None:
            found = self.try_file(posixpath.join(self.base_url, spec))
            if found:
                return "internal", found
        return "external", js_package_name(spec)


def js_package_name(spec: str) -> str:
    if spec.startswith("node:"):
        return spec
    parts = spec.split("/")
    name = "/".join(parts[:2]) if spec.startswith("@") and len(parts) > 1 else parts[0]
    return f"node:{name}" if name in NODE_BUILTINS else name


def js_imports(text: str) -> list:
    text = JS_BLOCK_COMMENT_RE.sub("", text)
    text = JS_LINE_COMMENT_RE.sub("", text)
    specs = [m.group(1) for m in JS_STATIC_RE.finditer(text)]
    specs += [m.group(1) for m in JS_DYNAMIC_RE.finditer(text)]
    return specs


# --------------------------------------------------------------------------- Java

class JavaIndex:
    def __init__(self, sources: dict):
        self.class_to_file = {}
        self.package_files = defaultdict(list)
        self.file_package = {}
        for rel, text in sources.items():
            match = JAVA_PACKAGE_RE.search(text)
            package = match.group(1) if match else ""
            name = posixpath.splitext(posixpath.basename(rel))[0]
            fqn = f"{package}.{name}" if package else name
            self.class_to_file[fqn] = rel
            self.package_files[package].append(rel)
            self.file_package[rel] = package
        roots = {p.split(".")[0] + "." + p.split(".")[1] for p in self.package_files
                 if p.count(".") >= 1}
        self.project_roots = tuple(sorted(roots))

    def lookup(self, name: str) -> str | None:
        while name:
            if name in self.class_to_file:
                return self.class_to_file[name]
            if "." not in name:
                return None
            name = name.rsplit(".", 1)[0]
        return None

    def edges_for(self, rel: str, text: str):
        """Yield ("internal", path) | ("external", group) | ("unresolved", name)."""
        for match in JAVA_IMPORT_RE.finditer(text):
            is_static, name, wildcard = bool(match.group(1)), match.group(2), bool(match.group(3))
            if wildcard and not is_static and name in self.package_files:
                for target in self.package_files[name]:
                    yield "internal", target
                continue
            target = self.lookup(name)
            if target:
                yield "internal", target
            elif name.startswith(self.project_roots) and self.project_roots:
                yield "unresolved", name
            else:
                yield "external", ".".join(name.split(".")[:2])
        # Same-package classes need no import: look for their simple names.
        package = self.file_package.get(rel, "")
        body = JAVA_IMPORT_RE.sub("", text)
        for other in self.package_files.get(package, []):
            if other == rel:
                continue
            simple = posixpath.splitext(posixpath.basename(other))[0]
            if re.search(r"\b" + re.escape(simple) + r"\b", body):
                yield "internal", other


# --------------------------------------------------------------------------- Python

class PyResolver:
    SEARCH_ROOTS = ("", "src/")

    def __init__(self, file_set: set):
        self.file_set = file_set

    def module_file(self, base_dir: str, dotted: str) -> str | None:
        path = dotted.replace(".", "/")
        joined = posixpath.join(base_dir, path) if base_dir else path
        for candidate in (joined + ".py", posixpath.join(joined, "__init__.py")):
            candidate = norm(candidate)
            if candidate and candidate in self.file_set:
                return candidate
        return None

    def absolute(self, dotted: str) -> str | None:
        for root in self.SEARCH_ROOTS:
            found = self.module_file(root.rstrip("/"), dotted)
            if found:
                return found
        return None

    def edges_for(self, rel: str, text: str):
        for match in PY_IMPORT_RE.finditer(text):
            for item in match.group(1).split(","):
                dotted = item.strip().split()[0] if item.strip() else ""
                if dotted:
                    yield self._classify(self.absolute(dotted), dotted)
        seen = set()
        for regex in (PY_FROM_PAREN_RE, PY_FROM_RE):
            for match in regex.finditer(text):
                key = match.start()
                if key in seen:
                    continue
                seen.add(key)
                dots, module, names = match.group(1), match.group(2), match.group(3)
                names = [n.strip().split()[0] for n in names.replace("\n", ",").split(",")
                         if n.strip() and n.strip() != "*"]
                yield from self._from_import(rel, dots, module, names)

    def _from_import(self, rel, dots, module, names):
        if dots:
            base = posixpath.dirname(rel)
            for _ in range(len(dots) - 1):
                base = posixpath.dirname(base)
            targets = []
            for name in names:
                dotted = f"{module}.{name}" if module else name
                sub = self.module_file(base, dotted)
                if sub:
                    targets.append(sub)
            if not targets:
                if module:
                    found = self.module_file(base, module)
                else:
                    init = norm(posixpath.join(base, "__init__.py")) if base else "__init__.py"
                    found = init if init in self.file_set else None
                if found:
                    targets.append(found)
            if targets:
                for target in targets:
                    yield "internal", target
            else:
                yield "unresolved", dots + module
            return
        subs = [self.absolute(f"{module}.{name}") for name in names]
        subs = [s for s in subs if s]
        if subs:
            for target in subs:
                yield "internal", target
            return
        yield self._classify(self.absolute(module), module)

    @staticmethod
    def _classify(found, dotted):
        if found:
            return "internal", found
        top = dotted.split(".")[0]
        return "external", f"stdlib:{top}" if top in PY_STDLIB else top


# --------------------------------------------------------------------------- main

def build_graph(root: str, max_files: int, partial: dict) -> dict:
    if not os.path.isdir(root):
        raise FileNotFoundError(f"not a directory: {root}")
    root = os.path.abspath(root)
    partial["root"] = root
    is_repo = (run_git(root, "rev-parse", "--is-inside-work-tree") or "").strip() == "true"
    files, _source, _capped = list_files(root, use_git=is_repo)
    file_set = set(files)

    sources = [f for f in files if f.endswith(JS_EXTS + JAVA_EXTS + PY_EXTS)
               and not is_secret_file(f.rsplit("/", 1)[-1])]
    truncated = len(sources) > max_files
    sources = sources[:max_files]

    texts = {}
    for rel in sources:
        text = safe_read(root, rel)
        if text is not None:
            texts[rel] = text

    js = JsResolver(root, file_set)
    java = JavaIndex({r: t for r, t in texts.items() if r.endswith(JAVA_EXTS)})
    py = PyResolver(file_set)

    edges, external, unresolved = set(), Counter(), 0
    for rel, text in texts.items():
        if rel.endswith(JS_EXTS):
            results = (js.resolve(spec, rel) for spec in js_imports(text))
        elif rel.endswith(JAVA_EXTS):
            results = java.edges_for(rel, text)
        else:
            results = py.edges_for(rel, text)
        for kind, value in results:
            if kind == "internal":
                if value != rel:
                    edges.add((rel, value))
            elif kind == "external":
                external[value] += 1
            else:
                unresolved += 1

    nodes = sorted(set(texts) | {target for _, target in edges})
    in_degree = Counter(target for _, target in edges)
    hubs = [{"file": f, "imported_by": n}
            for f, n in sorted(in_degree.items(), key=lambda kv: (-kv[1], kv[0]))[:10]]

    partial.update({
        "nodes": nodes,
        "edges": [list(e) for e in sorted(edges)],
        "external": dict(sorted(external.items(), key=lambda kv: (-kv[1], kv[0]))),
        "hubs": hubs,
        "stats": {
            "files_parsed": len(texts),
            "edges": len(edges),
            "unresolved_internal": unresolved,
            "truncated": truncated,
        },
    })
    return partial


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Build a project import graph for usta.")
    parser.add_argument("root", help="project root directory")
    parser.add_argument("--max-files", type=int, default=DEFAULT_MAX_FILES)
    args = parser.parse_args(argv)

    partial: dict = {}
    try:
        result = build_graph(args.root, max(1, args.max_files), partial)
    except Exception as exc:  # report every failure as JSON, never as a traceback
        print(json.dumps({"error": f"{type(exc).__name__}: {exc}", "partial": partial},
                         indent=2, ensure_ascii=False))
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
