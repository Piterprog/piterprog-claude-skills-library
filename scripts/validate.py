#!/usr/bin/env python3
"""Validate the skills library: manifests parse, every plugin in marketplace.json
exists, every SKILL.md has valid frontmatter, names match folders, no obvious secrets."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"),
    re.compile(r"glpat-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
]
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def frontmatter(text, path):
    """Parse SKILL.md frontmatter strictly. Uses PyYAML when installed (CI installs it);
    otherwise falls back to a simple parser that rejects the usual YAML traps."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    raw = m.group(1)
    try:
        import yaml  # noqa: PLC0415
    except ImportError:
        yaml = None
    if yaml is not None:
        try:
            data = yaml.safe_load(raw)
        except yaml.YAMLError as e:
            errors.append(f"{path}: invalid YAML frontmatter: {str(e).splitlines()[0]}")
            return {}
        if not isinstance(data, dict):
            errors.append(f"{path}: frontmatter is not a mapping")
            return {}
        return {k: str(v) for k, v in data.items()}
    fields = {}
    for line in raw.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            v = v.strip()
            quoted = v[:1] in ("'", '"')
            if not quoted and (": " in v or " #" in v or v[:1] in "&*!|>%@`[{"):
                errors.append(f"{path}: frontmatter '{k.strip()}' needs quoting "
                              "(contains ': ', ' #' or starts with a YAML indicator)")
            fields[k.strip()] = v.strip("'\"")
    return fields


def check_json(path):
    try:
        return json.loads(path.read_text())
    except Exception as e:  # noqa: BLE001
        errors.append(f"{path}: invalid JSON: {e}")
        return None


market = check_json(ROOT / ".claude-plugin" / "marketplace.json") or {}
for p in market.get("plugins", []):
    pdir = (ROOT / p["source"]).resolve()
    manifest = pdir / ".claude-plugin" / "plugin.json"
    if not manifest.exists():
        errors.append(f"plugin {p['name']}: missing {manifest}")
        continue
    pj = check_json(manifest) or {}
    if pj.get("name") != p["name"]:
        errors.append(f"plugin {p['name']}: name differs in plugin.json")
    if pj.get("version") != p.get("version"):
        errors.append(f"plugin {p['name']}: version differs between marketplace.json and plugin.json")
    if not list(pdir.glob("skills/*/SKILL.md")):
        errors.append(f"plugin {p['name']}: no skills/*/SKILL.md")

for skill in list(ROOT.glob("plugins/*/skills/*/SKILL.md")) + [ROOT / "templates/skill/SKILL.md"]:
    fm = frontmatter(skill.read_text(), skill)
    folder = skill.parent.name
    if fm is None:
        errors.append(f"{skill}: missing frontmatter")
        continue
    if "templates" in skill.parts:
        continue  # template: YAML must parse, placeholder name is expected
    if fm.get("name") != folder:
        errors.append(f"{skill}: name '{fm.get('name')}' != folder '{folder}'")
    if not NAME_RE.match(fm.get("name", "")):
        errors.append(f"{skill}: bad name (lowercase, digits, hyphens)")
    desc = fm.get("description", "")
    if not desc:
        errors.append(f"{skill}: empty description")
    elif len(desc) > 1024:
        errors.append(f"{skill}: description longer than 1024 chars")

for f in ROOT.rglob("*"):
    if f.is_file() and ".git" not in f.parts:
        try:
            text = f.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"{f}: looks like a secret ({pat.pattern[:20]}...)")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("OK")
