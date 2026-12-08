#!/usr/bin/env python3
"""Scan a project and print a JSON summary for the usta skill.

Standard library only, Python 3.8+.

Safety: the scanner never opens .env files or other secret files. It reports
their names, never their contents.

Usage:
    python3 scan_project.py <project-root> [--max-depth N] [--max-tree-lines N]

Exit codes: 0 on success; 1 with {"error": ..., "partial": {...}} on failure.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import posixpath
import re
import subprocess
import sys
from collections import Counter

SCANNER_VERSION = "0.1.0"

DEFAULT_MAX_DEPTH = 4
DEFAULT_MAX_TREE_LINES = 400
MAX_FILES = 50000
MAX_LOC_FILE_BYTES = 2 * 1024 * 1024
MAX_SNIFF_BYTES = 64 * 1024
MAX_LIST_ITEMS = 60

EXCLUDED_DIRS = frozenset({
    "node_modules", ".git", "dist", "build", "target", ".next", "venv", ".venv",
    # Agent config folders (.claude, .agents, .codex) hold, for a per-project install,
    # usta itself; they are tooling, not project code.
    "__pycache__", ".learn", ".claude", ".agents", ".codex", ".gradle", ".turbo", ".cache", "coverage",
    ".pytest_cache", ".mypy_cache", ".tox", ".idea", ".nuxt", ".svelte-kit",
    ".parcel-cache", ".vercel", ".serverless",
})

LOCK_FILES = frozenset({
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock",
    "poetry.lock", "Pipfile.lock", "Cargo.lock", "composer.lock", "Gemfile.lock",
    "go.sum", "uv.lock",
})

# Files whose contents are never opened, even just to count lines.
SECRET_FILE_PATTERNS = (
    "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore", "id_rsa*",
    "id_ed25519*", "credentials*.json", "*.secret", "secrets.*",
)

LANGUAGES = {
    ".ts": "TypeScript", ".tsx": "TypeScript", ".mts": "TypeScript", ".cts": "TypeScript",
    ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin", ".scala": "Scala", ".groovy": "Groovy",
    ".py": "Python", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
    ".cs": "C#", ".swift": "Swift", ".dart": "Dart", ".c": "C", ".h": "C",
    ".cpp": "C++", ".hpp": "C++",
    ".vue": "Vue", ".svelte": "Svelte", ".astro": "Astro",
    ".html": "HTML", ".css": "CSS", ".scss": "SCSS", ".sass": "Sass", ".less": "Less",
    ".sql": "SQL", ".prisma": "Prisma", ".graphql": "GraphQL", ".gql": "GraphQL",
    ".sh": "Shell", ".ps1": "PowerShell",
    ".json": "JSON", ".yml": "YAML", ".yaml": "YAML", ".toml": "TOML", ".xml": "XML",
    ".properties": "Properties", ".md": "Markdown", ".mdx": "MDX",
}

CONFIG_PATTERNS = (
    "package.json", "tsconfig*.json", "jsconfig.json", "next.config.*", "vite.config.*",
    "nuxt.config.*", "svelte.config.*", "astro.config.*", "angular.json",
    "tailwind.config.*", "postcss.config.*", "eslint.config.*", ".eslintrc*",
    ".prettierrc*", "prettier.config.*", "babel.config.*", ".babelrc", "webpack.config.*",
    "jest.config.*", "vitest.config.*", "playwright.config.*", "cypress.config.*",
    "nodemon.json", "nest-cli.json", "turbo.json", "pnpm-workspace.yaml", "lerna.json",
    "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "gradle.properties", "application.properties", "application.yml", "application.yaml",
    "application-*.properties", "application-*.yml", "application-*.yaml",
    "pyproject.toml", "requirements*.txt", "setup.cfg", "setup.py", "Pipfile",
    "tox.ini", "pytest.ini", "go.mod", "Cargo.toml", "Makefile", "drizzle.config.*",
)

DEPLOY_PATTERNS = (
    "Dockerfile", "Dockerfile.*", "docker-compose*.yml", "docker-compose*.yaml",
    "compose.yml", "compose.yaml", "Procfile", "vercel.json", "netlify.toml", "fly.toml",
    "render.yaml", "railway.json", "app.yaml", "serverless.yml",
)

TEST_DIR_NAMES = frozenset({"test", "tests", "__tests__", "spec", "specs", "e2e", "cypress"})

# Deep support = the skill ships a references/stacks/<file>.md for it.
STACK_REFERENCES = {
    "nextjs": "react-nextjs",
    "react": "react-nextjs",
    "react-vite": "react-nextjs",
    "react-cra": "react-nextjs",
    "express": "node-express",
    "node": "node-express",
    "spring-boot": "spring-boot",
}

JS_LIBRARIES = (
    "@prisma/client", "prisma", "drizzle-orm", "typeorm", "sequelize", "mongoose", "knex",
    "pg", "mysql2", "sqlite3", "better-sqlite3", "mongodb", "@supabase/supabase-js",
    "firebase", "redis", "ioredis",
    "zustand", "redux", "@reduxjs/toolkit", "jotai", "recoil", "mobx",
    "@tanstack/react-query", "swr", "@apollo/client", "@trpc/server", "@trpc/client",
    "graphql", "@apollo/server",
    "next-auth", "@auth/core", "@clerk/nextjs", "lucia", "passport", "jsonwebtoken",
    "express-session", "bcrypt", "bcryptjs", "argon2",
    "zod", "yup", "joi", "class-validator", "react-hook-form",
    "tailwindcss", "styled-components", "@emotion/react", "@mui/material",
    "axios", "socket.io", "stripe", "body-parser", "cors", "helmet", "dotenv",
)

JAVA_LIBRARY_HINTS = (
    ("spring-boot-starter-web", "spring-web"),
    ("spring-boot-starter-webflux", "spring-webflux"),
    ("spring-boot-starter-data-jpa", "spring-data-jpa"),
    ("spring-boot-starter-security", "spring-security"),
    ("spring-boot-starter-validation", "bean-validation"),
    ("spring-boot-starter-data-mongodb", "spring-data-mongodb"),
    ("flyway", "flyway"),
    ("liquibase", "liquibase"),
    ("lombok", "lombok"),
    ("mapstruct", "mapstruct"),
    ("postgresql", "postgresql"),
    ("mysql", "mysql"),
    ("h2database", "h2"),
)

PYTHON_FRAMEWORKS = ("django", "fastapi", "flask")


# --------------------------------------------------------------------------- helpers

def is_env_file(name: str) -> bool:
    """True for .env, .env.local, .envrc, production.env and similar."""
    return name.startswith(".env") or name.endswith(".env")


def is_secret_file(name: str) -> bool:
    return is_env_file(name) or any(fnmatch.fnmatch(name, p) for p in SECRET_FILE_PATTERNS)


def has_excluded_part(relpath: str) -> bool:
    return any(part in EXCLUDED_DIRS for part in relpath.split("/")[:-1])


def read_text(path: str, limit: int | None = None) -> str:
    """Read a text file. Callers must never pass a secret file."""
    if is_secret_file(os.path.basename(path)):
        raise ValueError("refusing to read a secret file")
    with open(path, "rb") as handle:
        data = handle.read(limit) if limit else handle.read()
    return data.decode("utf-8", "replace")


def run_git(root: str, *args: str, timeout: int = 30) -> str | None:
    cmd = ["git", "-C", root, "-c", "core.quotepath=off", *args]
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.decode("utf-8", "replace")


def major_x(spec: str | None) -> str | None:
    if not spec:
        return None
    match = re.search(r"(\d+)(?:\.\d+)*", spec)
    return f"{match.group(1)}.x" if match else spec


def capped(items, limit=MAX_LIST_ITEMS):
    items = list(items)
    return items[:limit]


# --------------------------------------------------------------------------- .gitignore (fallback)

def _glob_to_regex(pattern: str) -> str:
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
            continue
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        char = pattern[i]
        if char == "*":
            out.append("[^/]*")
        elif char == "?":
            out.append("[^/]")
        elif char == "[":
            end = pattern.find("]", i + 1)
            if end == -1:
                out.append(re.escape(char))
            else:
                out.append(pattern[i:end + 1].replace("[!", "[^"))
                i = end
        else:
            out.append(re.escape(char))
        i += 1
    return "^" + "".join(out) + "$"


def load_gitignore(root: str) -> list:
    """Parse the root .gitignore into rules. An approximation of git's rules,
    used only when the project is not a git repository."""
    path = os.path.join(root, ".gitignore")
    rules = []
    try:
        lines = read_text(path).splitlines()
    except (OSError, ValueError):
        return rules
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        negate = line.startswith("!")
        if negate:
            line = line[1:]
        dir_only = line.endswith("/")
        line = line.rstrip("/")
        anchored = "/" in line
        line = line.lstrip("/")
        if not line:
            continue
        rules.append((re.compile(_glob_to_regex(line)), negate, dir_only, anchored))
    return rules


def is_ignored(rules: list, relpath: str, is_dir: bool) -> bool:
    ignored = False
    name = relpath.rsplit("/", 1)[-1]
    for regex, negate, dir_only, anchored in rules:
        if dir_only and not is_dir:
            continue
        if regex.match(relpath if anchored else name):
            ignored = not negate
    return ignored


# --------------------------------------------------------------------------- file listing

def list_files(root: str, use_git: bool = True):
    """Return (files, source, capped). Paths are POSIX-style and relative to root.

    In a git repository the list comes from `git ls-files`, which applies every
    .gitignore rule exactly. Otherwise the tree is walked with the default
    exclusions plus an approximation of the root .gitignore.
    """
    if use_git:
        output = run_git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
        if output:
            files = []
            for rel in output.split("\0"):
                if not rel or has_excluded_part(rel):
                    continue
                if os.path.isfile(os.path.join(root, rel)):
                    files.append(rel)
                if len(files) >= MAX_FILES:
                    return sorted(files), "git", True
            if files:
                return sorted(files), "git", False

    rules = load_gitignore(root)
    files, hit_cap = [], False
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
        rel_dir = "" if rel_dir == "." else rel_dir
        keep = []
        for d in dirnames:
            rel = f"{rel_dir}/{d}" if rel_dir else d
            if d in EXCLUDED_DIRS or is_ignored(rules, rel, True):
                continue
            keep.append(d)
        dirnames[:] = sorted(keep)
        for name in filenames:
            rel = f"{rel_dir}/{name}" if rel_dir else name
            if is_ignored(rules, rel, False):
                continue
            files.append(rel)
            if len(files) >= MAX_FILES:
                hit_cap = True
                break
        if hit_cap:
            break
    return sorted(files), "walk", hit_cap


def find_env_files(root: str, max_depth: int = 4) -> list:
    """Find env files by name only (they are usually git-ignored). Never opens them."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
        rel_dir = "" if rel_dir == "." else rel_dir
        depth = 0 if not rel_dir else rel_dir.count("/") + 1
        dirnames[:] = [] if depth >= max_depth else sorted(
            d for d in dirnames if d not in EXCLUDED_DIRS)
        for name in filenames:
            if is_env_file(name):
                found.append(f"{rel_dir}/{name}" if rel_dir else name)
    return sorted(found)


