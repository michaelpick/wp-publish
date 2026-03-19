# wp-publish

A Claude Code skill for managing WordPress.com sites from local markdown files.

Write in Obsidian, vim, or any editor. Claude handles the rest: metadata, block markup, publishing, and sync — all via the WordPress.com MCP.

**[See it in action](https://agentpress4.wordpress.com)** | **[Get Started](https://agentpress4.wordpress.com/get-started/)**

## Install

Clone into your Claude Code skills directory:

```bash
git clone https://github.com/michaelpick/wp-publish ~/.claude/skills/wp-publish
```

Or into a specific project:

```bash
git clone https://github.com/michaelpick/wp-publish .claude/skills/wp-publish
```

Then add the WordPress.com MCP server to your project:

```bash
claude mcp add --transport http --scope project wpcom-mcp https://public-api.wordpress.com/wpcom/v2/mcp/v1
```

Start a new Claude Code session and say `/wp-publish init`.

## What it does

- **Push** local markdown posts and pages to WordPress.com
- **Pull** remote content back to local markdown
- **Sync status** — see what's changed locally vs. on WordPress.com
- **Frontmatter** — Claude generates and maintains YAML metadata automatically
- **Obsidian-native** — point the content directory at an Obsidian vault and write visually
- **Content types** — paragraphs, headings, lists, tables, code blocks, blockquotes, embeds, images

## How it works

Content lives as markdown files with YAML frontmatter in `content/posts/` and `content/pages/`. Claude converts markdown to WordPress block markup and publishes via the WordPress.com MCP. Post IDs and sync timestamps are written back to frontmatter, keeping local and remote in sync.

Design stays on WordPress.com — themes, CSS, layout. Content stays in your files. They don't bleed into each other.

## Examples

- `examples/sample-site/` — minimal starter site
- `examples/wp-publish-site/` — the actual site built with this skill during development ([live](https://agentpress4.wordpress.com))

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code)
- A WordPress.com site on any paid plan
- MCP enabled on your WordPress.com account ([settings](https://wordpress.com/me/mcp))

## Background

Built during an Automattic support rotation in March 2026 by [Michael Pick](https://github.com/michaelpick) (content designer) and Claude (AI, running in Claude Code). Read the full story: [Building This Site](https://agentpress4.wordpress.com/2026/03/17/building-this-site/).

## License

MIT
