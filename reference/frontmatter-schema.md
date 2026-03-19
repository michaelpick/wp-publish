# Frontmatter Schema

All content files use YAML frontmatter between `---` markers at the top of the file.

## Posts (`content/posts/*.md`)

```yaml
---
title: "Post Title"                    # Required
slug: post-title                       # Auto-generated from title if omitted
status: draft                          # draft | publish | private | pending
date: 2026-03-17                       # Publication date (ISO 8601)
tags:                                  # Optional list
  - tag-one
  - tag-two
categories:                            # Optional list
  - category-name
excerpt: "Short description"           # Optional — used in previews and SEO
featured_image: ../media/hero.jpg      # Optional — relative path to local image
wp_id:                                 # WordPress post ID — set after first push, do not edit
wp_url:                                # WordPress URL — set after first push, do not edit
last_synced:                           # ISO timestamp — set by the skill, do not edit
---
```

## Pages (`content/pages/*.md`)

Same schema as posts, with these differences:
- `date` is optional (pages are typically undated)
- No `categories` (pages don't use categories in WordPress)
- `tags` are optional but less common for pages
- Nested pages mirror the directory structure: `pages/about/team.md` → `/about/team/`

## Filename conventions

- **Posts:** `YYYY-MM-DD-slug.md` (e.g., `2026-03-17-hello-world.md`)
- **Pages:** `slug.md` (e.g., `about.md`)

## Fields managed by the skill

These fields are written by the skill and should not be edited manually:

| Field | Set when | Purpose |
|---|---|---|
| `wp_id` | After first push | Links the local file to the WordPress post/page |
| `wp_url` | After first push | The live URL on WordPress.com |
| `last_synced` | After any push or pull | Tracks when the file was last synced |

## Custom fields

You can add any additional YAML fields for your own use (Obsidian properties, personal tags, notes). The skill preserves fields it doesn't recognize.
