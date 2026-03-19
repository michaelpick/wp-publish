# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A WordPress.com site managed from local markdown files using the `wp-publish` skill. Content lives in `content/posts/` and `content/pages/` as markdown with YAML frontmatter. The `wp-publish` skill handles syncing to WordPress.com.

## Common tasks

- "Push my changes" — publishes new/modified content to WordPress.com
- "Pull the site" — downloads current WordPress.com content to local markdown
- "What's out of sync?" — compares local files against WordPress.com
- "New post about X" — creates a new post file from template

## Directory structure

- `content/posts/` — blog posts as markdown (YYYY-MM-DD-slug.md)
- `content/pages/` — site pages as markdown (slug.md, nested dirs for hierarchy)
- `media/` — images and files referenced in content
- `config.yml` — site URL, theme, navigation, sync settings
- `.env` — credentials (never commit)

## Important

- Always confirm with the user before publishing (setting status to "publish")
- Never commit `.env`
- Preserve custom frontmatter fields
