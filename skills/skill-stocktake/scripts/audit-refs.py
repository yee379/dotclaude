#!/usr/bin/env python3
"""audit-refs.py — cross-file consistency audit for a skills directory.

Usage: audit-refs.py [SKILLS_DIR]      (default: ~/.claude/skills)

Output: one line per finding, "CATEGORY path:line detail", then a count. Prints
"No findings." when clean. The exit status is always 0: findings are advisory
input for the stocktake, not a gate.

Checks:
  FRONTMATTER  missing frontmatter, or `name` differs from the directory name
  DESCRIPTION  `description:` value over 500 characters (value only, not triggers)
  SLASH        `/skill` reference to a skill that does not exist
  CITE         `skill` § Heading citation with no matching heading
  PATH         explicit skill path, markdown link, or references/ file that does not resolve
  RETIRED      a spelling listed under "Retired spellings" in references/shared-vocabulary.md
  COHERENCE    SKILL.md says a reference always loads while the reference is conditional, or the reverse
"""
import os
import re
import sys

SKILLS_DIR = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/.claude/skills")
HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB = os.path.join(HERE, "..", "references", "shared-vocabulary.md")

# Slash tokens that are URL paths or host commands, not skills.
NON_SKILL_SLASH = {"healthz", "readyz", "metrics", "login", "signin", "auth", "sso", "tmp",
                   "compact", "init", "health", "skill", "claw", "grill-me"}
# Link targets that are examples or placeholders, not files.
PLACEHOLDER = re.compile(r"NNN|\.\.\.|slug|url|todo/|<|\$|^\d{3}-", re.I)
DESCRIPTION_LIMIT = 500
# The stocktake's own documents quote illustrative paths and the retired spellings themselves,
# so PATH and RETIRED findings are suppressed there.
EXAMPLE_SKILLS = {"skill-stocktake"}

findings = []


def report(category, path, line, detail):
    rel = os.path.relpath(path, SKILLS_DIR)
    if category in ("PATH", "RETIRED") and rel.split(os.sep)[0] in EXAMPLE_SKILLS:
        return
    findings.append(f"{category} {rel}:{line} {detail}")


def list_skills():
    return sorted(d for d in os.listdir(SKILLS_DIR)
                  if not d.startswith(".") and d != "synced"
                  and os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md")))


def list_files(skill):
    out = []
    for dp, dn, fn in os.walk(os.path.join(SKILLS_DIR, skill)):
        dn[:] = [x for x in dn if not x.startswith(".")]
        out += [os.path.join(dp, x) for x in fn if x.endswith(".md")]
    return sorted(out)


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read().split("\n")


def load_retired():
    rules = []
    if not os.path.isfile(VOCAB):
        return rules
    block = False
    for line in read_lines(VOCAB):
        if line.startswith("```retired"):
            block = True
        elif line.startswith("```"):
            block = False
        elif block and line.strip():
            parts = [p.strip() for p in line.split("==>")]
            rules.append((re.compile(parts[0]), parts[1] if len(parts) > 1 else "",
                          re.compile(parts[2]) if len(parts) > 2 and parts[2] else None))
    return rules


def frontmatter(lines):
    if not lines or lines[0] != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i] == "---":
            return lines[1:i]
    return None


def description_of(fm):
    for i, line in enumerate(fm):
        if line.startswith("description:"):
            value = line[len("description:"):].strip()
            j = i + 1
            while j < len(fm) and fm[j][:1] in (" ", "\t"):
                value += " " + fm[j].strip()
                j += 1
            return value.strip("\"'")
    return None


skills = list_skills()
files = {s: list_files(s) for s in skills}
headings = {s: [] for s in skills}
for s in skills:
    for p in files[s]:
        in_fence = False
        for line in read_lines(p):
            if line.startswith("```"):
                in_fence = not in_fence
            elif not in_fence and re.match(r"#{1,6}\s+", line):
                headings[s].append(line.lstrip("#").strip().lower())

retired = load_retired()

