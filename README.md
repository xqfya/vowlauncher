<img src="assets/vow.svg" width="96" alt="Vow logo">

# Vow Launcher

A Minecraft: Java Edition launcher with Fabric, written in Vow.

- Signs in with a Microsoft account that owns the game. You type your password
  on Microsoft's page, never here. There is no offline or demo mode.
- Installs Minecraft 1.14 and later from Mojang, with Mojang's own Java, and
  checks every file.
- Installs Fabric Loader, reads each mod's `fabric.mod.json`, and warns about
  missing, doubled or clashing mods.
- Finds and installs mods from Modrinth, with the mods they need.

Fabric Loader itself, the part that changes the game while it starts, has to run
inside Java. The launcher downloads the original from fabricmc.net for that.

## Build it

Needs Windows and the Vow compiler. Put the `vow-lang` folder next to this one and
build it (its `build.bat` does that), then run `build.bat` here. It makes
`VowLauncher.exe`. If Vow is somewhere else, set `VOW_EXE` to its `vow.exe`.

## Before anyone can sign in

Microsoft and Mojang only accept registered launchers, and this source comes
without a registration: `CLIENT_ID` in
`launcher/core.vow` is empty. Everything but signing
in and playing works without one. To get your own:

1. Register an app at https://aka.ms/appregistrations, for personal Microsoft
   accounts only.
2. In it, under Authentication, set "Allow public client flows" to Yes.
3. Ask Mojang to approve it at https://aka.ms/mce-reviewappid. Until they do,
   sign-in stops with a message at the Minecraft step.
4. Put the Application (client) ID in `launcher/core.vow` and build the launcher again.

## How it signs in

The way Horizon does: Microsoft's device code, then Xbox Live, then Minecraft. The
browser opens with the code filled in, and the launcher never sees the password.
The sign-in is renewed in the background before it runs out.

## Not affiliated

This is not an official Minecraft product. It is not approved by or associated
with Mojang or Microsoft. It includes no Minecraft files; it downloads them from
Mojang for players who own the game.

## Files

Everything is in `%APPDATA%\VowLauncher`. `instances` has a folder for each
version, with its own mods and worlds. `account.dat` holds the sign-in, encrypted
for your Windows user. Your `.minecraft` folder is
only read: Mods > From Minecraft copies mods out of it.

"Convert" on a mod does what Horizon's launcher does: it writes the mod's content
as a mod for Horizon, and says whether it works there, partly or not at all (see
`port/`). The mod's Java code goes beside it as Vow source (see `jar/`). Both
are in the `converted` folder of its version. Minecraft cannot load either; it
still needs the jar.

| In `launcher/` | What it does |
|---|---|
| `account.vow` | sign-in |
| `install.vow` | what a version needs, downloading, starting |
| `mods.vow` | Fabric's mod files and versions, Modrinth |
| `state.vow` | settings, and messages from background work |
| `ui.vow`, `app.vow` | the window |
| `plan.vow` | prints what a version needs, for checking |

| Folder | |
|---|---|
| `launcher/` | the launcher itself |
| `port/` | Horizon's mod converter, rewritten in Vow |
| `jar/` | turns a mod's Java code into Vow source |
| `lib/` | Vow's libraries for windows, networking, JSON and zip, copied from vow-lang |

`python tests/launcher.py`, `python tests/port.py` and `python tests/jar.py` test
them. The first uses stand-in servers on your own computer; the last needs a JDK.

## Licence

MIT (see `LICENSE`), except `port/`. That folder is translated from Horizon and is
under Horizon's licence, LGPL-3.0-or-later: see `port/README.md`. The launcher
includes it, so a `VowLauncher.exe` you share has to meet the LGPL's terms too;
sharing the source with it, as here, does.
