#!/usr/bin/env python3
"""Publish the SHAREABLE skills to the public appstairs-skills repo.

Internal skills never go here (they stay in the private appstairs-team repo).
Copies each skill in PUBLIC from ~/.claude/skills, drops private files, rewrites the
public variants, strips names / internal links / ids with the scrub rules kept OUTSIDE
this repo (~/.config/appstairs-skills/scrub.json), then REFUSES to push if any
denied word is still in a file. Then validates, commits and pushes.

    python3 scripts/publish.py "what changed"
"""
import datetime, fnmatch, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.expanduser("~/.claude/skills")
SCRUB = os.path.expanduser("~/.config/appstairs-skills/scrub.json")

# Only skills that are safe to share with anyone. Add one per line, never an internal one.
PUBLIC = {
    "peak-circle": ["email-outreach", "session-clipper"],
}
# Never public, whatever PUBLIC says.
NEVER = {"appstairs-contract", "media-buying", "strategy", "relay", "tarek-focus", "bug-patrol", "growth"}

# Files that stay private (globs per skill) live in the scrub file too ("drop"),
# so guests' names never appear in this public script.
TEXT = (".md", ".py", ".js", ".sh", ".json", ".html", ".css", ".txt", ".tsx", ".ts", ".yaml", ".yml")
SKIP = shutil.ignore_patterns(".DS_Store", "__pycache__", "node_modules", "*.bak*", "out")


def placeholder_jpg(path, size, label):
    """A plain grey stand-in for a guest photo that never leaves the Mac."""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x3a3f4b:s={size}x{size}",
                    "-frames:v", "1", path], check=True)


def public_variants(skill, dst):
    if skill == "email-outreach":
        for d in ("invite", "last-call"):
            placeholder_jpg(os.path.join(dst, "templates", d, "guest-round.jpg"), 160, "guest")
        placeholder_jpg(os.path.join(dst, "templates", "guest-office.jpg"), 520, "office")
    if skill == "session-clipper":
        circle = os.path.join(dst, "kit", "studio", "src", "circle")
        reveal = open(os.path.join(SRC, skill, "kit", "studio", "src", "circle", "CircleReveal.tsx")).read()
        # Keep only what the shorts need from CircleReveal: FPS + the mixed Arabic/Latin text component.
        fps = re.search(r"^export const FPS = .*$", reveal, re.M).group(0)
        consts = "\n".join(re.findall(r"^const (?:AR|LAT|AMBER|HAS_AR|LATIN_RUN) = .*$", reveal, re.M))
        mixed = re.search(r"^export const Mixed: React\.FC.*?^};\n", reveal, re.M | re.S).group(0)
        open(os.path.join(circle, "mixed.tsx"), "w").write(
            '// FPS + mixed Arabic/Latin text, shared by the Circle templates.\nimport React from "react";\n\n'
            f"{fps}\n{consts}\n\n{mixed}")
        for f in (os.path.join(circle, "CircleYap.tsx"), os.path.join(dst, "kit", "studio", "src", "index-circle-yap.tsx")):
            s = open(f).read().replace('"./CircleReveal"', '"./mixed"').replace('"./circle/CircleReveal"', '"./circle/mixed"')
            if f.endswith("CircleYap.tsx"):
                # Real guests' words stay private: one example short shows the shape.
                start = re.search(r"^const [A-Z0-9_]+ = \{ name:", s, re.M).start()
                end = s.index("export const yapFrames")
                s = s[:start] + (
                    'const GUEST = { name: "Guest Name", role: "What they do" };\n'
                    "const HAS_AR = /[\\u0600-\\u06FF]/;\n\n"
                    "// One entry per short. src = a clip in public/circle<N>-yap/ (whole sentences, cut on pauses);\n"
                    "// caps = [from, to, text] in seconds from the clip's start, *word* = gold; punch = 1.08x push-in.\n"
                    "export const YAPS: Yap[] = [\n"
                    '  { id: "example", hook: "The *hook* line|on two lines", who: GUEST, end: END, segs: [\n'
                    '    { src: "a1", dur: 6.0, punch: false, caps: [[0.2, 1.6, "first words"], [1.6, 3.4, "the *key* word"], [3.4, 5.8, "end of the sentence"]] },\n'
                    '    { src: "a2", dur: 5.0, punch: true, caps: [[0.1, 2.4, "next sentence"], [2.4, 4.9, "the *payoff*"]] },\n'
                    "  ] },\n];\n\n") + s[end:]
            open(f, "w").write(s)
        outro = os.path.join(circle, "CircleOutro.tsx")
        s = open(outro).read()
        s = re.sub(r"(export const (?!GENERAL\b)[A-Z0-9_]+: OutroProps = \{).*?(\n\};)",
                   lambda m: m.group(1) + '\n  circleNo: 1,\n  topic: "الموضوع",\n  hook: "سؤال الحلقة؟",\n  speaker: "اسم الضيف",\n'
                   '  role: "What they do",\n  cutout: "circle-outro/empty-cut.png",\n  label: "الجاي على المسرح",\n'
                   '  dateLine: "الأربعاء · 8 م دبي",\n  cta: "احجز كرسيك مجاناً",\n  link: "اللينك في البايو",\n  seed: 3,' + m.group(2),
                   s, flags=re.S)
        open(outro, "w").write(s)
        # The decisions log is private; its rules already live in SKILL.md.
        skill_md = os.path.join(dst, "SKILL.md")
        s = open(skill_md).read()
        s = re.sub(r"\n## 6 · Reference: Circle #1.*?(?=\n## )", "\n", s, flags=re.S)
        s = s.replace("| `references/DECISIONS.md` | every call Tarek made on past Circles, newest first: read it before the plan |\n", "")
        s = s.replace("Every correction goes into this file or `~/dev/routines/session-clipper/DECISIONS.md` the same day.",
                      "Every correction goes into this file the same day.")
        open(skill_md, "w").write(s)