for s in skills:
    skill_md = os.path.join(SKILLS_DIR, s, "SKILL.md")
    fm = frontmatter(read_lines(skill_md))
    if fm is None:
        report("FRONTMATTER", skill_md, 1, "no frontmatter")
    else:
        name = next((l.split(":", 1)[1].strip().strip("\"'") for l in fm if l.startswith("name:")), None)
        if name != s:
            report("FRONTMATTER", skill_md, 1, f"name {name!r} differs from directory {s!r}")
        desc = description_of(fm)
        if desc and len(desc) > DESCRIPTION_LIMIT:
            report("DESCRIPTION", skill_md, 1, f"{len(desc)} characters, limit {DESCRIPTION_LIMIT}")

    for p in files[s]:
        lines = read_lines(p)
        in_fence = False
        for n, line in enumerate(lines, 1):
            if line.startswith("```"):
                in_fence = not in_fence
            if not in_fence:
                for m in re.finditer(r"`/([a-z][a-z0-9-]+)`", line):
                    if m.group(1) not in skills and m.group(1) not in NON_SKILL_SLASH:
                        report("SLASH", p, n, f"/{m.group(1)} is not a skill")
                for m in re.finditer(r"`/?([a-z][a-z0-9-]+)`\s+§\s*([A-Z][A-Za-z0-9 &/-]{3,50})", line):
                    if m.group(1) in skills:
                        key = " ".join(m.group(2).strip().lower().split()[:2])
                        if not any(key in h for h in headings[m.group(1)]):
                            report("CITE", p, n, f"{m.group(1)} has no heading matching '{m.group(2).strip()}'")
            for m in re.finditer(r"~/\.claude/skills/([a-z0-9-]+)/([A-Za-z0-9._/-]+\.[a-z]+)", line):
                if not os.path.exists(os.path.join(SKILLS_DIR, m.group(1), m.group(2))):
                    report("PATH", p, n, m.group(0))
            for m in re.finditer(r"\]\(([^)\s]+)\)", line):
                target = m.group(1).split("#")[0]
                if (target and not target.startswith(("http", "mailto:")) and not PLACEHOLDER.search(target)
                        and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), target)))):
                    report("PATH", p, n, f"link {m.group(1)}")
            for m in re.finditer(r"(?<![\w/.-])(references/[A-Za-z0-9._-]+\.[a-z]+)", line):
                rel = m.group(1)
                if os.path.exists(os.path.join(SKILLS_DIR, s, rel)):
                    continue
                owners = [o for o in skills if os.path.exists(os.path.join(SKILLS_DIR, o, rel))]
                context = " ".join(lines[max(0, n - 2):n + 2])
                if owners and any(o in context for o in owners):
                    continue
                report("PATH", p, n, f"{rel} is not in {s}")
            for pattern, replacement, allow in retired:
                if pattern.search(line) and not (allow and allow.search(line)):
                    report("RETIRED", p, n, f"'{pattern.pattern}' -> {replacement}")

    # SKILL.md versus the references it loads: "always" against a conditional trigger.
    lines = read_lines(skill_md)
    for n, line in enumerate(lines, 1):
        for m in re.finditer(r"references/([A-Za-z0-9._-]+\.md)", line):
            ref = os.path.join(SKILLS_DIR, s, "references", m.group(1))
            if not os.path.isfile(ref):
                continue
            context = " ".join(lines[max(0, n - 2):n + 1]).lower()
            head = " ".join(read_lines(ref)[:12]).lower()
            says_always = "always" in context
            ref_always = "trigger:** always" in head or "trigger: always" in head
            ref_conditional = bool(re.search(r"\bskip\b|only when|only if|trigger:\**\s+(?!always)", head))
            if says_always and ref_conditional and not ref_always:
                report("COHERENCE", skill_md, n, f"says 'always'; references/{m.group(1)} is conditional")
            elif ref_always and re.search(r"only when|only if|\bskip\b", context):
                report("COHERENCE", skill_md, n, f"conditional; references/{m.group(1)} says 'Trigger: always'")

if findings:
    print("\n".join(findings))
    print(f"{len(findings)} findings (advisory).")
else:
    print("No findings.")
