---
title: Check a note before publishing
labels: [Garden]
stage: seedling
published: '2026-12-08'
---

Obsidian has more syntax than this theme understands. Paste the prompt below into any AI assistant, add your note at the end, and it will list anything that will not show up the way you expect.

## What the theme understands

- `[[Note title]]` and `[[Note title|other words]]`
- `![[Note title]]` to embed a note
- Quotes that start with `[!tip]`, `[!info]`, `[!warning]` or `[!danger]`
- The labels `seedling`, `budding` and `evergreen`
- Normal links to posts on this blog

## The prompt

```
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

## Next

Fixing what it finds? [[Writing in the garden]] shows the supported syntax, and [[Publishing from Obsidian]] covers the ways to post.
