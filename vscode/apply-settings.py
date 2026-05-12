#!/usr/bin/env python3
"""
apply-settings.py
Applies VS Code settings to each profile.

Merge order (later values win):
  1. global/settings.json  — best-practice defaults shared by all profiles
  2. profiles/<name>/settings.json  — profile-specific overrides

Usage: python3 apply-settings.py <profiles-source-dir>
"""

import json
import re
import sys
from pathlib import Path

VSCODE_USER_DIR = Path.home() / ".config" / "Code" / "User"
PROFILE_STORAGE = VSCODE_USER_DIR / "profiles"

PROFILE_MAP = {
    "TypeScript":    "typescript",
    "C Embedded":    "c-embedded",
    "Rust Embedded": "rust-embedded",
}


def strip_comments(text: str) -> str:
    """Remove // line comments from a JSON-with-comments file."""
    # Remove // comments (but not inside strings)
    text = re.sub(r'(?<!:)//.*', '', text)
    return text


def load_json(path: Path) -> dict:
    """Load a JSON or JSON-with-comments file."""
    return json.loads(strip_comments(path.read_text()))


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

    # Load global settings (shared baseline for all profiles)
    global_settings_path = profiles_source_dir.parent / "global" / "settings.json"
    global_settings: dict = {}
    if global_settings_path.exists():
        global_settings = load_json(global_settings_path)
        print(f"  Loaded global settings from {global_settings_path}")

        # Also write global settings to the Default profile (the VS Code base)
        default_settings = VSCODE_USER_DIR / "settings.json"
        existing_default: dict = {}
        if default_settings.exists():
            try:
                existing_default = load_json(default_settings)
            except (json.JSONDecodeError, OSError):
                pass
        merged_default = {**existing_default, **global_settings}
        default_settings.write_text(json.dumps(merged_default, indent=4))
        print(f"  [OK]   Default profile -> {default_settings}")
    else:
        print(f"  [WARN] No global/settings.json found at {global_settings_path}")

    if not profile_dirs:
        print("  No named profiles found in VS Code storage — only global settings applied.")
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

        # Merge order: global -> profile-specific (profile wins on conflicts)
        profile_settings = load_json(source_settings)
        merged = {**global_settings, **profile_settings}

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
