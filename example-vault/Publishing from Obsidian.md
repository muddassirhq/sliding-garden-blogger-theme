---
title: Publishing from Obsidian
labels: [Garden]
stage: budding
published: '2026-12-08'
---

This garden runs on Blogger, so anything that can publish a Blogger post can plant a note here. If you write in Obsidian, these are the ways in today.

## One note at a time

- **Google Blogger Publisher**, an Obsidian community plugin: publishes the open note as a draft or live post and remembers the post ID, so publishing again updates the same post. It puts local images inside the post itself, which makes posts heavier.
- **Google Blogger** by privet-kitty: publishes the open note and reads `title` and `labels` from front matter. Still in beta and installed by hand.

Both need a free Google Cloud project with the Blogger API v3 turned on, and an OAuth client ID that you paste into the plugin.

## Many notes at once

There is no ready-made tool that syncs a whole vault yet. A small script using the Blogger API can go through a folder, publish new notes and update changed ones. You can also ask an AI assistant to publish through a community Blogger MCP server.

## Copy and paste

The simplest route still works: paste the note into the Blogger editor. `[[links]]` and `[!tip]` callouts keep working because the theme reads them as plain text. Markdown such as `**bold**` or `#` headings will not convert by itself, so use the editor's formatting buttons for those.

> [!warning] Keep post titles identical to your note names. Double-bracket links find notes by their exact title.

Before you publish, run [[Check a note before publishing]]. For the syntax itself, see [[Writing in the garden]].