# --------------------------------------------------------------------------- git

def git_info(root: str) -> dict:
    info = {"is_repo": False, "head": None, "branch": None, "dirty": None}
    if (run_git(root, "rev-parse", "--is-inside-work-tree") or "").strip() != "true":
        return info
    info["is_repo"] = True
    head = run_git(root, "rev-parse", "--short", "HEAD")
    info["head"] = head.strip() if head else None
    branch = run_git(root, "rev-parse", "--abbrev-ref", "HEAD")
    info["branch"] = branch.strip() if branch else None
    status = run_git(root, "status", "--porcelain")
    info["dirty"] = bool(status and status.strip()) if status is not None else None
    return info


# --------------------------------------------------------------------------- stacks

def _stack(name, version, evidence, **extra):
    reference = STACK_REFERENCES.get(name)
    entry = {
        "name": name,
        "version": version,
        "evidence": evidence,
        "reference": reference,
        "support": "deep" if reference else "detection-only",
    }
    entry.update(extra)
    return entry


def _detect_package_json(root, rel, stacks, libraries):
    try:
        data = json.loads(read_text(os.path.join(root, rel)))
    except (OSError, ValueError):
        return
    if not isinstance(data, dict):
        return
    deps = {}
    for key in ("dependencies", "devDependencies", "peerDependencies"):
        section = data.get(key)
        if isinstance(section, dict):
            deps.update(section)

    for lib in JS_LIBRARIES:
        if lib in deps:
            libraries.add(lib)

    found_framework = False
    if "next" in deps:
        stacks.append(_stack("nextjs", major_x(deps["next"]), rel))
        found_framework = True
    elif "react" in deps:
        if "vite" in deps:
            name = "react-vite"
        elif "react-scripts" in deps:
            name = "react-cra"
        else:
            name = "react"
        stacks.append(_stack(name, major_x(deps["react"]), rel))
        found_framework = True
    if "@nestjs/core" in deps:
        stacks.append(_stack("nestjs", major_x(deps["@nestjs/core"]), rel))
        found_framework = True
    elif "express" in deps:
        stacks.append(_stack("express", major_x(deps["express"]), rel))
        found_framework = True
    for other, dep in (("fastify", "fastify"), ("koa", "koa"), ("nuxt", "nuxt"),
                       ("vue", "vue"), ("sveltekit", "@sveltejs/kit"),
                       ("angular", "@angular/core")):
        if dep in deps and not (other == "vue" and "nuxt" in deps):
            stacks.append(_stack(other, major_x(deps[dep]), rel))
            found_framework = True
    if not found_framework and deps:
        stacks.append(_stack("node", None, rel))


