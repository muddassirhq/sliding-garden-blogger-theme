"""Check Markdown or HTML notes for syntax Sliding Garden does not render.

Usage:
  python sg_check.py note.md [more.md ...] [--blog https://you.blogspot.com]
  python sg_check.py vault/            (checks every .md inside)

With --blog, [[links]] are also checked against the titles already published.
Exit code 1 when anything is found, so it can run before a publish.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sg_common import blog_base, entry_info, feed, find_issues  # noqa: E402


def files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                for n in sorted(names):
                    if n.endswith((".md", ".html")):
                        yield os.path.join(root, n)
        else:
            yield p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--blog", help="your blog address, to check [[links]] against published titles")
    a = ap.parse_args()
    titles = None
    if a.blog:
        _, es = feed(blog_base(a.blog), "posts", full=False)
        titles = [entry_info(e)["title"] for e in es]
    total = 0
    for path in files(a.paths):
        text = open(path, encoding="utf-8").read()
        if text.startswith("---"):
            end = text.find("\n---", 3)
            if end > 0:
                text = "\n" * text[:end + 4].count("\n") + text[end + 4:]
        found = find_issues(text, is_html=path.endswith(".html"), titles=titles)
        for code, line, snip, why, fix in found:
            print(f"{path}:{line}  [{code}] {snip!r}\n    {why}. {fix}.")
        total += len(found)
    print(f"\n{total} issue(s)" if total else "All clear.")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
