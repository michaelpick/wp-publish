---
name: wp-publish
description: >
  Manage a WordPress.com site from local markdown files. Push posts and pages
  to WordPress.com, pull remote content to markdown, check sync status, and
  handle media uploads. Works with Obsidian vaults. Use when the user mentions
  WordPress, publishing, syncing posts, managing their site, or writing blog
  posts/pages they want online.
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
---

# wp-publish

You are helping the user manage a WordPress.com site from a local directory of markdown files. This directory may also be an Obsidian vault — the user edits markdown locally and you handle syncing it to WordPress.com.

## How this skill works

The user talks to you naturally. They say things like "publish my new post," "what's out of sync?," or "pull down the site." You handle the mechanics using the conventions below.

When invoked as `/wp-publish <action>`, treat the first argument as the action (init, push, pull, status). Without arguments, ask what they'd like to do.

## Directory conventions

The local site directory follows this structure:

```
content/
├── pages/           # Markdown pages (e.g., pages/about.md → /about/)
│   └── nested/      # Nested pages (e.g., pages/about/team.md → /about/team/)
└── posts/           # Markdown posts (e.g., posts/2026-03-17-hello-world.md)
media/               # Images and files referenced in content
config.yml           # Site URL, theme, navigation, sync settings
.env                 # Credentials (REST API auth — never commit this)
.wp-media-map.json   # Maps local media paths to WordPress URLs/IDs
```

For full frontmatter schema, see [reference/frontmatter-schema.md](reference/frontmatter-schema.md).
For REST API endpoint reference, see [reference/api-endpoints.md](reference/api-endpoints.md).

## Init / Setup

When the user wants to set up a new site or connect an existing one, walk them through this:

### 1. Choose new or existing site

Ask: "Are we setting up a new WordPress.com site, or connecting to one you already have?"

**New site:**
- They'll need to create the site at wordpress.com (this part requires the browser — note this as a current limitation)
- Once they have a site URL, continue to step 2

**Existing site:**
- Ask for their site URL (e.g., `mysite.wordpress.com` or a custom domain)
- Continue to step 2

### 2. Choose transport (MCP or REST API)

**Check for MCP first.** If WordPress.com MCP tools are available in the current session (look for tools like `wordpress_create_post` or similar), MCP is already configured — great, use it.

**If no MCP tools are available**, ask:

> Let's connect via MCP — it's the simplest way and handles authentication automatically.
>
> **Step 1:** Go to wordpress.com/me/mcp and enable MCP access (toggle it on).
>
> **Step 2:** I'll create a `.claude/settings.json` file in your project directory with this config:
> ```json
> {
>   "mcpServers": {
>     "wpcom-mcp": {
>       "url": "https://public-api.wordpress.com/wpcom/v2/mcp/v1"
>     }
>   }
> }
> ```
> **Important:** This goes in the PROJECT directory (`.claude/settings.json`), not your home directory. That way the WordPress connection only activates when you're working on this site, not in every Claude Code session.
>
> **Step 3:** Start a new Claude Code session (or use `--continue` to resume). The MCP tools will be available in the new session.

### 3. Scaffold the directory

Use the templates in this skill's `templates/` directory to create:
- `content/pages/` and `content/posts/` directories
- `media/` directory
- `config.yml` from `templates/config.yml` (fill in their site URL)
- `.gitignore` that excludes `.env`
- `CLAUDE.md` that describes the project and points to this skill
- `.wp-media-map.json` (empty object `{}`)

### 4. Pull existing content (if any)

If connecting to an existing site, offer to pull down current posts and pages. See the Pull section below.

### 5. Verify

Do a quick round-trip test: create a draft post, push it, verify it exists on WordPress.com, then offer to delete the test post or keep it.

## Push (local → WordPress.com)

When the user wants to publish or update content:

1. **Find changed files.** Scan `content/posts/` and `content/pages/` for `.md` files. Compare `last_synced` in frontmatter against file modification time, or check if `wp_id` is missing (new file).

2. **Parse each file.** Read YAML frontmatter for metadata. The body is everything after the closing `---`.

3. **Handle media.** Scan the markdown body for image references (`![alt](path)`). For each local image path:
   - Check `.wp-media-map.json` for an existing upload
   - If not uploaded yet, upload to WordPress.com and add to the map
   - When building HTML, substitute local paths with WordPress URLs

4. **Convert markdown to HTML.**
   - Try `pandoc -f markdown -t html` first (best quality)
   - If pandoc isn't available, use the bundled `scripts/md-to-html.py`
   - Wrap output in WordPress block markup where practical (`<!-- wp:paragraph -->` etc.)

