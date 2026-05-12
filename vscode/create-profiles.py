#!/usr/bin/env python3
"""
create-profiles.py
Creates VS Code profiles by writing directly to VS Code's state database
and profile directories. Run this ONCE on a fresh machine before setup.sh.

Requires: python3, sqlite3 (stdlib)
"""

import hashlib
import json
import os
import shutil
import sqlite3
import string
import sys
from pathlib import Path

VSCODE_USER_DIR = Path.home() / ".config" / "Code" / "User"
STATE_DB = VSCODE_USER_DIR / "globalStorage" / "state.vscdb"
PROFILES_DIR = VSCODE_USER_DIR / "profiles"

PROFILES = [
    {"name": "TypeScript",    "shortName": "TS"},
    {"name": "C Embedded",    "shortName": "CE"},
    {"name": "Rust Embedded", "shortName": "RE"},
]


def make_profile_id(name: str) -> str:
    """Generate a deterministic short ID from the profile name (matches VS Code's approach)."""
    # VS Code uses a random ID, but we use a deterministic hash for reproducibility
    h = hashlib.sha1(name.encode()).hexdigest()
    # VS Code profile IDs are alphanumeric, ~8 chars
    return h[:8]


def create_profile_dirs(profiles: list[dict]) -> list[dict]:
    """Create profile directories and settings.json placeholders."""
    PROFILES_DIR.mkdir(parents=True, exist_ok=True)
    result = []
    for p in profiles:
        pid = make_profile_id(p["name"])
        profile_dir = PROFILES_DIR / pid
        profile_dir.mkdir(exist_ok=True)

        # Write profile.json (used by apply-settings.py to identify the profile)
        profile_json = profile_dir / "profile.json"
        profile_json.write_text(json.dumps({
            "name": p["name"],
            "id": pid,
            "shortName": p["shortName"],
        }, indent=2))

        result.append({**p, "id": pid, "location": pid})
        print(f"  Created profile dir: {profile_dir}")
    return result


def write_to_state_db(profiles_with_ids: list[dict]) -> None:
    """Insert profile metadata into VS Code's SQLite state database."""
    if not STATE_DB.exists():
        print(f"  Warning: state database not found at {STATE_DB}")
        print("  VS Code must be opened at least once before running this script.")
        return

    # Build the userDataProfiles JSON value VS Code expects
    profile_entries = []
    for p in profiles_with_ids:
        profile_entries.append({
            "id": p["id"],
            "name": p["name"],
            "shortName": p["shortName"],
            "location": p["location"],
            "useDefaultFlags": {
                "settings": False,
                "keybindings": True,
                "tasks": True,
                "snippets": True,
                "extensions": False,
                "globalState": True,
            },
        })

    value = json.dumps(profile_entries)

    conn = sqlite3.connect(str(STATE_DB))
    try:
        cur = conn.cursor()
        # Upsert the userDataProfiles key
        cur.execute(
            "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
            ("userDataProfiles", value),
        )
        conn.commit()
        print(f"  Written {len(profile_entries)} profiles to state database.")
    finally:
        conn.close()


if __name__ == "__main__":
    print("Creating VS Code profiles...")

    profiles_with_ids = create_profile_dirs(PROFILES)
    write_to_state_db(profiles_with_ids)

    print("")
    print("Profiles created. Now run:")
    print("  bash ~/dotfiles/vscode/setup.sh")
    print("Then fully restart VS Code (close all windows and reopen).")
