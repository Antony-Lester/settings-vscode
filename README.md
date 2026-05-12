# settings-vscode

Portable VS Code settings — profiles, global defaults, and a git pre-commit hook.
Clone this repo on any machine and run one script to be fully set up.

## What's included

| Thing                          | What it does                                                                                             |
| ------------------------------ | -------------------------------------------------------------------------------------------------------- |
| **global/settings.json**       | Best-practice defaults applied to _all_ profiles (format on save, autosave, git autofetch, file hygiene) |
| **profiles/\*/settings.json**  | Per-profile overrides (theme, language-specific settings)                                                |
| **profiles/\*/extensions.txt** | Extensions to install for each profile                                                                   |
| **git/hooks/pre-commit**       | Runs `cargo fmt`, `clippy`, `eslint`, `prettier`, or `clang-format` on staged files before every commit  |

## Profiles

| Profile           | Theme            | Purpose                                |
| ----------------- | ---------------- | -------------------------------------- |
| **TypeScript**    | Dracula          | Web / Node / TS development            |
| **C Embedded**    | Night Owl        | Embedded C, STM32, cortex-debug        |
| **Rust Embedded** | Catppuccin Mocha | Embedded Rust, probe-rs, rust-analyzer |

## Setup on a new machine

```bash
git clone https://github.com/<you>/settings-vscode ~/settings-vscode
cd ~/settings-vscode/vscode
bash setup.sh
```

Restart VS Code, then switch profiles via `File > Preferences > Profiles`.

## How the settings merge works

```
global/settings.json          ← applied first (shared baseline)
  +
profiles/<name>/settings.json ← applied second (profile wins on conflicts)
  =
~/.config/Code/User/profiles/<id>/settings.json
```

Global settings are also written to the Default profile so they apply even when no named profile is active.

## Pre-commit hook

Installed globally — runs on every `git commit` across all repos.

| Language | Check                                            |
| -------- | ------------------------------------------------ |
| Rust     | `cargo fmt --check` + `cargo clippy -D warnings` |
| TS/JS    | `eslint --max-warnings=0` + `prettier --check`   |
| C/C++    | `clang-format` diff check                        |

**Bypass once:** `git commit --no-verify`
**Disable globally:** `git config --global --unset core.hooksPath`

## Structure

```
settings-vscode/
  vscode/
    setup.sh               ← run this on a new machine
    create-profiles.py     ← creates VS Code profile dirs + DB entries
    apply-settings.py      ← merges global + profile settings into VS Code
    global/
      settings.json        ← shared best-practice settings
    profiles/
      typescript/
        extensions.txt
        settings.json
      c-embedded/
        extensions.txt
        settings.json
      rust-embedded/
        extensions.txt
        settings.json
  git/
    hooks/
      pre-commit           ← global lint-before-commit hook
```
