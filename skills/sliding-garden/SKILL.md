---
name: sliding-garden
description: Set up the Sliding Garden Blogger theme, publish Markdown or Obsidian notes to it, and audit an existing Blogger blog into a DECISIONS.md checklist that makes it garden-ready. Use when someone mentions Sliding Garden, a digital garden on Blogger, or publishing notes to Blogger.
---

# Sliding Garden

Sliding Garden is a Blogger theme: notes open side by side as sliding panes, `[[double-bracket]]` links connect them, every note lists its backlinks, and a garden map shows the whole blog. Theme file and docs: https://github.com/muddassirhq/sliding-garden-blogger-theme

Scripts live in `scripts/`. Install what they need once: `pip install -r scripts/requirements.txt`.

| Job | Script | Needs sign-in |
|---|---|---|
| Check notes for syntax the theme won't render | `sg_check.py notes/ [--blog URL]` | No |
| Health check plus a checklist for an existing blog | `sg_audit.py URL -o DECISIONS.md` | No |
| Make the ticked fixes | `sg_apply.py DECISIONS.md --blog URL [--apply]` | Yes |
| Publish notes (draft by default) | `sg_publish.py notes/ --blog URL [--publish]` | Yes |
| Export a blog to an Obsidian vault | `sg_export.py URL vault/ [--with-ids] [--pages]` | No |

## 1. Set up the theme

The Blogger API cannot change a theme, so this part happens in the browser.

1. Run `python scripts/sg_audit.py URL` first. It tells you what is already right.
2. In Blogger: **Theme → ▾ (next to Customize) → Backup** to keep the old theme.
3. **Theme → ▾ → Edit HTML**, replace everything with `theme.xml` from the repo, **Save**.
   With browser control, the editor is CodeMirror: `document.querySelector('.CodeMirror').CodeMirror.setValue(xml)`, then click Save. Keep the old value first.
4. Settings, in this order:

| Setting | Where | Value |
|---|---|---|
| Blog feed | Settings → Site feed → Allow blog feed | **Full**. Backlinks, search and the map read it |
| Mobile theme | Theme → ▾ → Mobile settings | **Desktop**. The Save button moves up after picking Desktop; click it where it is now |
| Comments | Settings → Comments → Comment location | Embedded, or **Hide** to remove comments everywhere (many gardens do) |
| Short addresses | Settings → Errors and redirects → Custom redirects | e.g. `/now` → `/2026/12/now.html` |
| Pages in sidebar | Layout → Pages gadget → Edit | Tick each page to show. New pages are not added on their own |

5. Run `sg_audit.py` again. Every health line should be ✅. "Theme on phones ❌" always means the mobile setting.

## 2. Writing and organising

Blogger has no folders, so organise by **labels**: a few topic labels become the sidebar folders, and `seedling`, `budding` or `evergreen` show how finished a note is. Notes from deep folder trees should be flattened into labels. Links between notes matter more than structure.

| Write | Result |
|---|---|
| `[[Note title]]`, `[[Note title\|words]]` | Sliding link, found by title (case-insensitive) |
| `![[Note title]]` | That note embedded |
| `> [!tip] Title` (also info, warning, danger) | Apple-style callout |
| Label `seedling` / `budding` / `evergreen` | Growth stage under the title |
| Label `pinned` | Stays on top of the list |
| A table | Rounded table that scrolls sideways on phones |

Not rendered: links to headings or blocks, `#tags`, footnotes, math, Mermaid or Dataview blocks, `%%comments%%`. `sg_check.py` lists each one with a fix.

## 3. Publishing notes

```
python scripts/sg_check.py notes/ --blog URL
python scripts/sg_publish.py notes/ --blog URL            # drafts first
python scripts/sg_publish.py notes/ --blog URL --publish  # when they look right
```

Front matter: `title`, `labels` (or `tags`), `stage`. After the first upload the script writes `post_id` into the file; later runs update that post instead of creating a new one. Blogger makes the address from the title on first publish, so set the final title before then.

Sign-in uses the person's own Google OAuth client: in Google Cloud, enable the **Blogger API v3**, create an OAuth client of type **Desktop app**, save it as `client_secret.json` next to where the scripts run (or set `SG_CLIENT_ID` and `SG_CLIENT_SECRET`). The first run opens a browser to sign in; the token is kept in `~/.sliding-garden/token.json`. Never type the person's password for them.

## 4. Making an existing blog garden-ready

1. `python scripts/sg_audit.py URL -o DECISIONS.md`
2. Read DECISIONS.md with the person. Safe fixes come ticked `[x]`; judgement calls come unticked. Change ticks as they decide.
3. `python scripts/sg_apply.py DECISIONS.md --blog URL` shows what would change. Add `--apply` only after they agree.
4. Do the **Settings to change by hand** and **Do by hand** lines in Blogger, then audit again.

## Rules

- Publishing, applying fixes and saving the theme change a live blog: confirm with the person before each one. Drafts and dry runs are safe.
- Back up the theme before replacing it.
- Pages (`/p/…`) are not in the feed. They open as normal pages and stay off the map; that is expected.
