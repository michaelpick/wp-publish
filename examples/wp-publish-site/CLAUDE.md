# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The wp-publish project site — a WordPress.com site managed entirely from local markdown files using the `wp-publish` Claude Code skill. This is both the documentation/landing site for the skill AND a dogfooding exercise (the site is built and managed by the skill it describes).

## How it works

Content lives in `content/posts/` and `content/pages/` as markdown with YAML frontmatter. The `wp-publish` skill (in `.claude/skills/wp-publish/`) teaches Claude how to sync this content to WordPress.com via MCP.

## Common tasks

- "Push my changes" — publish new/modified content to WordPress.com
- "Pull the site" — download WordPress.com content to local markdown
- "What's out of sync?" — compare local files against WordPress.com
- "New post about X" — create a new markdown post from template

## Directory structure

- `content/posts/` — blog posts (YYYY-MM-DD-slug.md)
- `content/pages/` — site pages (slug.md, nested dirs for hierarchy)
- `media/` — images and files referenced in content
- `config.yml` — site URL, theme, navigation, sync settings
- `.claude/skills/wp-publish/` — the skill (symlinked from ../wp-publish during dev)

## MCP connection

This project uses the WordPress.com MCP server for all content operations. The MCP config is in `.claude/settings.json` (project-level, NOT global — so it only activates when working in this directory).

## Site design patterns

The site uses the **Beep** theme (`pub/beep`), which has a terminal/code aesthetic. These design choices are deliberate — apply them when creating or updating content:

- **Hash-prefixed headings**: Beep renders all heading levels (h1–h6) at the same size. Visual hierarchy is restored via site-wide Additional CSS using `::before` pseudo-elements that prepend `# `, `## `, `### ` in white to `h1`, `h2`, `h3` respectively. No special markup needed in headings — just use plain heading text and the CSS handles the rest.
- **Code blocks**: Green text (#00E49A) via site-wide Additional CSS (`.wp-block-code code { color: #00E49A !important; }`). Don't use inline styles on `<code>` — they get overridden by the theme AND cause block editor validation errors
- **Hyphen list markers**: Site-wide CSS changes bullet points to hyphens for a markdown-native look (`.wp-block-list li::marker { content: "- "; }`)
- **CLI-style buttons**: Call-to-action buttons use `$ command-name` format (e.g., `$ get-started`) to match the terminal aesthetic
- **Column spacing**: Multi-column layouts need explicit gap spacing: `{"style":{"spacing":{"blockGap":{"left":"var:preset|spacing|70"}}}}`
- **Separators over sections**: Use `wp:separator` blocks between content sections (Beep doesn't support Assembler-style section groups)

## Important

- Confirm with the user before publishing (setting status to "publish")
- Never commit `.env`
- The skill is symlinked during development; for distribution, it's copied
