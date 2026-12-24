# METAL MAX - UPGRADED

**English** · [日本語](README.ja.md) · [Português](README.pt-BR.md)

Unofficial gameplay mod for **Metal Max 3** (Nintendo DS). It works with the original Japanese game, the English version and the Brazilian Portuguese version.

## Download

**[Download the installer for Windows](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest/download/METAL_MAX_UPGRADED_Installer.exe)** (15 MB) · [All files](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest)

![Installer window](images/installer-en.png)

## What it changes

**Controls**
- Hold B to run, and walk diagonally.
- Hold L for turbo, in battles and in text boxes.
- Press R in battle to turn 3x speed on or off.
- When aiming a weapon with adjustable range, L and R change the range.

**Interface**
- Menus and text are twice as fast.
- The HP of the selected target is shown in battle.
- The danger sensor works from the start.
- The skill menu remembers the last skill used.
- Searching an empty spot shows a quick "..." balloon.

**New content**
- **Lure:** a new skill for the main character at level 25. Choose a monster and bring it to you.
- **Ken**, from Metal Max 2: Reloaded, can be recruited at Nukka's Bar.
- The chassis shop can revert a chassis to its original model.

![Target HP in battle, Brazilian Portuguese version](images/battle.png)

## Installation

You need 64-bit Windows and your own ROM. **The game is not included.**

1. Open the installer. The flags in the upper corner change the language of the whole program.
2. Select your `.nds` file. The installer detects the version and picks the right patch.
3. Choose the folder and one of the modes:
   - **Full installation for Windows (recommended):** downloads the melonDS emulator from its official page, sets it up and creates a desktop shortcut.
   - **Create only the modded game (.nds):** for another emulator or platform. Works offline.

Your ROM is never changed. Windows may warn that the program is unknown, because it has no digital signature. You can compare the file with the published [SHA-256](SHA256.txt).

### Supported ROMs

The file name does not matter. The content must be exactly one of these:

| Version | Size (bytes) | CRC32 | SHA-256 |
| --- | --- | --- | --- |
| Japanese, original | 67,108,864 | `0FC508B3` | `a22662355b6437727de54cb9ffb06284b5b9eea9e62a9e7b99806440de062ff5` |
| English, Metal Dreamers v1.0 | 67,108,864 | `F6793E12` | `4c47388a075a2deee3cabd1e630e1968d844b51b0a29429e2743fa8ec00e3595` |
| Brazilian Portuguese, [Kernell Tozi v1.0.0](https://github.com/KernellTozi/metal-max-3-pt-br) | 66,897,300 | `AF7CEE5A` | `ad1b05f0aa4ce0e243c7468ee4f5270b6cf9a889c688e4a0d8cb6644ea30cfd6` |

### Other systems

The [download page](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest) also has the patches in BPS format, for a patcher such as Flips. Use the one that matches your ROM:

| Patch | Apply to | SHA-256 of the result |
| --- | --- | --- |
| `METAL_MAX_UPGRADED_v1.0.0_JP.bps` | Japanese | `3eb9607113f7c2720c06838c6d9f9bb124c9e56fcb45587b874cafb00ff181d5` |
| `METAL_MAX_UPGRADED_v1.0.0_ENG.bps` | English | `7e9ac5a78f97acb5d978e9f29e36fe5e7efca7e3ded692637b58710d324714a1` |
| `METAL_MAX_UPGRADED_v1.0.0_BR.bps` | Brazilian Portuguese | `1073f9ed875f1ad5b3b1086d4061462540cd6ba7985c1bf902060c35c638a1e4` |

## Good to know

- To continue a save from the game without the mod, copy the `.sav` file to the new folder and give it the same name as the game. Keep a copy of the original.
- After Ken joins your team, that save only works with the mod.
- It was tested on melonDS 1.1. The modded game is larger than 64 MB and was not tested on flashcards or on a real console.

Found a problem? [Open an issue](https://github.com/KernellTozi/metal-max-3-upgraded/issues), preferably with a screenshot and the version you use.

## Source code

The installer is free software under the [GPL-3.0](LICENSE). The code is in [`installer/`](installer). [How to build](installer/README.md) · [Third-party licenses](installer/licencas/THIRD_PARTY_NOTICES.md)

The license covers the installer code. The patches, the mod, and the game's trademarks and art have their own origin and terms.

## Credits

- **Kernell Tozi:** mod direction, testing and Brazilian Portuguese translation. Programming and installer made with artificial intelligence (Claude).
- **Metal Dreamers:** English translation of the game, which is their work and property. This mod is not affiliated with the team.
- **[melonDS](https://melonds.kuribo64.net/):** maintained by its own team.

Non-profit fan work. Metal Max 3, Metal Max 2: Reloaded and their characters belong to their owners. Do not sell it or distribute it together with the ROM.