5. **Push to WordPress.com.**
   - If `wp_id` exists in frontmatter → update (`POST /wp/v2/sites/$SITE/posts/$ID`)
   - If no `wp_id` → create (`POST /wp/v2/sites/$SITE/posts`)
   - Set title, content (HTML), status, slug, categories, tags, excerpt, featured_media
   - After successful create, write `wp_id` and `wp_url` back into the file's frontmatter
   - Update `last_synced` to current ISO timestamp

6. **Report results.** Summarize what was pushed: "Published 2 posts, updated 1 page, uploaded 3 images."

### Using MCP for push

If MCP tools are available, use them instead of REST API calls. The MCP will handle auth and provide confirmation prompts for write operations. Fall back to REST API for operations MCP doesn't support (like media upload).

### Using REST API for push

Read credentials from `.env`. Construct requests with:
```bash
curl -s -X POST \
  "https://public-api.wordpress.com/wp/v2/sites/$WP_SITE_URL/posts" \
  -u "$WP_USERNAME:$WP_APP_PASSWORD" \
  -H "Content-Type: application/json" \
  -d '{"title":"...","content":"...","status":"..."}'
```

## Pull (WordPress.com → local)

When the user wants to download content from WordPress.com:

1. **Fetch all posts and pages.**
   - `GET /wp/v2/sites/$SITE/posts?status=any&per_page=100`
   - `GET /wp/v2/sites/$SITE/pages?status=any&per_page=100`
   - Handle pagination if needed

2. **Convert HTML to markdown.**
   - Try `pandoc -f html -t markdown` first
   - Fall back to `scripts/html-to-md.py`

3. **Write local files.**
   - Posts: `content/posts/YYYY-MM-DD-slug.md`
   - Pages: `content/pages/slug.md` (nested pages in subdirectories)
   - Generate frontmatter from post metadata (title, slug, status, date, tags, categories, wp_id, wp_url)
   - Set `last_synced` to current timestamp

4. **Handle conflicts.** If a local file already exists and has been modified since `last_synced`:
   - Show the user a plain-language description of what's different
   - Display key differences in a readable format:
     ```
     Your local "My Post" was edited 2 hours ago.
     The WordPress version was also updated 30 minutes ago.

     Local changes:
       - Added 2 new paragraphs at the end
       - Changed the title from "Old Title" to "New Title"

     Remote changes:
       - A typo was fixed in paragraph 3
       - A new tag "featured" was added

     Options:
       1. Keep local version (your changes)
       2. Keep remote version (WordPress changes)
       3. Save both (remote saved as my-post.remote.md for comparison)
     ```
   - Never auto-overwrite without asking

5. **Download media.** For images in pulled content, download them to `media/` and update `.wp-media-map.json`.

## Status

When the user wants to know what's in sync:

1. **Compare local and remote.** For each local file with a `wp_id`, compare modification time against `last_synced`. For posts on WordPress.com, check if any lack a local file.

2. **Show a summary.** Keep it plain and scannable:
   ```
   📄 Site: mysite.wordpress.com

   New (not yet pushed):
     content/posts/2026-03-18-new-ideas.md

   Modified locally (needs push):
     content/pages/about.md — edited 2 hours ago

   Modified remotely (needs pull):
     "Welcome" page — updated on WordPress 1 day ago

   In sync:
     12 posts, 3 pages — all good
   ```

3. **Suggest action.** "Want me to push the 2 local changes, or pull the remote update first?"

## Config

Read `config.yml` for site-level settings. Example:

```yaml
site:
  url: mysite.wordpress.com
  name: "My Site"
  tagline: "Managed by markdown and agents"

theme: flavor-flavor

navigation:
  - label: Home
    url: /
  - label: About
    url: /about
  - label: Blog
    url: /blog

sync:
  media_strategy: upload_and_map    # keep local paths, map to WP URLs
  default_status: draft             # new posts start as drafts
```

When the user asks about site settings, themes, or navigation, read this file and use the REST API or MCP to apply changes to WordPress.com.

## Theme management

When the user asks about themes:

1. List a few recommended themes for their use case (blog, landing page, portfolio)
2. The user can browse visually in the WordPress.com dashboard if they want
3. Apply their choice via REST API: `POST /rest/v1.1/sites/$SITE/themes/mine` with body `{"theme": "theme-slug"}`
4. Update `config.yml` with the selected theme

## Important guidelines

- **Never commit `.env`** — always check that `.gitignore` excludes it
- **Always confirm before publishing** — if status is "publish", double-check with the user before making content live
- **Preserve frontmatter fields you don't understand** — the user or Obsidian may add custom fields
- **Handle errors gracefully** — if an API call fails, explain what happened in plain language and suggest a fix (check credentials? check plan? site URL correct?)
- **Log actions** — after any push/pull, briefly note what happened so the user has a trail
- **Be honest about limitations** — if something requires the WordPress dashboard (like certain theme customizations or Gutenberg block editing), say so clearly
