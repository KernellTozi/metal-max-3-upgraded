# Metal Max 3 Upgraded

**English** · [日本語](README.ja.md) · [Português](README.pt-BR.md)

Unofficial gameplay mod for **Metal Max 3** (Nintendo DS). It works with the original Japanese game, the English version and the Brazilian Portuguese version.

## Download

**[Download the installer for Windows](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest/download/METAL_MAX_3_UPGRADED_Installer.exe)** (15 MB) · [All files](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest)

![Installer window](images/installer-en.png)

## What it changes

**Controls**
- Hold B to run, and walk diagonally.
- Board your vehicles from twice as far away.
- Hold L for turbo, in battles and in text boxes.
- Press R in battle to turn 3x speed on or off.
- When aiming a weapon with adjustable range, L and R change the range.

**Interface**
- Menus and text are twice as fast.
- The HP of the selected target is shown in battle.
- The danger sensor works from the start.
- The skill menu remembers the last skill used.
- Searching an empty spot shows a quick "..." balloon.
- Vending machines sell with a single press, and their prize draw runs at 3x speed.
- The car wash asks only once.

**New content**
- **Lure:** a new skill for the main character at level 25. Choose a monster and bring it to you.
- **Ken**, from Metal Max 2: Reloaded, can be recruited at Nukka's Bar.
- The chassis shop can revert a chassis to its original model.
- Reach level 999 with experience alone. Level Metaphin, no longer needed, was replaced by the Gold Bar.
- Each engine upgrade adds 0.10 t of load capacity and only 0.01 t of weight.
- The vehicle camouflage item stays on until you turn it off. It has no effect on foot and works again when you get back in the vehicle.

**Fix**
- Fixes a crash of the original game in battles with many enemies and shots on screen.

See [what is new in each version](https://github.com/KernellTozi/metal-max-3-upgraded/releases).

![Target HP in battle, Brazilian Portuguese version](images/battle.png)

## Installation

You need 64-bit Windows and your own ROM. **The game is not included.**

1. Open the installer. The flags in the upper corner change the language of the whole program.
2. Select your `.nds` file. The installer detects the version and picks the right patch.
3. With **New installation** selected, choose the folder and one of the modes:
   - **Full installation for Windows (recommended):** downloads the melonDS emulator from its official page, sets it up and creates a desktop shortcut.
   - **Create only the modded game (.nds):** for another emulator or platform. Works offline.

To play in Brazilian Portuguese, the ROM must have our [PT-BR translation v1.1](https://github.com/KernellTozi/metal-max-3-pt-br). Apply the translation first, then the mod.

Your ROM is never changed. Windows may warn that the program is unknown, because it has no digital signature. You can compare the file with the published [SHA-256](SHA256.txt).

### Updating from an older version

Save inside the game and close the emulator first.

1. Open the new installer and select **Update installed game**.
2. Choose your ROM without the mod and the folder where the game is installed.
3. Click **Update**. Only the game is replaced: your save, controls, melonDS and the shortcut stay as they are. The installer also makes a backup copy of your save in the same folder.

Continue from the save inside the game. An emulator save state made in the older version may crash. If you use the camouflage item and are coming from version 1.0.0, turn it on once more.

### Supported ROMs

The file name does not matter. The content must be exactly one of these:

| Version | Size (bytes) | CRC32 | SHA-256 |
| --- | --- | --- | --- |
| Japanese, original | 67,108,864 | `0FC508B3` | `a22662355b6437727de54cb9ffb06284b5b9eea9e62a9e7b99806440de062ff5` |
| English, Metal Dreamers v1.0 | 67,108,864 | `F6793E12` | `4c47388a075a2deee3cabd1e630e1968d844b51b0a29429e2743fa8ec00e3595` |
| Brazilian Portuguese, [Kernell Tozi v1.1.0 or v1.1.1](https://github.com/KernellTozi/metal-max-3-pt-br) | 66,897,300 | `11F52D61` | `13112a87968989f39d958afce63b77b9c9cce83fe59ae3bd9fbe93ac5784a9b2` |

### Other systems

The [download page](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest) also has the patches in BPS format, for a patcher such as Flips. Use the one that matches your ROM:

| Patch | Apply to | SHA-256 of the result |
| --- | --- | --- |
| `METAL_MAX_3_UPGRADED_v1.1.1_JP.bps` | Japanese | `f9b277a5d177735342b00d5573d2334fc7c0bca078ce48507a9f0fa7d1a638a3` |
| `METAL_MAX_3_UPGRADED_v1.1.1_ENG.bps` | English | `13e428926d8e71620a07409c95312938973d0b9fe24b209f916449c29cfd3f5e` |
| `METAL_MAX_3_UPGRADED_v1.1.1_BR.bps` | Brazilian Portuguese | `151ed97092e3ee1e650ff8ee9506392400fc602719d45219cffa406dea0a254e` |

## Good to know

- To continue a save from the game without the mod, copy the `.sav` file to the new folder and give it the same name as the game. Keep a copy of the original.
- After Ken joins your team, that save only works with the mod.
- It was tested on melonDS 1.1. The modded game is larger than 64 MB and was not tested on flashcards or on a real console.

Found a problem? [Open an issue](https://github.com/KernellTozi/metal-max-3-upgraded/issues), preferably with a screenshot and the version you use.

## Source code

The installer is free software under the [GPL-3.0](LICENSE). The code is in [`installer/`](installer). [How to build](installer/README.md) · [Third-party licenses](installer/licencas/THIRD_PARTY_NOTICES.md)

The license covers the installer code. The mod and its patches follow the [terms of use](#terms-of-use). The game's trademarks and art belong to their owners.

## Terms of use

You are free to do the following, without asking first, as long as you respect the conditions below:

- Modify this mod and publish your own version.
- Include it in translation projects.
- Use it as a base for mods of other games.
- Share it for free on websites, forums and social media.
- Use the installer in your own projects. Its code is open source under GPL-3.0, so you can study it, modify it and adapt it to other games.

**Conditions**

1. **Non-commercial use only.** Selling this mod, versions derived from it or ROMs that contain it is strictly forbidden, directly or indirectly. This includes mini consoles, memory cards, physical media, paid services and commercial bundles. The mod must always reach players for free. This is not negotiable.
2. **Be open about AI.** This project was made with the help of artificial intelligence. If you use it in another project, say so clearly in your documentation and posts. Do not present that part as made entirely by hand.
3. **Keep it collaborative.** If you publish a version based on this mod, make its editable files, scripts and documentation public on GitHub, so others can study and improve it. Do not include the ROM or files extracted from the game. Derived versions must follow these same conditions.
4. **Give credit.** Metal Max 3 Upgraded, by Kernell Tozi, developed with the help of artificial intelligence.
5. **Respect third-party rights.** These permissions cover only the original contributions of this project, not the original game, its trademarks and assets, or the work of others. Share only patches and files you are allowed to publish.

The installer's code follows [GPL-3.0](LICENSE) instead of these conditions, but the mod included in it still follows them.

## Credits

- **Kernell Tozi:** mod direction, testing and Brazilian Portuguese translation. Programming and installer made with artificial intelligence (Claude).
- **Metal Dreamers:** English translation of the game, which is their work and property. This mod is not affiliated with the team.
- **[melonDS](https://melonds.kuribo64.net/):** maintained by its own team.

Non-profit fan work. Metal Max 3, Metal Max 2: Reloaded and their characters belong to their owners. Do not sell it or distribute it together with the ROM.
