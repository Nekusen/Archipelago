# Mega Man ZX Advent

## Where is the options page?

The [player options page for this game](../player-options) contains all the options you need to configure and export a
config file.

## What does randomization do to this game?

The prologue is skipped. A new game starts in Hunter's Camp on Normal difficulty, with the character and the form from
your options. Forms, keys, area access (for those that you can't walk from the Hunter's Camp), upgrades and chips are
items placed somewhere in the multiworld. You can play the areas in any order, as long as you have the items to reach
them.

## What is the goal?

Defeat Albert in Ouroboros. The trip to Ouroboros is offered in Hunter's Camp once you have `required_secret_disks`
Secret Disks. `total_secret_disks` of them are shuffled into the multiworld.

The pause menu shows how many you have. The `/mmzxa_goal` command in the client does too.

## What items and locations get randomized?

Items:

- Fifteen forms: Hu/Re, Model A, ZX, H, F, L and P, and the Pseudoroids Buckfire, Chronoforce, Rospark, Hedgeshock,
  Vulturon, Argoyle & Ugoyle, Queenbee and Bifrost. You can only use the forms you have received.
- Keys: Red Card Key, Green Card Key, Init. Key and Train Repair (the last one is added for the randomizer, and it opens
  up access to Legion HQ).
- Area Access for Control Center, Highway, Floating Ruins and Scrapyard. Each one opens its area on the Transerver map.
- Four Life Ups, four Sub Tanks and four Biometal Upgrades.
- The twelve chips of the Item menu.
- Secret Disks, used for the goal.
- Filler: E-Crystals (25, 50 or 100), Energy Refills, Weapon Energy Refills and 1-Ups.

Locations:

- 83 Secret Disks placed in the levels.
- The four Life Ups, three Sub Tanks and four Biometal Upgrades found in the world.
- Defeating each of the 15 main bosses before Albert.
- The 168 pickups placed in the levels: 18 1-Ups, 40 Life Energy, 57 Weapon Energy and 53 E-Crystals. Enemy drops
  and small pickups do not count.

## What has been changed from the base game?

- New Game skips the prologue.
- START skips every cutscene, also the first time you see it.
- SELECT opens the Transerver map anywhere in the field, for quick travel.
- Pickups show the item they hold. Your own forms, keys, chips, upgrades and Secret Disks use the game's icon. Anything
  else uses the Archipelago logo.
- Items you receive and send are announced in the game's popup. The `notify_*` options and the `/mmzxa_notify` command
  choose which ones are shown.
- The Train Repair item is what lets the train take you to Legion HQ. The Train mission has to be done too.

## How does the boss logic work?

By default the logic expects any Mega Man form (Model A, ZX, H, F, L or P) before each boss and mini-boss, and Model A
before Albert. The `boss_logic` option lets you change this for each fight. See [boss_logic.md](boss_logic.md).

## Can I play offline?

No. The client gives you every item, including your own. Keep it connected to the server while you play, also in a
single-player game.

## Is DeathLink supported?

Yes, with the `death_link` option. Your deaths are sent, and a received death kills you as soon as you have control.
`infinite_lives` goes well with it.

## Is there a tracker?

Yes, Universal Tracker. Its map tab shows the world map, one map per area and one per room, and follows your position.
The map images come from the Mega Man ZX Advent tracker pack. The [setup guide](setup_en.md) says where to set its
path. UT does not need your YAML for this game.
