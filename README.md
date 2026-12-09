# Sliding Garden for Blogger

A digital garden theme for [Blogger](https://www.blogger.com), made with love by [@muddassirhq](https://github.com/muddassirhq).

Click a link and the note slides in beside the one you're reading. Keep going, and older notes fold into slim spines you can click to bring back. Every note knows which notes link to it.

**Live demo:** [slidinggarden.blogspot.com](https://slidinggarden.blogspot.com)

![Sliding Garden: three notes open side by side, the first folded into a spine](screenshots/panes-dark.jpg)

| Light mode | Garden map |
|---|---|
| ![Light mode](screenshots/panes-light.jpg) | ![Garden map](screenshots/map.jpg) |

![Jump to any note with Ctrl+K](screenshots/search.jpg)

## Why

A blog is a stream: newest on top, everything else sinks. A garden is different. Notes stay alive, link to each other and grow over time. Andy Matuschak's notes and Obsidian's sliding panes showed me how good that can feel to read.

Static site builders have had garden themes for years. Blogger never did. Sliding Garden brings it home, built on my [Apple Notes theme](https://github.com/muddassirhq/apple-notes-blogger-theme) so it keeps the same calm, Apple-style look.

## Features

- **Sliding panes:** links open beside the current note; covered notes fold into spines
- **Backlinks:** every note lists the notes that link to it, plus unlinked mentions
- **Neighbourhood graph** under each note, and a full **garden map** (press G)
- **Ctrl+K** to jump to any note by title, label or text
- **`[[Wiki links]]`**, **`![[embeds]]`** and **callouts** (`[!tip]`, `[!info]`, `[!warning]`, `[!danger]`)
- **Growth stages:** label a note `seedling`, `budding` or `evergreen`
- Planted and tended dates, reading time, and a contents box for longer notes
- Hover previews on desktop; swipe between notes and pull down to refresh on phones
- Shareable stacks: the open notes live in the address bar, so Back and Forward work
- Comments and ads inside every pane
- Everything from Apple Notes for Blogger: light and dark modes, folders, live search, gallery view, pinned notes

**No build step and no server.** The theme reads your blog's own feed in the reader's browser and works out the links from there. Publish in Blogger as usual and the garden updates itself.

## Install

1. Back up your current theme: **Theme → ▾ (next to Customize) → Backup**.
2. Open **Theme → ▾ → Edit HTML**.
3. Select everything, paste the contents of [`theme.xml`](theme.xml) and click **Save**.

You can also upload `theme.xml` from the **Restore** option in the same menu.

## Recommended settings

| Setting | Where | Value |
|---|---|---|
| Allow blog feed | Settings → Site feed | Full (backlinks, search and the map read from it) |
| Comment location | Settings → Comments | Embedded |
| Comment moderation | Settings → Comments | Always, if you allow anonymous comments |
| Mobile theme | Theme → ▾ (next to Customize) → Mobile settings | **Desktop**. See below |

### Phones show a plain Blogger page?

Blogger serves its own mobile theme to phones by default, so the panes, map and callouts never load. Open **Theme → ▾ → Mobile settings**, choose **Desktop**, then click **Save**. The Save button moves up once Desktop is picked, so look for it again before clicking. To check, open any post with `?m=1` added to the address: you should see the garden, not a plain page.

### Pages in the sidebar

Pages (`/p/…`) appear in a **Pages** group above Labels, each with a page icon.

| Want to | Do this |
|---|---|
| Hide the whole group | **Layout →** the Pages gadget **→** turn it off, or remove it |
| Hide one page but keep it published | **Layout → Pages gadget → Edit**, untick that page |
| Show a new page | Same place, tick it. Blogger doesn't add new pages on its own |

### Comments

Every pane, including notes opened from links, has a **Comment** chip under the title that jumps to its comments. Comments sit under each note with a **Write a comment** button, so Blogger's comment box only loads when someone wants to write.

Don't want comments? Most gardens don't. Set **Settings → Comments → Comment location** to **Hide** and the chip, the comments and the button disappear from every pane. To close one note only, use **Post settings → Comments** in the editor: *Don't allow, hide existing* removes everything for that note, *Don't allow, show existing* keeps old comments and drops the button.

## Writing in the garden

Everything works in the normal Blogger editor.

| Write | You get |
|---|---|
| `[[Note title]]` | A link to that note (dashed if it doesn't exist yet) |
| `[[Note title\|other words]]` | The same link with your own words |
| `![[Note title]]` | The whole note embedded inside this one |
| A quote starting with `[!tip]` | A green tip callout (also `[!info]`, `[!warning]`, `[!danger]`) |
| Label `seedling`, `budding` or `evergreen` | A growth stage under the title |
| Three or more headings | A contents box at the top |

Normal links to your own posts become sliding links too. HTML tables get rounded, Apple-style borders and scroll sideways on small screens; add them in the editor's HTML view or paste them in.

## Organising your garden

People organise notes in many ways: folders, tags, links, numbered IDs, or none at all. Blogger has no folders, so this theme leans on what Blogger does well, which is labels.

| You use | In Blogger |
|---|---|
| Tags | Labels. They become the folder list in the sidebar |
| Folders | One label per folder |
| Links between notes | `[[Double brackets]]`. They power backlinks and the map |
| Growth stages | The labels `seedling`, `budding`, `evergreen` |
| Nested folders or IDs | Flatten them into labels, or put the path in the title |

Keep it simple: a handful of topic labels plus links does most of the work. If your notes live in deep folders, flatten them before you publish.

## Links and permalinks

| Address | Example | Opens as a pane |
|---|---|---|
| Post, automatic permalink (default) | `/2026/12/note-title.html` | Yes |
| Post, custom permalink | `/2026/12/backlinks.html` | Yes |
| Page | `/p/about.html` | No, opens as a normal page |
| Custom redirect | `/now` | Lands on the post it points to |

- The year and month come from the publish date; only the slug is yours. Set a custom slug in **Post settings → Permalink** before publishing.
- Pages aren't in the blog feed, so they don't appear in backlinks or on the garden map.
- Want a short address like `/now`? Add it in **Settings → Errors and redirects → Custom redirects**.
- `[[Double-bracket links]]` find notes by title, so they survive slug changes. Renaming a title breaks them.

## From Obsidian to Blogger

How you get notes into Blogger is up to you. The options today:

| Route | Good for |
|---|---|
| [Google Blogger Publisher](https://github.com/giljae/obsidian-google-blogger-publisher) plugin | One note at a time, draft or live, updates the same post on republish |
| [Google Blogger](https://github.com/privet-kitty/obsidian-blogger) plugin (beta) | One note at a time, title and labels from front matter |
| Copy and paste into the Blogger editor | No setup at all |
| A small Blogger API script, or a community Blogger MCP server | Many notes at once, or publishing through an AI assistant |

Wherever `[[wiki links]]` and `[!tip]` markers reach Blogger as text, Sliding Garden turns them into links and callouts. Keep note titles the same as post titles so the links find each other.

### Check a note before publishing

Paste this into any AI assistant, with your note at the end, to catch syntax the theme doesn't render:

```text
I'm about to publish a note to a Blogger blog that uses the Sliding Garden theme. Check it for syntax the theme won't render.

The theme understands only these, on top of normal Blogger HTML:
1. [[Note title]] and [[Note title|other words]]: a link to the post with that exact title
2. ![[Note title]]: embeds that post (one level deep)
3. A quote whose text starts with [!tip], [!info], [!warning] or [!danger]: a callout
4. The labels seedling, budding and evergreen: a growth stage
5. Normal links to posts on the same blog

Go through my note and list everything that won't show as intended, such as:
- Raw Markdown that Blogger won't convert: # headings, **bold**, tables, code fences
- Heading or block links: [[Note#Heading]], [[Note^block]]
- File and image embeds: ![[image.png]], ![[file.pdf]]
- #tags, ==highlights==, %%comments%%, footnotes, $math$, Mermaid, Dataview or Templater code
- Other callout types, and foldable callouts like [!tip]- or [!tip]+
- [[links]] whose title may not match a post title exactly

For each problem, give the line, why it won't work, and a fix that uses only the supported syntax or plain HTML. Don't rewrite the rest of the note.

My note:
<paste your note here>
```

## For AI agents and scripts

The [`skills/sliding-garden`](skills/sliding-garden) folder lets Claude, Codex or any coding agent set up the theme and publish for you. Agents read [`AGENTS.md`](AGENTS.md) first. You can also run the scripts yourself:

| Script | Does |
|---|---|
| `sg_check.py` | Lists Obsidian syntax the theme won't render, with a fix for each |
| `sg_audit.py` | Checks your blog's settings and posts, and writes `DECISIONS.md` |
| `sg_apply.py` | Makes the changes you ticked in `DECISIONS.md` (dry run by default) |
| `sg_publish.py` | Turns Markdown notes into Blogger drafts or posts, and updates them later |
| `sg_export.py` | Turns a blog back into an Obsidian vault |

The [`example-vault`](example-vault) folder holds every note from the demo blog as Markdown, ready to open in Obsidian or publish as your own starting garden.

## Keyboard

| Key | Does |
|---|---|
| Ctrl+K / ⌘K | Jump to a note |
| G | Garden map |
| ← → | Move between open notes |
| Esc | Close the last note |
| / | Search the notes list |

## Running ads

1. In Blogger, open **Earnings → Create AdSense account** and wait for approval.
2. **Auto ads** start working on their own.
3. For fixed places, go to **Layout** and add an **AdSense** gadget to **Ads below each note**. Notes that slide in get the same ad.

Empty ad slots stay invisible.

## Customize

- **Colours (no code):** **Theme → Customize → Advanced → Sliding Garden colours**.
- **Colours (code):** edit the `--an-*` variables in the `<b:skin>` block.
- **Pane width:** change `--sg-pane: 600px;` near the end of the `<b:skin>` block.

A heads-up: Blogger templates are XML with Blogger's own `b:`, `data:` and `expr:` tags. Expect some trial and error.

## Credit, please 💛

If you use this theme, please keep the **"Theme by @muddassirhq"** link in the sidebar and the note at the top of `theme.xml`. It helps others find this project. A ⭐ on the repo or a mention on your blog would make my day.

## License

[GPL-3.0](LICENSE). You can use, modify and share it, including commercially. Modified versions you distribute must stay GPL-3.0 and keep the copyright and license notices.

## Thanks to

- [Andy Matuschak's working notes](https://notes.andymatuschak.org), for the sliding panes idea
- [Sliding Panes for Obsidian](https://github.com/deathau/sliding-panes-obsidian) by deathau, the plugin that brought the layout to Obsidian, so loved that Obsidian 1.0 built it in as stacked tabs
- [Maggie Appleton's digital gardeners list](https://github.com/MaggieAppleton/digital-gardeners)

Contributions, issues and pull requests are welcome.

— MuddassirHQ ([@muddassirhq](https://github.com/muddassirhq))