def _detect_maven(root, rel, stacks, libraries):
    try:
        text = read_text(os.path.join(root, rel))
    except (OSError, ValueError):
        return
    for needle, lib in JAVA_LIBRARY_HINTS:
        if needle in text:
            libraries.add(lib)
    if "spring-boot" not in text:
        stacks.append(_stack("java-maven", None, rel))
        return
    match = re.search(
        r"<artifactId>spring-boot-starter-parent</artifactId>\s*<version>([^<]+)</version>", text)
    if not match:
        match = re.search(r"<spring-boot\.version>([^<]+)</spring-boot\.version>", text)
    stacks.append(_stack("spring-boot", major_x(match.group(1)) if match else None, rel,
                         build="maven"))


def _detect_gradle(root, rel, stacks, libraries):
    try:
        text = read_text(os.path.join(root, rel))
    except (OSError, ValueError):
        return
    for needle, lib in JAVA_LIBRARY_HINTS:
        if needle in text:
            libraries.add(lib)
    if "org.springframework.boot" not in text:
        stacks.append(_stack("java-gradle", None, rel))
        return
    match = re.search(r"org\.springframework\.boot[\"']\)?\s+version\s+[\"']([^\"']+)", text)
    stacks.append(_stack("spring-boot", major_x(match.group(1)) if match else None, rel,
                         build="gradle"))


