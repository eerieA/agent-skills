#!/usr/bin/env python3
"""Generate the plugin marketplace manifests from the skills' own frontmatter.

Layout this expects (one plugin per skill, grouped by domain for browsing):

    plugins/<domain>/<plugin>/skills/<plugin>/SKILL.md

For each plugin it writes `plugins/<domain>/<plugin>/.claude-plugin/plugin.json`,
and it writes the catalog at `.claude-plugin/marketplace.json`. All of these are
derived files: edit SKILL.md frontmatter (or the constants below), then re-run.

Usage:
    python scripts/build-manifests.py           # write every manifest
    python scripts/build-manifests.py --check   # exit 1 if any manifest is stale

No `version` field is written on purpose. Without one, Claude Code tracks the git
commit, so a push is a release. With one, every change would need a bump or other
machines would never see it.

Dependency-free (stdlib only). The frontmatter reader handles the subset the
skills use: `key: value`, quoted values, and `>` / `|` block scalars.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = ROOT / "plugins"

MARKETPLACE_NAME = "eeriea-skills"  # "agent-skills" is reserved by Anthropic
OWNER = {"name": "eerieA"}
REPO_URL = "https://github.com/eerieA/agent-skills"
MARKETPLACE_DESCRIPTION = (
    "Personal Claude Code skills for software, UI/UX, and writing work, "
    "one plugin per skill."
)


def read_frontmatter(skill_md: Path) -> dict[str, str]:
    """Return the top-level scalar keys of a SKILL.md's YAML frontmatter."""
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{skill_md}: no frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError(f"{skill_md}: unterminated frontmatter") from None

    out: dict[str, str] = {}
    body = lines[1:end]
    i = 0
    while i < len(body):
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", body[i])
        i += 1
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        if value in (">", "|", ">-", "|-"):
            block = []
            while i < len(body) and (body[i].startswith((" ", "\t")) or not body[i].strip()):
                block.append(body[i].strip())
                i += 1
            if value.startswith(">"):  # folded: lines join with spaces
                out[key] = " ".join(b for b in block if b)
            else:  # literal: keep the line breaks
                out[key] = "\n".join(block).strip()
        elif value:
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            out[key] = value
        # empty value = a nested mapping (e.g. `metadata:`); not needed here
    return out


def first_sentence(text: str) -> str:
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    return m.group(1) if m else text


def discover() -> list[dict]:
    plugins = []
    for plugin_dir in sorted(p for p in PLUGINS_DIR.glob("*/*") if p.is_dir()):
        domain, name = plugin_dir.parent.name, plugin_dir.name
        skill_md = plugin_dir / "skills" / name / "SKILL.md"
        if not skill_md.exists():
            raise ValueError(
                f"{plugin_dir.relative_to(ROOT)}: expected skills/{name}/SKILL.md "
                "(the plugin is named after its skill)"
            )
        fm = read_frontmatter(skill_md)
        if fm.get("name") != name:
            raise ValueError(
                f"{skill_md.relative_to(ROOT)}: frontmatter name {fm.get('name')!r} "
                f"does not match its folder {name!r}"
            )
        if not fm.get("description"):
            raise ValueError(f"{skill_md.relative_to(ROOT)}: missing description")
        plugins.append({
            "name": name,
            "domain": domain,
            "dir": plugin_dir,
            "description": first_sentence(fm["description"]),
        })
    names = [p["name"] for p in plugins]
    dupes = {n for n in names if names.count(n) > 1}
    if dupes:
        raise ValueError(f"plugin names must be unique across domains: {sorted(dupes)}")
    return plugins


def render(obj: dict) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def build(plugins: list[dict]) -> dict[Path, str]:
    files: dict[Path, str] = {}
    for p in plugins:
        files[p["dir"] / ".claude-plugin" / "plugin.json"] = render({
            "name": p["name"],
            "description": p["description"],
            "author": OWNER,
            "homepage": REPO_URL,
            "repository": REPO_URL,
            "keywords": [p["domain"]],
        })
    files[ROOT / ".claude-plugin" / "marketplace.json"] = render({
        "name": MARKETPLACE_NAME,
        "owner": OWNER,
        "metadata": {"description": MARKETPLACE_DESCRIPTION},
        "plugins": [
            {
                "name": p["name"],
                "source": "./" + p["dir"].relative_to(ROOT).as_posix(),
                "description": p["description"],
                "category": p["domain"],
            }
            for p in plugins
        ],
    })
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if any manifest differs from what would be generated")
    args = ap.parse_args()

    try:
        files = build(discover())
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    stale = [path for path, text in files.items()
             if not path.exists() or path.read_text(encoding="utf-8") != text]

    if args.check:
        for path in stale:
            print(f"stale: {path.relative_to(ROOT).as_posix()}", file=sys.stderr)
        return 1 if stale else 0

    for path in stale:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(files[path], encoding="utf-8", newline="\n")
        print(f"wrote {path.relative_to(ROOT).as_posix()}")
    if not stale:
        print("all manifests up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
