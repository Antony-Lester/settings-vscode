# dotfiles

Personal dotfiles — portable VS Code profile setup.

## VS Code Profiles

Three profiles, each with a distinct theme and purpose-specific extensions.

| Profile | Theme | Purpose |
|---|---|---|
| **TypeScript** | Dracula | Web / Node / TS development |
| **C Embedded** | Night Owl | Embedded C, STM32, cortex-debug |
| **Rust Embedded** | Catppuccin Mocha | Embedded Rust, probe-rs, rust-analyzer |

## Setup on a new machine

```bash
git clone https://github.com/<you>/dotfiles ~/dotfiles
cd ~/dotfiles/vscode
bash setup.sh
```

Then reload VS Code and switch profiles via:  
`File > Preferences > Profiles > <name>`

## Structure

```
vscode/
  setup.sh                  # bootstrap script
  apply-settings.py         # writes settings.json into VS Code profile dirs
  profiles/
    typescript/
      extensions.txt        # one extension ID per line
      settings.json         # profile-specific VS Code settings
    c-embedded/
      extensions.txt
      settings.json
    rust-embedded/
      extensions.txt
      settings.json
```

## Updating

Edit the `settings.json` or `extensions.txt` for a profile and re-run `setup.sh`.  
Commit and push to keep GitHub in sync.