def _detect_python(root, rel, stacks, seen):
    try:
        text = read_text(os.path.join(root, rel))
    except (OSError, ValueError):
        return
    for framework in PYTHON_FRAMEWORKS:
        if framework in seen:
            continue
        if re.search(r"(?<![\w-])" + framework + r"(?![\w-])", text, re.IGNORECASE):
            match = re.search(framework + r"\s*[=~<>!]=\s*v?([\d.]+)", text, re.IGNORECASE)
            stacks.append(_stack(framework, major_x(match.group(1)) if match else None, rel))
            seen.add(framework)


def detect_stacks(root: str, files: list):
    stacks, libraries, python_seen = [], set(), set()
    manifests = [f for f in files if f.count("/") <= 2]
    python_manifests = []
    for rel in manifests:
        name = rel.rsplit("/", 1)[-1]
        if name == "package.json":
            _detect_package_json(root, rel, stacks, libraries)
        elif name == "pom.xml":
            _detect_maven(root, rel, stacks, libraries)
        elif name in ("build.gradle", "build.gradle.kts"):
            _detect_gradle(root, rel, stacks, libraries)
        elif name in ("requirements.txt", "pyproject.toml", "Pipfile", "setup.py", "setup.cfg"):
            python_manifests.append(rel)
        elif name == "go.mod":
            stacks.append(_stack("go", None, rel))
        elif name == "Cargo.toml":
            stacks.append(_stack("rust", None, rel))
    for rel in python_manifests:
        _detect_python(root, rel, stacks, python_seen)
    if "manage.py" in files and "django" not in python_seen:
        stacks.append(_stack("django", None, "manage.py"))
    if python_manifests and not python_seen:
        stacks.append(_stack("python", None, python_manifests[0]))
    return stacks, sorted(libraries)


# --------------------------------------------------------------------------- entry points

def _js_entry_candidates():
    exts = (".tsx", ".ts", ".jsx", ".js", ".mjs")
    bases = (
        "app/layout", "app/page", "src/app/layout", "src/app/page",
        "pages/_app", "pages/index", "src/pages/_app", "src/pages/index",
        "middleware", "src/middleware",
        "src/main", "src/index", "src/App",
        "server", "app", "index", "src/server", "src/app",
    )
    for base in bases:
        for ext in exts:
            yield base + ext


