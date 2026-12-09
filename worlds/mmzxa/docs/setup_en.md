# Mega Man ZX Advent Setup Guide

## Required Software

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 or later.
- [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) 2.10 or later, with its NDS core (melonDS).
- Your own Mega Man ZX Advent (USA) ROM, game code `YZXE`. The Archipelago community cannot provide it.
- The `mmzxa.apworld` file.
- Optional: [Universal Tracker](https://github.com/FarisTheAncient/Archipelago/releases) and the [Mega Man ZX Advent
  tracker pack](https://github.com/Nekusen/MegaManZXA-Tracker/releases/latest), a zip with the map images. Keep the pack
  zipped. UT asks for it the first time it opens the map tab.
  You can also set its path in `host.yaml`, key `ut_pack_path` under `mmzxa_settings`.

## Configuring BizHawk

Open `EmuHawk.exe` and change these settings:

- Go to `Config > Customize`. On the Advanced tab, turn `AutoSaveRAM` off.

## Generating and Patching a Game

1. Copy `mmzxa.apworld` into the `custom_worlds` folder of your Archipelago install, or double-click it.
2. Create your options file (YAML). Use "Generate Template Options" in the Archipelago Launcher and edit
   `Mega Man ZX Advent.yaml` or use the "Options Creator" inside the Archipelago Launcher.
3. Follow the general Archipelago instructions for
   [generating a game](https://archipelago.gg/tutorial/Archipelago/setup/en#on-your-local-installation).
   Your patch file ends in `.apmmzxa` and is inside the output zip.
4. Open `ArchipelagoLauncher.exe`, select "Open Patch" and pick your `.apmmzxa` file.
5. The first time, the launcher asks for your Mega Man ZX Advent (USA) ROM.
6. A patched `.nds` file is created next to the patch file. It is your copy of the game and must not be shared.
7. The first time, the BizHawk Client also asks where `EmuHawk.exe` is.

## Connecting to a Server

Opening the patch file normally does steps 1 to 5 for you. Keep them in mind in case you have to reconnect.

1. Mega Man ZX Advent uses Archipelago's BizHawk Client. If it is not open, start it from the launcher.
2. Make sure EmuHawk is running the patched `.nds`.
3. In EmuHawk, go to `Tools > Lua Console`. This window must stay open while you play.
4. In the Lua Console, go to `Script > Open Script...`.
5. Open `data/lua/connector_bizhawk_generic.lua` from your Archipelago install folder.
6. The client window should say it connected and recognised Mega Man ZX Advent. The slot name is read from the ROM.
7. Enter your room's address and port (for example `archipelago.gg:38281`) in the top field and click Connect.

Then start a New Game. Keep the client connected while you play. Every item you get comes through it.

## Troubleshooting

- The client says the ROM is not patched for Archipelago: you loaded the original ROM. Open the `.apmmzxa` file and
  play the `.nds` it creates.
- The client does not recognise the game: check that your `mmzxa.apworld` is the same version the seed was generated
  with.
- Items you received do not show up: they are only given during gameplay, not in menus or cutscenes. If the client is
  disconnected, reconnect.