"""Export a Blogger blog into an Obsidian vault of Markdown notes.

Usage:
  python sg_export.py https://you.blogspot.com vault/ [--with-ids] [--pages]

Reads only the public feed. Each post becomes "Title.md" with front matter
(title, labels, stage, published). [[links]] and callouts are kept as they are.
--with-ids also writes post_id, so sg_publish.py updates those posts later.
--pages also exports pages (/p/...) into vault/Pages/.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sg_common import STAGES, blog_base, entry_info, feed  # noqa: E402

try:
    import yaml
    from markdownify import markdownify
except ImportError:
    sys.exit("pip install markdownify PyYAML requests")


def to_md(html):
    html = re.sub(r"<mark>(.*?)</mark>", r"==\1==", html, flags=re.S)
    md = markdownify(html, heading_style="ATX", bullets="-", escape_underscores=False, escape_asterisks=False)
    md = md.replace("\\[", "[").replace("\\]", "]")
    return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"


def safe(title):
    return re.sub(r'[\\/:*?"<>|#^\[\]]', "", title).strip() or "Untitled"


def write(folder, info, with_ids):
    labels = [l for l in info["labels"] if l.lower() not in STAGES]
    stage = next((l.lower() for l in info["labels"] if l.lower() in STAGES), None)
    meta = {"title": info["title"], "labels": labels}
    if stage:
        meta["stage"] = stage
    meta["published"] = info["published"][:10]
    if with_ids:
        meta["post_id"] = info["id"]
    front = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, default_flow_style=None).strip()
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, safe(info["title"]) + ".md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"---\n{front}\n---\n\n{to_md(info['html'])}")
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("blog")
    ap.add_argument("vault")
    ap.add_argument("--with-ids", action="store_true")
    ap.add_argument("--pages", action="store_true")
    a = ap.parse_args()
    base = blog_base(a.blog)
    _, posts = feed(base, "posts", full=True)
    for e in posts:
        write(a.vault, entry_info(e), a.with_ids)
    n = len(posts)
    if a.pages:
        _, pages = feed(base, "pages", full=True)
        for e in pages:
            write(os.path.join(a.vault, "Pages"), entry_info(e), a.with_ids)
        n += len(pages)
    print(f"Exported {n} notes to {a.vault}")


if __name__ == "__main__":
    main()