PY_ENTRY_CANDIDATES = (
    "manage.py", "main.py", "app.py", "wsgi.py", "asgi.py", "src/main.py", "app/main.py",
)


def _package_json_entries(root, files):
    entries = []
    if "package.json" not in files:
        return entries
    try:
        data = json.loads(read_text(os.path.join(root, "package.json")))
    except (OSError, ValueError):
        return entries
    if not isinstance(data, dict):
        return entries
    main = data.get("main")
    if isinstance(main, str):
        entries.append(posixpath.normpath(main))
    scripts = data.get("scripts") if isinstance(data.get("scripts"), dict) else {}
    for key in ("start", "dev"):
        command = scripts.get(key)
        if not isinstance(command, str):
            continue
        for match in re.finditer(r"(?:node|nodemon|ts-node|tsx|bun)\s+(?:--?\S+\s+)*([\w./-]+\.[cm]?[jt]s)",
                                 command):
            entries.append(posixpath.normpath(match.group(1)))
    return entries


def find_entry_points(root: str, files: list) -> list:
    file_set = set(files)
    entries = []
    if "index.html" in file_set and any(f.startswith("src/main.") for f in file_set):
        entries.append("index.html")
    for candidate in _js_entry_candidates():
        if candidate in file_set:
            entries.append(candidate)
    entries.extend(e for e in _package_json_entries(root, files) if e in file_set)
    for candidate in PY_ENTRY_CANDIDATES:
        if candidate in file_set:
            entries.append(candidate)

    java_files = [f for f in files if f.endswith((".java", ".kt")) and "/test/" not in f]
    for rel in java_files[:2000]:
        try:
            head = read_text(os.path.join(root, rel), MAX_SNIFF_BYTES)
        except (OSError, ValueError):
            continue
        if "@SpringBootApplication" in head or re.search(r"static\s+void\s+main\s*\(", head):
            entries.append(rel)

    seen, ordered = set(), []
    for entry in entries:
        if entry not in seen:
            seen.add(entry)
            ordered.append(entry)
    return ordered


# --------------------------------------------------------------------------- notable & config

def _matches(name: str, patterns) -> bool:
    return any(fnmatch.fnmatch(name, p) for p in patterns)


SECURITY_HINT = re.compile(r"(auth|session|security|jwt|passport|cors|middleware|permission)")
CODE_EXTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".java", ".kt", ".py")


def find_notable(files: list, env_files: list) -> list:
    notable = []
    migration_dirs = set()
    for rel in files:
        name = rel.rsplit("/", 1)[-1]
        lower = name.lower()
        parts = rel.split("/")
        if is_env_file(name):
            continue  # listed from env_files below, names only
        if name == "schema.prisma" or fnmatch.fnmatch(name, "drizzle.config.*"):
            notable.append(rel)
        elif fnmatch.fnmatch(name, "middleware.*") or fnmatch.fnmatch(name, "instrumentation.*"):
            notable.append(rel)
        elif _matches(name, DEPLOY_PATTERNS):
            notable.append(rel)
        elif len(parts) >= 3 and parts[0] == ".github" and parts[1] == "workflows":
            notable.append(rel)
        elif rel.count("/") == 0 and lower.startswith("readme"):
            notable.append(rel)
        elif lower.startswith(("openapi", "swagger")) and lower.endswith((".yml", ".yaml", ".json")):
            notable.append(rel)
        elif lower.endswith(".sql") and rel.count("/") <= 2:
            notable.append(rel)
        elif (SECURITY_HINT.search("/".join(parts[-3:]).lower())
              and lower.endswith(CODE_EXTS)
              and not any(p in TEST_DIR_NAMES for p in parts)):
            notable.append(rel)
        for i, part in enumerate(parts[:-1]):
            if part in ("migrations", "migration"):
                migration_dirs.add("/".join(parts[:i + 1]) + "/")
    notable.extend(sorted(migration_dirs))
    notable.extend(env_files)
    seen, ordered = set(), []
    for item in notable:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return capped(ordered)


def find_config_files(files: list) -> list:
    return capped(f for f in files if _matches(f.rsplit("/", 1)[-1], CONFIG_PATTERNS))


def find_test_dirs(files: list) -> list:
    dirs = set()
    for rel in files:
        parts = rel.split("/")[:-1]
        for i, part in enumerate(parts):
            if part in TEST_DIR_NAMES:
                dirs.add("/".join(parts[:i + 1]))
                break
    return capped(sorted(dirs))


