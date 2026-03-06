# HackMD API v1 — Quick Reference

Base URL: `https://api.hackmd.io/v1`
Auth header: `Authorization: Bearer <token>`
Interactive docs: https://api.hackmd.io/v1/docs

---

## Client Script: `hackmd_client.py`

All examples assume the script path is:
```
/sessions/serene-practical-knuth/mnt/hackmd-skill/hackmd/scripts/hackmd_client.py
```
Abbreviated below as `.../hackmd_client.py`

---

## Token Management

| Action | Command |
|--------|---------|
| Save token | `--action save_token --token "<token>"` |
| Test auth | `--action get_me` |

---

## User

| Action | Command |
|--------|---------|
| Get user info | `--action get_me` |

**Response fields:** `id`, `name`, `email`, `userPath`, `photo`, `teams`

---

## Personal Notes

| Action | Command |
|--------|---------|
| List all notes | `--action list_notes` |
| Get one note | `--action get_note --note-id <id>` |
| Create note | `--action create_note --title "..." --content "..."` |
| Update note | `--action update_note --note-id <id> [--title "..."] [--content "..."]` |
| Delete note | `--action delete_note --note-id <id>` |

**Note response fields:** `id`, `title`, `content`, `tags`, `createdAt`, `lastChangedAt`, `publishType`, `publishLink`, `readPermission`, `writePermission`, `shortId`, `userPath`

**Note URL:** `https://hackmd.io/<noteId>`
**Publish URL (if public):** `https://hackmd.io/s/<noteId>`

---

## Teams

| Action | Command |
|--------|---------|
| List teams | `--action list_teams` |

**Team response fields:** `id`, `path`, `name`, `logo`, `description`, `visibility`, `upgradeInfo`

---

## Team Notes

| Action | Command |
|--------|---------|
| List team notes | `--action list_team_notes --team <teamPath>` |
| Get team note | `--action get_team_note --team <teamPath> --note-id <id>` |
| Create team note | `--action create_team_note --team <teamPath> --title "..." --content "..."` |
| Update team note | `--action update_team_note --team <teamPath> --note-id <id> --content "..."` |
| Delete team note | `--action delete_team_note --team <teamPath> --note-id <id>` |

---

## Permission Values

| Type | Options |
|------|---------|
| `--read-perm` | `owner` (private), `signed_in` (HackMD users), `guest` (public) |
| `--write-perm` | `owner` (only you), `signed_in` (HackMD users) |

---

## Optional Flags

| Flag | Type | Notes |
|------|------|-------|
| `--title` | string | Note title |
| `--content` | string | Markdown content |
| `--read-perm` | enum | Default: `owner` |
| `--write-perm` | enum | Default: `owner` |
| `--tags` | space-separated list | e.g. `--tags work backend api` |
| `--team` | string | Team path (not team name) |
| `--note-id` | string | Note ID from URL or list |

---

## How to Extract a Note ID from a URL

| URL format | Note ID location |
|------------|-----------------|
| `https://hackmd.io/AbCdEfGhIj` | `AbCdEfGhIj` |
| `https://hackmd.io/s/AbCdEfGhIj` | `AbCdEfGhIj` |
| `https://hackmd.io/@username/slug` | Use list endpoint to find by title |

---

## Rate Limits

HackMD enforces rate limits. If you hit a 429, wait a few seconds before retrying. The script will exit with the error — just re-run after a short pause.

---

## API Changelog / Notes

- The Teams API was previously documented separately but is still active at `/v1/teams`
- The Swagger UI at `https://api.hackmd.io/v1/docs` always reflects the current spec
- API version header: `X-HackMD-API-Version: 1.0.0`
