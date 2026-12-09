"""Shared helpers for the Sliding Garden scripts.

Reads public Blogger feeds without signing in, and talks to the Blogger API v3
with your own Google OAuth client when a script needs to write.
Needs: Python 3.9+, requests. Optional: markdown, PyYAML (for publishing).
"""
import http.server
import json
import os
import re
import secrets
import sys
import threading
import time
import urllib.parse
import webbrowser

import requests

UA = {"User-Agent": "sliding-garden-scripts/1.0"}
API = "https://www.googleapis.com/blogger/v3"
SCOPE = "https://www.googleapis.com/auth/blogger"
POST_PATH = re.compile(r"^/\d{4}/\d{2}/[^/]+\.html$")
STAGES = ("seedling", "budding", "evergreen")
CALLOUTS = ("tip", "info", "warning", "danger")
MARKER = "Sliding Garden: notes slide in"
TOKEN_FILE = os.path.expanduser("~/.sliding-garden/token.json")


# ---------- public feeds ----------

def blog_base(url):
    u = urllib.parse.urlparse(url if "://" in url else "https://" + url)
    return f"{u.scheme}://{u.netloc}"


def feed(base, kind="posts", full=True):
    """Return (feed, entries) for posts or pages, following pages of 150."""
    out, start, f = [], 1, {}
    while True:
        r = requests.get(f"{base}/feeds/{kind}/{'default' if full else 'summary'}",
                         params={"alt": "json", "max-results": 150, "start-index": start},
                         headers=UA, timeout=30)
        if r.status_code == 404:
            return {}, []
        r.raise_for_status()
        f = r.json().get("feed", {})
        es = f.get("entry", [])
        out += es
        if len(es) < 150:
            return f, out
        start += 150


def blog_id_from_feed(f):
    m = re.search(r"blog-(\d+)", (f.get("id") or {}).get("$t", ""))
    return m.group(1) if m else None


def entry_info(e):
    link = next((l["href"] for l in e.get("link", []) if l.get("rel") == "alternate"), "")
    raw_id = e["id"]["$t"]
    return {
        "id": re.split(r"post-|page-", raw_id)[-1],
        "title": e["title"]["$t"],
        "url": link,
        "path": urllib.parse.urlparse(link).path,
        "labels": [c["term"] for c in e.get("category", [])],
        "html": (e.get("content") or e.get("summary") or {}).get("$t", ""),
        "has_content": "content" in e,
        "published": e["published"]["$t"],
        "updated": e["updated"]["$t"],
    }


def plain_text(html):
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", html, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"&nbsp;", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def strip_code(text):
    """Remove fenced code, inline code and <code>/<pre> so checks ignore examples."""
    text = re.sub(r"```[\s\S]*?```", lambda m: "\n" * m.group(0).count("\n"), text)
    text = re.sub(r"<(pre|code)[^>]*>[\s\S]*?</\1>", " ", text, flags=re.I)
    return re.sub(r"`[^`\n]+`", " ", text)


# ---------- syntax the theme does not render ----------

