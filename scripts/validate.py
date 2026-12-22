#!/usr/bin/env python3
"""Validate this OpenCode config repo (Python 3.9+, stdlib only)."""
import json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".venv", "node_modules", "openviking"}
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"), re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github[_]pat_"), re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
]

def unquote(value):
    value = value.strip()
    quoted = len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'"
    return value[1:-1] if quoted else value

def parse_frontmatter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---": return None
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
    if not end: return None
    data, in_perms, current = {"permissions": []}, False, None
    for raw in lines[1:end]:
        line = raw.rstrip()
        if not line.strip(): continue
        if not line[:1].isspace():
            key, _, rest = line.partition(":")
            in_perms, current = key.strip() == "permissions", None
            if not in_perms and unquote(rest):
                data[key.strip()] = unquote(rest)
            continue
        if in_perms:
            stripped = line.strip()
            if stripped.startswith("-"):
                if current: data["permissions"].append(current)
                current, stripped = {}, stripped[1:].strip()
            if current is not None and ":" in stripped:
                key, _, value = stripped.partition(":")
                current[key.strip()] = unquote(value)
    if current: data["permissions"].append(current)
    return data

def string_end(text, start):
    i = start + 1
    while i < len(text) and text[i] != '"':
        i += 2 if text[i] == "\\" else 1
    return min(i + 1, len(text))

def strip_jsonc(text):
    out, i = [], 0
    while i < len(text):
        if text[i] == '"':
            j = string_end(text, i)
        elif text.startswith("//", i):
            i = text.find("\n", i)
            i = len(text) if i < 0 else i
            continue
        elif text.startswith("/*", i):
            i = text.find("*/", i + 2)
            i = len(text) if i < 0 else i + 2
            continue
        else:
            j = i + 1
        out.append(text[i:j])
        i = j
    s, out, i = "".join(out), [], 0
    while i < len(s):
        if s[i] == '"':
            j = string_end(s, i)
        elif s[i] == "," and s[i + 1:].lstrip()[:1] in ("}", "]"):
            i += 1
            continue
        else:
            j = i + 1
        out.append(s[i:j])
        i = j
    return "".join(out)

def main():
    errors, meta = [], {}
    agents = sorted((ROOT / "agents").glob("*.md"))
    commands = sorted((ROOT / "commands").glob("*.md"))
    for path in agents:
        rel, fm = path.relative_to(ROOT), parse_frontmatter(path)
        if fm is None:
            errors.append(f"{rel}: missing or unclosed frontmatter"); continue
        meta[path.stem] = fm
        if not fm.get("description"): errors.append(f"{rel}: missing or empty description")
        if fm.get("mode") not in {"primary", "subagent", "all"}:
            errors.append(f"{rel}: invalid mode {fm.get('mode')!r}")
    for path in commands:
        rel, fm = path.relative_to(ROOT), parse_frontmatter(path)
        if fm is None:
            errors.append(f"{rel}: missing or unclosed frontmatter"); continue
        if not fm.get("description"): errors.append(f"{rel}: missing or empty description")
        agent = fm.get("agent")
        if not agent: errors.append(f"{rel}: missing or empty agent")
        elif not (ROOT / "agents" / f"{agent}.md").is_file():
            errors.append(f"{rel}: unknown agent {agent!r}")
    for path in agents:
        for entry in (meta.get(path.stem) or {}).get("permissions", []):
            res = entry.get("resource", "")
            if entry.get("action") == "subagent" and entry.get("effect") == "allow":
                if res and res != "*" and not (ROOT / "agents" / f"{res}.md").is_file():
                    errors.append(f"{path.relative_to(ROOT)}: unknown subagent {res!r}")
    try:
        cfg = json.loads(strip_jsonc((ROOT / "opencode.jsonc").read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"opencode.jsonc: {exc}"); cfg = None
    if isinstance(cfg, dict) and cfg.get("default_agent"):
        da = cfg["default_agent"]
        if not (isinstance(da, str) and (ROOT / "agents" / f"{da}.md").is_file()):
            errors.append(f"opencode.jsonc: unknown default_agent {da!r}")
    gitignore = ROOT / ".gitignore"
    if gitignore.is_file():
        lines = {line.strip() for line in gitignore.read_text(encoding="utf-8").splitlines()}
        errors += [f".gitignore: missing required line {r!r}"
                   for r in ("service.json", "openviking/") if r not in lines]
    else:
        errors.append(".gitignore: missing")
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel_dir = Path(dirpath).relative_to(ROOT)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        if rel_dir == Path("docs"):
            dirnames[:] = [d for d in dirnames if d != "opencode"]
        for name in sorted(filenames):
            path = Path(dirpath) / name
            rel = path.relative_to(ROOT)
            if rel == Path("service.json"): continue
            try: raw = path.read_bytes()
            except OSError: continue
            if b"\x00" in raw[:8192]: continue
            text = raw.decode("utf-8", errors="ignore")
            for pattern in SECRET_PATTERNS:
                match = pattern.search(text)
                if match:
                    line_no = text.count("\n", 0, match.start()) + 1
                    errors.append(f"{rel}:{line_no}: possible secret ({pattern.pattern})")
    if errors:
        for error in errors: print(f"ERROR: {error}")
        print(f"FAILED: {len(errors)} error(s)")
        return 1
    print(f"OK: {len(agents)} agents, {len(commands)} commands validated")
    return 0

if __name__ == "__main__":
    sys.exit(main())
