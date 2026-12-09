"""Audit a Blogger blog for Sliding Garden and write DECISIONS.md.

Usage:
  python sg_audit.py https://you.blogspot.com [-o DECISIONS.md]

Reads only the public feed, so no sign-in is needed. It checks the blog's settings,
then every post, and writes a checklist. Each fix is ticked [x] when it is a safe
default and left [ ] when it needs your judgement. Edit the ticks, then run
sg_apply.py DECISIONS.md (dry run first) to make the ticked changes.
"""
import argparse
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sg_common import STAGES, blog_base, doctor, entry_info, feed, find_issues, plain_text, strip_code  # noqa: E402

ICON = {"ok": "✅", "warn": "⚠️", "fail": "❌"}


def audit(base):
    _, es = feed(base, "posts", full=True)
    posts = [entry_info(e) for e in es]
    host = urllib.parse.urlparse(base).netloc
    titles = {p["title"].strip().lower(): p for p in posts}
    auto, manual, notes = [], [], []
    for p in posts:
        ref = f"post {p['id']} | {p['title']}"
        labels = [l.lower() for l in p["labels"]]
        if not any(s in labels for s in STAGES):
            auto.append(("x", "add-label", "seedling", ref, "No growth stage yet"))
        if not [l for l in labels if l not in STAGES and l != "pinned"]:
            manual.append(f"- [ ] **{p['title']}**: no topic label, so it sits outside every folder")
        if re.search(r"\[\[[^\]|]*[#^][^\]]*\]\]", strip_code(p["html"])):
            auto.append(("x", "fix-heading-links", "-", ref, "Links to headings; the theme links to the whole note"))
        if re.search(rf"http://{re.escape(host)}/", p["html"]):
            auto.append(("x", "https-links", "-", ref, "Links to your own blog over http"))
        if re.search(rf"https?://{re.escape(host)}/\d{{4}}/\d{{2}}/[^\"'#?]+\.html", p["html"]):
            auto.append((" ", "relative-links", "-", ref, "Full addresses to your own posts; shorter paths survive a domain change"))
        for code, line, snip, why, fix in find_issues(p["html"], is_html=True):
            if code in ("heading-or-block-link", "tag"):
                continue
            manual.append(f"- [ ] **{p['title']}**: {why} (`{snip}`). {fix}.")
        text = plain_text(p["html"]).lower()
        linked = {m.lower() for m in re.findall(r"\[\[([^\]|#]+)", p["html"])}
        hrefs = set(re.findall(r'href="([^"]+)"', p["html"]))
        for t, other in titles.items():
            if other is p or len(t) < 8 or t in linked or other["url"] in hrefs or other["path"] in hrefs:
                continue
            if re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", text):
                auto.append((" ", "link-mention", other["title"], ref, f"Mentions “{other['title']}” without linking it"))
    seen = {}
    for p in posts:
        seen.setdefault(p["title"].strip().lower(), []).append(p)
    for t, ps in seen.items():
        if len(ps) > 1:
            notes.append(f"- [ ] Rename one of the {len(ps)} notes called **{ps[0]['title']}** so [[links]] can tell them apart")
    return posts, auto, manual, notes


def write(base, out):
    checks = doctor(base)
    posts, auto, manual, notes = audit(base)
    L = [f"# Sliding Garden decisions for {base}", "",
         "Tick or untick, then run `python sg_apply.py DECISIONS.md` (dry run) and `--apply` when happy.",
         "Lines in **Do by hand** are not changed by the script.", "",
         "## Blog health", "", "| | Check | Detail |", "|---|---|---|"]
    L += [f"| {ICON[s]} | {c} | {d} |" for s, c, d in checks]
    L += ["", "## Settings to change by hand", ""]
    fails = [(c, d) for s, c, d in checks if s != "ok"]
    L += [f"- [ ] {c}: {d}" for c, d in fails] or ["Nothing to change."]
    L += ["", "## Organising", "",
          "Blogger has no folders, so Sliding Garden organises by **labels**: topic labels become the sidebar folders,",
          "and `seedling` / `budding` / `evergreen` show how finished a note is. Links between notes do the rest.", ""]
    L += notes or ["No duplicate titles."]
    L += ["", f"## Fixes the script can make ({len(auto)})", "",
          "Format: `- [x] action argument | post id | title`. Untick anything you don't want.", ""]
    L += [f"- [{t}] {a} {arg} | {ref}  <!-- {why} -->" for t, a, arg, ref, why in auto] or ["Nothing to fix."]
    L += ["", f"## Do by hand ({len(manual)})", ""] + (manual or ["Nothing."])
    L += ["", f"_{len(posts)} posts checked._", ""]
    open(out, "w", encoding="utf-8").write("\n".join(L))
    return checks, auto, manual


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("blog")
    ap.add_argument("-o", "--out", default="DECISIONS.md")
    a = ap.parse_args()
    checks, auto, manual = write(blog_base(a.blog), a.out)
    for s, c, d in checks:
        print(f"{ICON[s]} {c}: {d}")
    print(f"\n{len(auto)} fix(es) the script can make, {len(manual)} to do by hand. Wrote {a.out}")


if __name__ == "__main__":
    main()
