#!/usr/bin/env python3
"""
apply-settings.py
Finds each VS Code profile directory and writes the corresponding settings.json.

Usage: python3 apply-settings.py <profiles-source-dir>
"""

import json
import os
import shutil
import sys
from pathlib import Path

VSCODE_USER_DIR = Path.home() / ".config" / "Code" / "User"
PROFILE_STORAGE = VSCODE_USER_DIR / "profiles"

PROFILE_MAP = {
    "TypeScript":    "typescript",
    "C Embedded":    "c-embedded",
    "Rust Embedded": "rust-embedded",
}


def find_profile_dirs() -> dict[str, Path]:
    """Return {profile_name: profile_settings_dir} by reading VS Code profile storage."""
    result = {}

    if not PROFILE_STORAGE.exists():
        print("  No profile storage directory found — run setup.sh first to create profiles.")
        return result

    for entry in PROFILE_STORAGE.iterdir():
        if not entry.is_dir():
            continue
        profile_json = entry / "profile.json"
        if not profile_json.exists():
            continue
        try:
            data = json.loads(profile_json.read_text())
            name = data.get("name", "")
            if name in PROFILE_MAP:
                result[name] = entry
        except (json.JSONDecodeError, OSError):
            continue

    return result


def apply_settings(profiles_source_dir: Path) -> None:
    profile_dirs = find_profile_dirs()

    if not profile_dirs:
        print("  No matching profiles found in VS Code storage.")
        print("  Make sure setup.sh has been run and VS Code has been opened at least once.")
        return

    for profile_name, source_key in PROFILE_MAP.items():
        source_settings = profiles_source_dir / source_key / "settings.json"
        if not source_settings.exists():
            print(f"  [SKIP] {profile_name}: no settings.json found at {source_settings}")
            continue

        if profile_name not in profile_dirs:
            print(f"  [SKIP] {profile_name}: profile directory not found in VS Code storage")
            continue

        dest_dir = profile_dirs[profile_name]
        dest_settings = dest_dir / "settings.json"

        # Merge: preserve any existing keys not in our file
        existing = {}
        if dest_settings.exists():
            try:
                existing = json.loads(dest_settings.read_text())
            except (json.JSONDecodeError, OSError):
                pass

        new_settings = json.loads(source_settings.read_text())
        merged = {**existing, **new_settings}

        dest_settings.write_text(json.dumps(merged, indent=4))
        print(f"  [OK]   {profile_name} -> {dest_settings}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <profiles-source-dir>")
        sys.exit(1)

    source = Path(sys.argv[1])
    if not source.is_dir():
        print(f"Error: {source} is not a directory")
        sys.exit(1)

    apply_settings(source)
