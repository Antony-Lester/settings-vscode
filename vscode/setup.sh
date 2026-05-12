#!/usr/bin/env bash
# setup-vscode-profiles.sh
# Run this on a fresh machine after cloning your dotfiles repo.
# Usage: bash ~/dotfiles/vscode/setup.sh

set -e

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROFILES_DIR="$DOTFILES_DIR/profiles"

PROFILE_NAMES=(
    "TypeScript"
    "C Embedded"
    "Rust Embedded"
)
PROFILE_DIRS=(
    "typescript"
    "c-embedded"
    "rust-embedded"
)

# -----------------------------------------------------------------
# 1. Install extensions for each profile
# -----------------------------------------------------------------
for i in "${!PROFILE_NAMES[@]}"; do
    profile="${PROFILE_NAMES[$i]}"
    dir="${PROFILE_DIRS[$i]}"
    ext_file="$PROFILES_DIR/$dir/extensions.txt"

    echo ""
    echo "==> Installing extensions for profile: $profile"

    while IFS= read -r ext || [[ -n "$ext" ]]; do
        # Skip blank lines and comments
        [[ -z "$ext" || "$ext" == \#* ]] && continue
        echo "    Installing $ext ..."
        code --profile "$profile" --install-extension "$ext" --force 2>&1 | grep -v "^$"
    done < "$ext_file"
done

# -----------------------------------------------------------------
# 2. Apply settings.json to each profile
# -----------------------------------------------------------------
echo ""
echo "==> Applying settings..."
python3 "$DOTFILES_DIR/apply-settings.py" "$PROFILES_DIR"

echo ""
echo "Done! Reload VS Code and switch profiles via:"
echo "  File > Preferences > Profiles > <name>"