CHECKS = [
    ("heading-or-block-link", r"\[\[[^\]|]*[#^][^\]]*\]\]",
     "Links to a heading or block are not supported", "Link to the note itself: [[Note title]]"),
    ("file-embed", r"!\[\[[^\]]+\.(png|jpe?g|gif|webp|svg|pdf|mp3|mp4|mov)\]\]",
     "File embeds only work for notes", "Upload the file in Blogger and insert it as an image or link"),
    ("highlight", r"==[^=\n]+==", "==highlights== are plain text in Blogger",
     "sg_publish.py turns them into <mark>; by hand, wrap the words in <mark> in HTML view"),
    ("comment", r"%%[\s\S]*?%%", "Obsidian %%comments%% would be published as text", "Delete them before publishing"),
    ("footnote", r"\[\^[^\]]+\]", "Footnotes are not converted", "Write the note inline or as a short list at the end"),
    ("math", r"\$\$[\s\S]+?\$\$|(?<![\w$])\$[^\s$][^$\n]*\$(?!\w)", "Math is not rendered",
     "Use an image, or write it out in words"),
    ("plugin-block", r"```(mermaid|dataview|dataviewjs|tasks|query)\b", "Plugin code blocks are not rendered",
     "Export the result as an image or a table"),
    ("templater", r"<%[\s\S]*?%>", "Templater code would be published as text", "Run the template in Obsidian first"),
    ("foldable-callout", r"\[!\w+\][+-]", "Foldable callouts open as normal callouts", "Drop the + or -"),
    ("tag", r"(?<![\w&#/\"'=])#[A-Za-z][\w/-]{1,}", "#tags are not converted", "Use Blogger labels instead"),
]
MARKDOWN_IN_HTML = [
    ("raw-markdown-heading", r"(^|>)\s*#{1,6} \S", "Looks like a Markdown heading inside HTML", "Use the editor's heading style"),
    ("raw-markdown-bold", r"\*\*[^*\n]+\*\*", "Looks like Markdown bold inside HTML", "Use the editor's bold button"),
    ("raw-markdown-table", r"(^|\n)\s*\|[^\n]+\|\s*(\n|$)", "Looks like a Markdown table inside HTML", "Paste it as a real table"),
]


def find_issues(text, is_html=False, titles=None):
    """Return a list of (code, line_no, snippet, why, fix)."""
    clean = strip_code(text)
    issues = []
    rules = CHECKS + (MARKDOWN_IN_HTML if is_html else [])
    for code, rx, why, fix in rules:
        for m in re.finditer(rx, clean, flags=re.M):
            line = clean.count("\n", 0, m.start()) + 1
            issues.append((code, line, m.group(0)[:60], why, fix))
    for m in re.finditer(r"\[!(\w+)\]", clean):
        if m.group(1).lower() not in CALLOUTS:
            line = clean.count("\n", 0, m.start()) + 1
            issues.append(("callout-type", line, m.group(0), "Only tip, info, warning and danger have colours",
                           "Use one of [!tip], [!info], [!warning], [!danger]"))
    if titles is not None:
        known = {t.strip().lower() for t in titles}
        for m in re.finditer(r"!?\[\[([^\]|#^]+)(?:[#^][^\]|]*)?(?:\|[^\]]*)?\]\]", clean):
            if m.group(1).strip().lower() not in known:
                line = clean.count("\n", 0, m.start()) + 1
                issues.append(("unknown-link", line, m.group(0)[:60], "No post has this exact title yet",
                               "Fix the title, or publish that note too (it shows dashed until then)"))
    return sorted(issues, key=lambda i: i[1])


# ---------- health checks ----------

def doctor(base):
    """Return a list of (status, check, detail). status is ok, warn or fail."""
    out = []
    f, posts = feed(base, "posts", full=True)
    if not f:
        return [("fail", "Blog feed", "The feed is off. Settings > Site feed > Allow blog feed: Full")]
    infos = [entry_info(e) for e in posts]
    out.append(("ok", "Posts in feed", str(len(infos))))
    if infos and not infos[0]["has_content"]:
        out.append(("fail", "Feed is summary only", "Settings > Site feed > Allow blog feed: Full"))
    else:
        out.append(("ok", "Feed is full", "Backlinks and search can read every note"))
    home = requests.get(base + "/", headers=UA, timeout=30).text
    out.append(("ok" if MARKER in home else "fail", "Theme installed",
                "Sliding Garden found" if MARKER in home else "Sliding Garden script not found on the home page"))
    sample = next((i["url"] for i in infos if POST_PATH.match(i["path"])), None)
    if sample:
        mob = requests.get(sample, params={"m": "1"}, headers=UA, timeout=30).text
        good = MARKER in mob
        out.append(("ok" if good else "fail", "Theme on phones",
                    "Phones get the theme" if good else
                    "Phones get Blogger's mobile theme. Theme > (arrow next to Customise) > Mobile settings > Desktop > Save"))
    pf, pages = feed(base, "pages", full=False)
    if pages:
        out.append(("warn", "Pages", f"{len(pages)} page(s). Pages open as normal pages and stay off the garden map. "
                    "Tick new pages in Layout > Pages gadget to list them in the sidebar."))
    titles = [i["title"].strip().lower() for i in infos]
    dups = sorted({t for t in titles if titles.count(t) > 1})
    if dups:
        out.append(("warn", "Duplicate titles", "Double-bracket links can't tell these apart: " + "; ".join(dups)))
    return out