def scrub_tree(dst, rules):
    for base, _, files in os.walk(dst):
        for f in files:
            if not f.endswith(TEXT):
                continue
            p = os.path.join(base, f)
            s = open(p, encoding="utf-8", errors="surrogateescape").read()
            r = s
            for pat, rep in rules:
                r = re.sub(pat, rep, r, flags=re.M)
            if r != s:
                open(p, "w", encoding="utf-8", errors="surrogateescape").write(r)


def leak_check(dirs, deny):
    hits = []
    for d in dirs:
        for base, _, files in os.walk(d):
            for f in files:
                p = os.path.join(base, f)
                if any(re.search(w, f) for w in deny):
                    hits.append(f"{p}: file name")
                if not f.endswith(TEXT):
                    continue
                for i, line in enumerate(open(p, encoding="utf-8", errors="ignore"), 1):
                    for w in deny:
                        if re.search(w, line):
                            hits.append(f"{os.path.relpath(p, ROOT)}:{i}: {w}")
    return hits


def build(plugin, skills, rules, drop):
    pdir = os.path.join(ROOT, "plugins", plugin, "skills")
    shutil.rmtree(pdir, ignore_errors=True)
    os.makedirs(pdir)
    for name in skills:
        src, dst = os.path.join(SRC, name), os.path.join(pdir, name)
        if not os.path.isfile(os.path.join(src, "SKILL.md")):
            sys.exit(f"Missing skill: {src}")
        shutil.copytree(src, dst, ignore=SKIP)
        for g in drop.get(name, []):
            for base, dirs, files in os.walk(dst):
                for f in files + dirs:
                    rel = os.path.relpath(os.path.join(base, f), dst)
                    if fnmatch.fnmatch(rel, g):
                        full = os.path.join(base, f)
                        shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
        public_variants(name, dst)
        scrub_tree(dst, rules)


def bump(plugin):
    path = os.path.join(ROOT, "plugins", plugin, ".claude-plugin", "plugin.json")
    meta = json.load(open(path))
    today = datetime.date.today().strftime("%Y.%-m.%-d")
    prev = meta.get("version", "")
    n = int(prev.rsplit(".", 1)[1]) + 1 if prev.startswith(today + ".") else 1
    meta["version"] = f"{today}.{n}"
    json.dump(meta, open(path, "w"), indent=2, ensure_ascii=False)
    open(path, "a").write("\n")
    return meta["version"]


def log_change(version, note):
    """Newest first. Teammates compare their installed version with this list."""
    path = os.path.join(ROOT, "CHANGELOG.md")
    head = "# Changelog\n\nEvery publish is one version. Newest first. Your installed version: ask Claude «which peak-circle version do I have?».\n"
    body = open(path).read().split("\n", 3)[3] if os.path.exists(path) else ""
    entry = f"\n## v{version} · {datetime.date.today():%d %b %Y}\n- {note}\n"
    open(path, "w").write(head + entry + body)


def main():
    if not os.path.exists(SCRUB):
        sys.exit(f"Missing {SCRUB}: refusing to publish without the scrub rules")
    cfg = json.load(open(SCRUB))
    leaked = NEVER & {s for v in PUBLIC.values() for s in v}
    if leaked:
        sys.exit(f"Internal skills in PUBLIC: {', '.join(sorted(leaked))}")
    dry = "--dry" in sys.argv
    note = " ".join(a for a in sys.argv[1:] if a != "--dry").strip() or "update"
    for plugin, skills in PUBLIC.items():
        build(plugin, skills, cfg["replace"], cfg.get("drop", {}))
    hits = leak_check([os.path.join(ROOT, d) for d in ("plugins", "scripts", ".claude-plugin")] + [os.path.join(ROOT, "README.md")], cfg["deny"])
    if hits:
        print("\n".join(hits[:80]))
        sys.exit(f"REFUSED: {len(hits)} private words still in the files. Add a scrub rule or a DROP, then re-run.")
    if dry:
        print("Dry run clean: nothing private found. Not committed.")
        return
    versions = {p: bump(p) for p in PUBLIC}
    log_change(max(versions.values()), note)
    subprocess.run(["claude", "plugin", "validate", ROOT], check=True)
    subprocess.run(["git", "-C", ROOT, "add", "-A"], check=True)
    v = max(versions.values())
    subprocess.run(["git", "-C", ROOT, "commit", "-q", "-m", f"v{v}: {note}"], check=True)
    subprocess.run(["git", "-C", ROOT, "push", "-q", "-u", "origin", "main"], check=True)
    print(f"Published v{v}: " + ", ".join(PUBLIC))


if __name__ == "__main__":
    main()
