#!/usr/bin/env python3
"""
HackMD API Client
A CLI tool for interacting with the HackMD REST API v1.

Usage:
    python3 hackmd_client.py --action <action> [options]

Token is stored in ~/.hackmd_config.json and auto-loaded.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# ── Configuration ──────────────────────────────────────────────────────────────

CONFIG_PATH = Path.home() / ".hackmd_config.json"
BASE_URL = "https://api.hackmd.io/v1"


def load_token() -> str | None:
    """Load the API token from the config file or environment variable."""
    # Environment variable takes precedence
    if token := os.environ.get("HMD_API_TOKEN"):
        return token
    # Fall back to config file
    if CONFIG_PATH.exists():
        try:
            config = json.loads(CONFIG_PATH.read_text())
            return config.get("token")
        except (json.JSONDecodeError, IOError):
            return None
    return None


def save_token(token: str) -> None:
    """Persist the API token to the config file."""
    config = {}
    if CONFIG_PATH.exists():
        try:
            config = json.loads(CONFIG_PATH.read_text())
        except (json.JSONDecodeError, IOError):
            pass
    config["token"] = token
    CONFIG_PATH.write_text(json.dumps(config, indent=2))
    # Restrict permissions so other users can't read the token
    CONFIG_PATH.chmod(0o600)


# ── HTTP helpers ───────────────────────────────────────────────────────────────

def api_request(
    method: str,
    path: str,
    token: str,
    body: dict | None = None,
) -> dict | list:
    """Make an authenticated request to the HackMD API."""
    url = f"{BASE_URL}{path}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            detail = json.loads(raw)
        except json.JSONDecodeError:
            detail = {"message": raw}
        error_out = {
            "error": True,
            "status": e.code,
            "message": detail.get("message", str(e)),
        }
        print(json.dumps(error_out, indent=2), file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(json.dumps({"error": True, "message": f"Connection error: {e.reason}"}), file=sys.stderr)
        sys.exit(1)


# ── Actions ────────────────────────────────────────────────────────────────────

def get_me(token: str) -> dict:
    return api_request("GET", "/me", token)


def list_notes(token: str) -> list:
    return api_request("GET", "/notes", token)


def get_note(token: str, note_id: str) -> dict:
    return api_request("GET", f"/notes/{note_id}", token)


def create_note(
    token: str,
    title: str = "",
    content: str = "",
    read_perm: str = "owner",
    write_perm: str = "owner",
    tags: list[str] | None = None,
) -> dict:
    body: dict = {
        "readPermission": read_perm,
        "writePermission": write_perm,
    }
    if title:
        body["title"] = title
    if content:
        body["content"] = content
    if tags:
        body["tags"] = tags
    return api_request("POST", "/notes", token, body=body)


def update_note(
    token: str,
    note_id: str,
    content: str | None = None,
    title: str | None = None,
    read_perm: str | None = None,
    write_perm: str | None = None,
) -> dict:
    body = {}
    if content is not None:
        body["content"] = content
    if title is not None:
        body["title"] = title
    if read_perm is not None:
        body["readPermission"] = read_perm
    if write_perm is not None:
        body["writePermission"] = write_perm
    return api_request("PATCH", f"/notes/{note_id}", token, body=body)


def delete_note(token: str, note_id: str) -> dict:
    return api_request("DELETE", f"/notes/{note_id}", token)


def list_teams(token: str) -> list:
    return api_request("GET", "/teams", token)


def list_team_notes(token: str, team_path: str) -> list:
    return api_request("GET", f"/teams/{team_path}/notes", token)


def get_team_note(token: str, team_path: str, note_id: str) -> dict:
    return api_request("GET", f"/teams/{team_path}/notes/{note_id}", token)


def create_team_note(
    token: str,
    team_path: str,
    title: str = "",
    content: str = "",
    read_perm: str = "owner",
    write_perm: str = "owner",
    tags: list[str] | None = None,
) -> dict:
    body: dict = {
        "readPermission": read_perm,
        "writePermission": write_perm,
    }
    if title:
        body["title"] = title
    if content:
        body["content"] = content
    if tags:
        body["tags"] = tags
    return api_request("POST", f"/teams/{team_path}/notes", token, body=body)


def update_team_note(
    token: str,
    team_path: str,
    note_id: str,
    content: str | None = None,
    title: str | None = None,
    read_perm: str | None = None,
    write_perm: str | None = None,
) -> dict:
    body = {}
    if content is not None:
        body["content"] = content
    if title is not None:
        body["title"] = title
    if read_perm is not None:
        body["readPermission"] = read_perm
    if write_perm is not None:
        body["writePermission"] = write_perm
    return api_request("PATCH", f"/teams/{team_path}/notes/{note_id}", token, body=body)


def delete_team_note(token: str, team_path: str, note_id: str) -> dict:
    return api_request("DELETE", f"/teams/{team_path}/notes/{note_id}", token)


# ── CLI ────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="HackMD API CLI client",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument(
        "--action",
        required=True,
        choices=[
            "save_token",
            "get_me",
            "list_notes",
            "get_note",
            "create_note",
            "update_note",
            "delete_note",
            "list_teams",
            "list_team_notes",
            "get_team_note",
            "create_team_note",
            "update_team_note",
            "delete_team_note",
        ],
        help="API action to perform",
    )

    # Auth
    p.add_argument("--token", help="API token (only needed for save_token)")

    # Note fields
    p.add_argument("--note-id", help="Note ID")
    p.add_argument("--title", help="Note title")
    p.add_argument("--content", help="Note content (Markdown)")
    p.add_argument(
        "--read-perm",
        choices=["owner", "signed_in", "guest"],
        default="owner",
        help="Read permission (default: owner)",
    )
    p.add_argument(
        "--write-perm",
        choices=["owner", "signed_in"],
        default="owner",
        help="Write permission (default: owner)",
    )
    p.add_argument("--tags", nargs="*", help="Tags (space-separated)")

    # Team
    p.add_argument("--team", help="Team path (e.g. 'my-team')")

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── save_token doesn't need an existing token ──────────────────────────
    if args.action == "save_token":
        if not args.token:
            print(json.dumps({"error": True, "message": "--token is required for save_token"}))
            sys.exit(1)
        save_token(args.token)
        print(json.dumps({"success": True, "message": "Token saved to ~/.hackmd_config.json"}))
        return

    # ── All other actions need a token ─────────────────────────────────────
    token = load_token()
    if not token:
        print(
            json.dumps({
                "error": True,
                "needs_token": True,
                "message": (
                    "No API token found. Please paste your HackMD API token. "
                    "Generate one at: HackMD Settings → API → Create API Token."
                ),
            })
        )
        sys.exit(1)

    # ── Dispatch ───────────────────────────────────────────────────────────
    result: dict | list

    match args.action:
        case "get_me":
            result = get_me(token)

        case "list_notes":
            result = list_notes(token)

        case "get_note":
            if not args.note_id:
                print(json.dumps({"error": True, "message": "--note-id is required"}))
                sys.exit(1)
            result = get_note(token, args.note_id)

        case "create_note":
            result = create_note(
                token,
                title=args.title or "",
                content=args.content or "",
                read_perm=args.read_perm,
                write_perm=args.write_perm,
                tags=args.tags,
            )

        case "update_note":
            if not args.note_id:
                print(json.dumps({"error": True, "message": "--note-id is required"}))
                sys.exit(1)
            result = update_note(
                token,
                args.note_id,
                content=args.content,
                title=args.title,
                read_perm=args.read_perm if args.read_perm != "owner" else None,
                write_perm=args.write_perm if args.write_perm != "owner" else None,
            )

        case "delete_note":
            if not args.note_id:
                print(json.dumps({"error": True, "message": "--note-id is required"}))
                sys.exit(1)
            result = delete_note(token, args.note_id)

        case "list_teams":
            result = list_teams(token)

        case "list_team_notes":
            if not args.team:
                print(json.dumps({"error": True, "message": "--team is required"}))
                sys.exit(1)
            result = list_team_notes(token, args.team)

        case "get_team_note":
            if not args.team or not args.note_id:
                print(json.dumps({"error": True, "message": "--team and --note-id are required"}))
                sys.exit(1)
            result = get_team_note(token, args.team, args.note_id)

        case "create_team_note":
            if not args.team:
                print(json.dumps({"error": True, "message": "--team is required"}))
                sys.exit(1)
            result = create_team_note(
                token,
                args.team,
                title=args.title or "",
                content=args.content or "",
                read_perm=args.read_perm,
                write_perm=args.write_perm,
                tags=args.tags,
            )

        case "update_team_note":
            if not args.team or not args.note_id:
                print(json.dumps({"error": True, "message": "--team and --note-id are required"}))
                sys.exit(1)
            result = update_team_note(
                token,
                args.team,
                args.note_id,
                content=args.content,
                title=args.title,
            )

        case "delete_team_note":
            if not args.team or not args.note_id:
                print(json.dumps({"error": True, "message": "--team and --note-id are required"}))
                sys.exit(1)
            result = delete_team_note(token, args.team, args.note_id)

        case _:
            print(json.dumps({"error": True, "message": f"Unknown action: {args.action}"}))
            sys.exit(1)

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