# ---------- Blogger API (needs your own OAuth client) ----------

def _client():
    cid, sec = os.environ.get("SG_CLIENT_ID"), os.environ.get("SG_CLIENT_SECRET")
    path = os.environ.get("SG_CLIENT_SECRET_FILE", "client_secret.json")
    if (not cid or not sec) and os.path.exists(path):
        data = json.load(open(path))
        data = data.get("installed") or data.get("web") or data
        cid, sec = data["client_id"], data["client_secret"]
    if not cid or not sec:
        sys.exit("Set SG_CLIENT_ID and SG_CLIENT_SECRET, or put client_secret.json (Desktop app) in this folder.")
    return cid, sec


def _save(tok):
    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    with open(TOKEN_FILE, "w") as fh:
        json.dump(tok, fh)
    os.chmod(TOKEN_FILE, 0o600)


def token():
    cid, sec = _client()
    tok = json.load(open(TOKEN_FILE)) if os.path.exists(TOKEN_FILE) else None
    if tok and tok.get("expires_at", 0) > time.time() + 60:
        return tok["access_token"]
    if tok and tok.get("refresh_token"):
        r = requests.post("https://oauth2.googleapis.com/token", data={
            "client_id": cid, "client_secret": sec, "grant_type": "refresh_token",
            "refresh_token": tok["refresh_token"]}, timeout=30)
        if r.ok:
            new = r.json()
            tok.update(access_token=new["access_token"], expires_at=time.time() + new.get("expires_in", 3600))
            _save(tok)
            return tok["access_token"]
    # first run: sign in through the browser, Google sends the code back to localhost
    got = {}
    state = secrets.token_urlsafe(16)

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get("state", [""])[0] == state:
                got["code"] = q.get("code", [""])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Signed in. You can close this tab.")

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_port}/"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state})
    print("Opening Google sign-in. If nothing opens, visit:\n" + url)
    webbrowser.open(url)
    threading.Thread(target=srv.handle_request, daemon=True).start()
    for _ in range(600):
        if "code" in got:
            break
        time.sleep(0.5)
    srv.server_close()
    if not got.get("code"):
        sys.exit("Sign-in did not finish.")
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": cid, "client_secret": sec, "code": got["code"],
        "grant_type": "authorization_code", "redirect_uri": redirect}, timeout=30)
    r.raise_for_status()
    new = r.json()
    tok = {"access_token": new["access_token"], "refresh_token": new.get("refresh_token"),
           "expires_at": time.time() + new.get("expires_in", 3600)}
    _save(tok)
    return tok["access_token"]


def api(method, path, **kw):
    r = requests.request(method, API + path, headers={"Authorization": "Bearer " + token(), **UA}, timeout=60, **kw)
    if not r.ok:
        sys.exit(f"Blogger API {method} {path} failed: {r.status_code} {r.text[:300]}")
    return r.json() if r.text else {}


def blog_id_for(url):
    return api("GET", "/blogs/byurl", params={"url": blog_base(url) + "/"})["id"]


def all_posts(blog_id, bodies=False):
    """Live, draft and scheduled posts, as Blogger API objects."""
    out, page = [], None
    while True:
        params = {"maxResults": 500, "fetchBodies": str(bodies).lower(), "status": ["live", "draft", "scheduled"]}
        if page:
            params["pageToken"] = page
        d = api("GET", f"/blogs/{blog_id}/posts", params=params)
        out += d.get("items", [])
        page = d.get("nextPageToken")
        if not page:
            return out
