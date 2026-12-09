---
title: Links and permalinks
labels: [Garden]
stage: budding
published: '2026-12-08'
---

Every Blogger post gets an address like `/2026/12/note-title.html`. The year and month come from the publish date. Only the last part, the slug, is yours to choose.

## What you can choose

- **Automatic permalink** (the default): Blogger builds the slug from the title. Good enough for most notes.
- **Custom permalink**: in Post settings, open Permalink and pick a shorter slug such as `backlinks`. Set it before you publish, because changing it later breaks links people already shared.
- **Pages** live at `/p/slug.html`.
- **Short addresses** like `/now` are not possible directly, but Settings, Errors and redirects, Custom redirects can send `/now` to any post.

## What the theme needs

| Address | Example | Opens as a pane |
| --- | --- | --- |
| Post, automatic permalink | `/2026/12/note-title.html` | Yes |
| Post, custom permalink | `/2026/12/backlinks.html` | Yes |
| Page | `/p/about.html` | No, opens as a normal page |
| Custom redirect | `/now` | Lands on the post it points to |

Sliding Garden opens a note as a pane when its address looks like `/year/month/slug.html`, so automatic and custom permalinks both work. Pages open as normal pages and do not show up in backlinks or on the garden map, because the blog feed only includes posts.

> [!tip] Prefer double-bracket links over pasted addresses. They find notes by title, so they keep working whatever the slug is. Renaming a title is what breaks them.

See [[Writing in the garden]], and [[Now]] for a note that uses a redirect so `/now` works.