# --------------------------------------------------------------------------- languages & size

def measure(root: str, files: list):
    languages = Counter()
    loc = 0
    for rel in files:
        name = rel.rsplit("/", 1)[-1]
        ext = os.path.splitext(name)[1].lower()
        language = LANGUAGES.get(ext)
        if not language:
            continue
        languages[language] += 1
        if name in LOCK_FILES or is_secret_file(name):
            continue
        path = os.path.join(root, rel)
        try:
            if os.path.getsize(path) > MAX_LOC_FILE_BYTES:
                continue
            with open(path, "rb") as handle:
                data = handle.read()
        except OSError:
            continue
        if b"\0" in data[:1024]:
            continue
        loc += data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)
    return dict(languages.most_common()), loc


# --------------------------------------------------------------------------- tree

def build_tree(files: list, max_depth: int, max_lines: int):
    """Render a depth-limited ASCII tree. Returns (text, truncated, depth_limited)."""
    root: dict = {}
    for rel in files:
        node = root
        parts = rel.split("/")
        for part in parts[:-1]:
            node = node.setdefault(part + "/", {})
        node[parts[-1]] = None

    def count(node) -> int:
        return sum(1 if child is None else count(child) for child in node.values())

    lines: list = []
    state = {"truncated": False, "depth_limited": False}

    def walk(node, prefix: str, depth: int):
        entries = sorted(node.items(), key=lambda kv: (kv[1] is None, kv[0].lower()))
        for index, (name, child) in enumerate(entries):
            if len(lines) >= max_lines:
                state["truncated"] = True
                return
            last = index == len(entries) - 1
            connector = "`-- " if last else "|-- "
            if child is None:
                lines.append(prefix + connector + name)
            elif depth >= max_depth:
                total = count(child)
                lines.append(f"{prefix}{connector}{name} ({total} file{'s' if total != 1 else ''})")
                state["depth_limited"] = True
            else:
                lines.append(prefix + connector + name)
                walk(child, prefix + ("    " if last else "|   "), depth + 1)

    walk(root, "", 1)
    if state["truncated"]:
        lines.append(f"... (tree truncated at {max_lines} lines)")
    return "\n".join(lines), state["truncated"], state["depth_limited"]


# --------------------------------------------------------------------------- main

def scan(root: str, max_depth: int, max_tree_lines: int, partial: dict) -> dict:
    if not os.path.isdir(root):
        raise FileNotFoundError(f"not a directory: {root}")
    root = os.path.abspath(root)
    partial["root"] = root
    partial["scanner"] = {"version": SCANNER_VERSION}

    partial["git"] = git_info(root)
    files, source, files_capped = list_files(root, use_git=partial["git"]["is_repo"])
    partial["scanner"]["file_source"] = source

    env_files = sorted(set(find_env_files(root)) | {f for f in files
                                                     if is_env_file(f.rsplit("/", 1)[-1])})
    partial["env_files"] = env_files
    partial["stacks"], partial["libraries"] = detect_stacks(root, files)
    partial["languages"], loc = measure(root, files)
    partial["entry_points"] = find_entry_points(root, files)
    tree, tree_truncated, depth_limited = build_tree(files, max_depth, max_tree_lines)
    partial["tree"] = tree
    partial["notable_files"] = find_notable(files, env_files)
    partial["config_files"] = find_config_files(files)
    partial["test_dirs"] = find_test_dirs(files)
    partial["size"] = {"files": len(files), "loc": loc}
    partial["limits"] = {
        "max_depth": max_depth,
        "max_tree_lines": max_tree_lines,
        "tree_truncated": tree_truncated,
        "tree_depth_limited": depth_limited,
        "files_capped": files_capped,
    }
    partial["notes"] = ["env file contents are never read; only their names are listed"]
    return partial


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Scan a project for the usta skill.")
    parser.add_argument("root", help="project root directory")
    parser.add_argument("--max-depth", type=int, default=DEFAULT_MAX_DEPTH)
    parser.add_argument("--max-tree-lines", type=int, default=DEFAULT_MAX_TREE_LINES)
    args = parser.parse_args(argv)

    partial: dict = {}
    try:
        result = scan(args.root, max(1, args.max_depth), max(1, args.max_tree_lines), partial)
    except Exception as exc:  # report every failure as JSON, never as a traceback
        print(json.dumps({"error": f"{type(exc).__name__}: {exc}", "partial": partial},
                         indent=2, ensure_ascii=False))
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
