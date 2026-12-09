"""Make the ticked changes from DECISIONS.md on your blog.

Usage:
  python sg_apply.py DECISIONS.md --blog https://you.blogspot.com           (dry run, changes nothing)
  python sg_apply.py DECISIONS.md --blog https://you.blogspot.com --apply   (updates the posts)

Actions: add-label, fix-heading-links, https-links, relative-links, link-mention.
Posts keep their status: drafts stay drafts, live posts stay live.
"""
import argparse
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sg_common import api, blog_base, blog_id_for  # noqa: E402

LINE = re.compile(r"^- \[x\] ([\w-]+) (.*?) \| post (\d+) \| (.*?)(?:\s+<!--.*-->)?$", re.I)


def change(post, action, arg, host):
    html, labels = post.get("content", ""), list(post.get("labels", []))
    if action == "add-label" and arg not in labels:
        labels.append(arg)
    elif action == "fix-heading-links":
        parts = re.split(r"(<(?:pre|code)[^>]*>[\s\S]*?</(?:pre|code)>)", html, flags=re.I)
        html = "".join(x if re.match(r"<(pre|code)", x, re.I) else
                       re.sub(r"(!?\[\[[^\]|#^]+)[#^][^\]|]*(\|[^\]]*)?\]\]", lambda m: m.group(1) + (m.group(2) or "") + "]]", x)
                       for x in parts)
    elif action == "https-links":
        html = html.replace(f"http://{host}/", f"https://{host}/")
    elif action == "relative-links":
        html = re.sub(rf'href="https?://{re.escape(host)}(/[^"]*)"', r'href="\1"', html)
    elif action == "link-mention":
        parts = re.split(r"(<[^>]+>)", html)
        depth, done = 0, False
        for i, part in enumerate(parts):
            if part.startswith("<"):
                tag = part.lower()
                if re.match(r"<(a|code|pre|h\d)\b", tag):
                    depth += 1
                elif re.match(r"</(a|code|pre|h\d)>", tag):
                    depth = max(0, depth - 1)
                continue
            if depth or done:
                continue
            new = re.sub(r"(?<![\w\[])(" + re.escape(arg) + r")(?![\w\]])", r"[[\1]]", part, count=1, flags=re.I)
            if new != part:
                parts[i], done = new, True
        html = "".join(parts)
    return html, labels


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decisions")
    ap.add_argument("--blog", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    todo = {}
    for line in open(a.decisions, encoding="utf-8"):
        m = LINE.match(line.strip())
        if m:
            todo.setdefault(m.group(3), []).append((m.group(1).lower(), m.group(2).strip(), m.group(4)))
    if not todo:
        sys.exit("Nothing ticked.")
    base = blog_base(a.blog)
    host = urllib.parse.urlparse(base).netloc
    bid = blog_id_for(base)
    for pid, acts in todo.items():
        post = api("GET", f"/blogs/{bid}/posts/{pid}", params={"view": "ADMIN"})
        orig_html, orig_labels = post.get("content", ""), list(post.get("labels", []))
        html, labels = orig_html, orig_labels
        for action, arg, _ in acts:
            html, labels = change({"content": html, "labels": labels}, action, arg, host)
        what = ", ".join(f"{x} {y}".strip(" -") for x, y, _ in acts)
        if html == orig_html and labels == orig_labels:
            print(f"no change   {post['title']}  ({what})")
            continue
        if not a.apply:
            print(f"would fix   {post['title']}  ({what})")
            continue
        api("PATCH", f"/blogs/{bid}/posts/{pid}", json={"content": html, "labels": labels})
        print(f"fixed       {post['title']}  ({what})")
    if not a.apply:
        print("\nDry run. Add --apply to make these changes.")


if __name__ == "__main__":
    main()
