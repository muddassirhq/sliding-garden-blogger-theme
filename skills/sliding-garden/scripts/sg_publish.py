"""Publish Markdown or Obsidian notes to a Sliding Garden blog.

Usage:
  python sg_publish.py note.md --blog https://you.blogspot.com            (saves a draft)
  python sg_publish.py vault/garden/ --blog https://you.blogspot.com --publish
  python sg_publish.py note.md --blog ... --dry-run                       (prints the HTML)

Front matter (all optional):
  title: Note title            # else the first "# heading", else the file name
  labels: [Writing, Ideas]     # Blogger labels; Obsidian "tags" work too
  stage: seedling              # seedling | budding | evergreen
  post_id: 123...              # written back after the first upload; later runs update that post

What is kept for the theme: [[links]], [[link|text]], ![[embeds]], > [!tip] callouts, tables.
What is cleaned: [[Note#Heading]] becomes [[Note]], ==highlights== become <mark>, %%comments%% are removed.
Run sg_check.py first to see anything else that won't render.
Blogger picks the address from the title on first publish; set a custom permalink in the editor if you need one.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sg_common import STAGES, api, blog_id_for  # noqa: E402

try:
    import markdown
    import yaml
except ImportError:
    sys.exit("pip install markdown PyYAML requests")


def split_front(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            return yaml.safe_load(text[3:end]) or {}, text[end + 4:].lstrip("\n"), text[:end + 4]
    return {}, text, ""


def to_html(body):
    body = re.sub(r"%%[\s\S]*?%%", "", body)
    body = re.sub(r"(!?\[\[[^\]|#^]+)[#^][^\]|]*(\|[^\]]*)?\]\]", lambda m: m.group(1) + (m.group(2) or "") + "]]", body)
    body = re.sub(r"\[!(\w+)\][+-]", r"[!\1]", body)
    # keep [[a|b]] safe from the table parser
    body = re.sub(r"\[\[([^\]]*?)\\?\|([^\]]*)\]\]", lambda m: "[[" + m.group(1) + "\x00" + m.group(2) + "]]", body)
    html = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
    html = html.replace("\x00", "|")
    html = re.sub(r"==([^=\n]+)==", r"<mark>\1</mark>", html)
    return html


def note(path):
    raw = open(path, encoding="utf-8").read()
    meta, body, front = split_front(raw)
    title = meta.get("title")
    m = re.match(r"#\s+(.+)\n", body)
    if not title and m:
        title = m.group(1).strip()
    if m and m.group(1).strip() == (title or "").strip():
        body = body[m.end():]
    title = title or os.path.splitext(os.path.basename(path))[0]
    labels = meta.get("labels") or meta.get("tags") or []
    if isinstance(labels, str):
        labels = [x.strip() for x in labels.split(",") if x.strip()]
    labels = [str(x).lstrip("#") for x in labels]
    stage = str(meta.get("stage") or "").lower()
    if stage in STAGES and stage not in labels:
        labels.append(stage)
    return {"raw": raw, "front": front, "title": title, "labels": labels,
            "post_id": str(meta["post_id"]) if meta.get("post_id") else None, "html": to_html(body)}


def save_id(path, n, pid):
    raw = n["raw"]
    if n["front"]:
        if re.search(r"^post_id:.*$", n["front"], flags=re.M):
            front = re.sub(r"^post_id:.*$", f"post_id: {pid}", n["front"], flags=re.M)
        else:
            front = n["front"][:-4] + f"\npost_id: {pid}\n---"
        raw = front + raw[len(n["front"]):]
    else:
        raw = f"---\npost_id: {pid}\n---\n" + raw
    open(path, "w", encoding="utf-8").write(raw)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--blog", required=True)
    ap.add_argument("--publish", action="store_true", help="publish live (default: save as draft)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    paths = []
    for p in a.paths:
        if os.path.isdir(p):
            paths += [os.path.join(r, f) for r, _, fs in os.walk(p) for f in sorted(fs) if f.endswith(".md")]
        else:
            paths.append(p)
    bid = None if a.dry_run else blog_id_for(a.blog)
    for path in paths:
        n = note(path)
        if a.dry_run:
            print(f"== {n['title']}  labels={n['labels']}  post_id={n['post_id']}\n{n['html']}\n")
            continue
        body = {"kind": "blogger#post", "title": n["title"], "content": n["html"], "labels": n["labels"]}
        if n["post_id"]:
            post = api("PUT", f"/blogs/{bid}/posts/{n['post_id']}", json=body,
                       params={"publish": str(a.publish).lower()})
            if a.publish and post.get("status") == "DRAFT":
                post = api("POST", f"/blogs/{bid}/posts/{n['post_id']}/publish")
        else:
            post = api("POST", f"/blogs/{bid}/posts/", json=body, params={"isDraft": str(not a.publish).lower()})
            save_id(path, n, post["id"])
        print(f"{'published' if a.publish else 'draft saved'}: {n['title']}  {post.get('url', '')}")


if __name__ == "__main__":
    main()
