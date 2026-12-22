# Mods to Horizon, in Vow

Horizon's mod converter (`horizon-port-pack check`), rewritten in Vow. It takes
the content out of a Minecraft mod's jar (blocks, items, recipes, loot tables,
textures, world generation), changes it to Minecraft 26.3's formats, and writes it
as a folder mod for Horizon.

    vow run port/main.vow mod.jar folder

| In the folder | |
|---|---|
| `carry/` | The mod for Horizon |
| `outside/` | Files that were left out |
| `check.json` | The verdict, what ports and what does not |
| `carry-report.json` | The same in detail |

It never carries Java code: a mod that is only code gets the verdict "Doesn't
run". It does not read Horizon's extracted game facts (`--resources`), so blocks
take their shape from the closest vanilla block, as Horizon's `check` does too.
Minecraft itself cannot load the result.

`python tests/port.py` tests it. With `--horizon <horizon-port-pack.exe>` that
compares every file with Horizon's own converter.

## Licence

This folder is a translation of `crates/horizon-port-pack` and parts of
`crates/horizon-mod-package` from [Horizon](https://github.com/horizon-rust/horizon),
by the Horizon Team and its contributors, rewritten from Rust to Vow in December
2026, and is a derived work of them. It is
under Horizon's licence, LGPL-3.0-or-later: see `LICENSE` and `GPL-3.0.txt`. The
Vow Launcher includes it.
