#!/usr/bin/env bash
# setup-vscode-profiles.sh
# Run this on a fresh machine after cloning your dotfiles repo.
# Usage: bash ~/dotfiles/vscode/setup.sh

set -e

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROFILES_DIR="$DOTFILES_DIR/profiles"

PROFILE_DIRS=(
    "typescript"
    "c-embedded"
    "rust-embedded"
)

# -----------------------------------------------------------------
# 1. Create profiles in VS Code state database
# -----------------------------------------------------------------
echo "==> Creating profiles in VS Code state database..."
python3 "$DOTFILES_DIR/create-profiles.py"

# -----------------------------------------------------------------
# 2. Install ALL extensions globally
#    (VS Code profile extension isolation is managed in the UI)
# -----------------------------------------------------------------
echo ""
echo "==> Installing extensions globally..."

for dir in "${PROFILE_DIRS[@]}"; do
    ext_file="$PROFILES_DIR/$dir/extensions.txt"
    [[ -f "$ext_file" ]] || continue

    echo "    -- $dir --"
    while IFS= read -r ext || [[ -n "$ext" ]]; do
        [[ -z "$ext" || "$ext" == \#* ]] && continue
        echo "    Installing $ext ..."
        code --install-extension "$ext" --force 2>&1 | grep -v "^$"
    done < "$ext_file"
done

# -----------------------------------------------------------------
# 3. Apply per-profile settings.json
# -----------------------------------------------------------------
echo ""
echo "==> Applying per-profile settings..."
python3 "$DOTFILES_DIR/apply-settings.py" "$PROFILES_DIR"

echo ""
echo "==> Setting up global git pre-commit hook..."
HOOKS_DIR="$DOTFILES_DIR/../git/hooks"
GIT_HOOKS_TARGET="$HOME/.config/git/hooks"

mkdir -p "$GIT_HOOKS_TARGET"
cp "$HOOKS_DIR/pre-commit" "$GIT_HOOKS_TARGET/pre-commit"
chmod +x "$GIT_HOOKS_TARGET/pre-commit"

# Tell git to use this hooks directory for every repo on this machine
git config --global core.hooksPath "$GIT_HOOKS_TARGET"
echo "  Global hooks installed at $GIT_HOOKS_TARGET"
echo "  Active for all repos. Bypass with: git commit --no-verify"

echo ""
echo "================================================================"
echo "Done!"
echo ""
echo "Next steps:"
echo "  1. Fully restart VS Code (close all windows and reopen)"
echo "  2. Switch profiles via: File > Preferences > Profiles > <name>"
echo "  3. Per profile, open Extensions (Ctrl+Shift+X) and disable"
echo "     extensions not relevant to that profile using the '...' menu"
echo "     -> 'Disable (Profile)' on each unwanted extension."
echo ""
echo "Pre-commit hook runs automatically on every 'git commit'."
echo "Bypass once with: git commit --no-verify"
echo "================================================================"
