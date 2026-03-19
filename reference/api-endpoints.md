# WordPress.com REST API Quick Reference

Base URL: `https://public-api.wordpress.com`

All authenticated requests use: `Authorization: Basic base64(username:application_password)`

`$SITE` can be a numeric site ID or domain (e.g., `mysite.wordpress.com`).

## Posts

| Action | Method | Endpoint |
|---|---|---|
| List posts | GET | `/wp/v2/sites/$SITE/posts?status=any&per_page=100` |
| Get post by slug | GET | `/wp/v2/sites/$SITE/posts?slug=my-post&status=any` |
| Create post | POST | `/wp/v2/sites/$SITE/posts` |
| Update post | POST | `/wp/v2/sites/$SITE/posts/$ID` |
| Delete post | DELETE | `/wp/v2/sites/$SITE/posts/$ID` |

**Post body fields:** `title`, `content` (HTML), `status`, `slug`, `excerpt`, `categories` (array of IDs), `tags` (array of IDs), `featured_media` (media ID), `date` (ISO 8601)

## Pages

| Action | Method | Endpoint |
|---|---|---|
| List pages | GET | `/wp/v2/sites/$SITE/pages?status=any&per_page=100` |
| Create page | POST | `/wp/v2/sites/$SITE/pages` |
| Update page | POST | `/wp/v2/sites/$SITE/pages/$ID` |

**Page body fields:** same as posts, plus `parent` (page ID for nesting)

## Media

| Action | Method | Endpoint |
|---|---|---|
| List media | GET | `/wp/v2/sites/$SITE/media` |
| Upload media | POST | `/wp/v2/sites/$SITE/media` |
| Get media | GET | `/wp/v2/sites/$SITE/media/$ID` |

**Upload:** send as `multipart/form-data` with file in `file` field. Optional: `title`, `alt_text`, `caption`.

## Categories & Tags

| Action | Method | Endpoint |
|---|---|---|
| List categories | GET | `/wp/v2/sites/$SITE/categories` |
| Create category | POST | `/wp/v2/sites/$SITE/categories` |
| List tags | GET | `/wp/v2/sites/$SITE/tags` |
| Create tag | POST | `/wp/v2/sites/$SITE/tags` |

**Note:** posts and pages accept category/tag IDs, not names. Look up or create the taxonomy term first, then use its ID.

## Site settings

| Action | Method | Endpoint |
|---|---|---|
| Get settings | GET | `/rest/v1.1/sites/$SITE/settings` |
| Update settings | POST | `/rest/v1.1/sites/$SITE/settings` |

**Settable fields:** `blogname` (site title), `blogdescription` (tagline), `timezone_string`, `lang`, and more.

## Themes

| Action | Method | Endpoint |
|---|---|---|
| List themes | GET | `/wp/v2/sites/$SITE/themes` |
| Activate theme | POST | `/rest/v1.1/sites/$SITE/themes/mine` |

**Activate body:** `{"theme": "theme-slug"}`

## Menus

| Action | Method | Endpoint |
|---|---|---|
| List menus | GET | `/wp/v2/sites/$SITE/menus` |
| Create menu | POST | `/wp/v2/sites/$SITE/menus` |
| List menu items | GET | `/wp/v2/sites/$SITE/menu-items` |
| Create menu item | POST | `/wp/v2/sites/$SITE/menu-items` |

## User info

| Action | Method | Endpoint |
|---|---|---|
| Current user | GET | `/rest/v1.4/me` |
| User's sites | GET | `/rest/v1.1/me/sites` |

## Pagination

List endpoints support `per_page` (max 100) and `page` parameters. Response headers include `X-WP-Total` and `X-WP-TotalPages`.

## Error handling

- **401:** auth problem — check username and application password
- **403:** insufficient permissions — check user role on the site
- **404:** site or resource not found — check site URL and post/page ID
- **429:** rate limited — wait and retry
