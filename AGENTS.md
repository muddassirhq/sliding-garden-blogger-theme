# AGENTS.md

Instructions for coding agents (Codex, Claude Code and others) working with this repo or helping someone run Sliding Garden.

## What is here

| Path | What |
|---|---|
| `theme.xml` | The Blogger theme. Paste it in Theme → Edit HTML |
| `skills/sliding-garden/SKILL.md` | Full guide: setup, settings, writing, publishing, auditing |
| `skills/sliding-garden/scripts/` | Python scripts. `pip install -r skills/sliding-garden/scripts/requirements.txt` |

Read `skills/sliding-garden/SKILL.md` before doing anything; it is the source of truth.

## Common requests

| Someone asks | Run |
|---|---|
| "Is my blog set up right?" | `python skills/sliding-garden/scripts/sg_audit.py <blog-url>` |
| "Make my blog work with this theme" | `sg_audit.py <url> -o DECISIONS.md`, review it with them, then `sg_apply.py DECISIONS.md --blog <url>` and `--apply` once they agree |
| "Post my notes" | `sg_check.py <notes>` then `sg_publish.py <notes> --blog <url>` (drafts), `--publish` once they agree |
| "Install the theme" | Browser steps in SKILL.md section 1. The Blogger API cannot change themes |
| "Phones show a plain page" | Theme → ▾ → Mobile settings → Desktop → Save |

## Rules

- Ask before anything that changes a live blog: saving a theme, `--apply`, `--publish`.
- Never handle the person's Google password. OAuth runs in their browser with their own client.
- Keep `theme.xml` valid XML: check with `python -c "import xml.dom.minidom,sys; xml.dom.minidom.parse('theme.xml')"`.
- Theme code lives in two marked blocks inside `theme.xml`: the CSS between `/* ~ Sliding Garden ~` and `/* ~ end of Sliding Garden ~ */`, and the script starting `// Sliding Garden: notes slide in`.
- Keep the credit to MuddassirHQ (@muddassirhq) in the theme header and footer.
