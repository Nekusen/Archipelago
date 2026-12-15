# Enemy Plando

Enemy Plando lets you choose which enemy borgs you fight. You can do it for the whole game, for a few
missions, for a zone, or for one single enemy.

It goes in your YAML, under `Gotcha Force:`, with the name `enemy_plando`.

## Vanilla is always respected

Enemy Plando is part of the enemy randomizer. It never changes something you asked to keep vanilla:

* If Enemy Randomization is `vanilla`, the whole list is ignored. Use `balanced` or `chaos`.
* If Commander Ace Borgs is `vanilla`, the signature borg of each rival commander (their ace) is never
  changed.
* If Boss Borgs is `vanilla`, the bosses and the borgs that come with a boss are never changed.

Three missions are never changed either: the first mission (1) and the two versions of the Galactic
Emperor battle (22 and 137).

## Quick examples

The enemies of the whole game are one of these three borgs:

```yaml
enemy_plando:
  - borgs: [Normal Ninja, Sasuke, Garuda]
```

Ninjas in missions 16 and 17:

```yaml
enemy_plando:
  - missions: [16, 17]
    borgs: [_ninja]
```

No Garuda in Little Hill:

```yaml
enemy_plando:
  - zone: Little Hill
    exclude: [Garuda]
```

One exact enemy in one exact place:

```yaml
enemy_plando:
  - mission: 45
    slots: [0]
    borgs: Death ICBM
```

Only Little Hill is randomized, and the rest of the game keeps its original enemies:

```yaml
enemy_plando:
  - borgs: vanilla
  - zone: Little Hill
    borgs: random
```

You can put as many entries as you want in the same list.

## How to write an entry

`enemy_plando` is a list. Each item that starts with `-` is an entry. An entry says where it applies and
what it does there.

### Where it applies

| Key | What it covers |
|---|---|
| `mission: 45` | That mission. |
| `missions: [16, 17]` | Those missions. |
| `zone: Little Hill` | Every mission in that zone. |
| `zones: [Little Hill, The Pit]` | Every mission in those zones. |
| none of them | Every mission. `missions: all` does the same. |

The mission numbers are in the [mission ids doc](mission_ids_en.md). That doc also tells you the zone of
each mission.

You can use missions and zones in the same entry. The entry then covers all of them.

### What it does

| Key | What it does |
|---|---|
| `borgs` | The enemies are picked from this list, and from nothing else. |
| `exclude` | The enemies can never be one of these borgs. |

An entry needs at least one of the two.

Both keys take the same kind of names as Enemy Randomization Blacklist:

* A borg name, like `Garuda` or `Death ICBM`.
* A whole tribe, with `_` in front, like `_ninja` or `_dragon`.

The tribes are `_air`, `_angel`, `_bug`, `_death`, `_demon`, `_dragon`, `_fortress`, `_girl`, `_gun`,
`_hero`, `_idol`, `_knight`, `_knuckle`, `_machine`, `_musha`, `_ninja`, `_nurse`, `_tank`, `_wing` and
`_wizard`.

Upper case and lower case do not matter. If you only want one name, you can write it without the
brackets: `borgs: Death ICBM`.

If an entry has both keys, the enemies come from `borgs` without the ones in `exclude`. For example,
this gives ninjas, but never Sasuke:

```yaml
enemy_plando:
  - zone: Kakeru's Home
    borgs: [_ninja]
    exclude: [Sasuke]
```

### Two special words for `borgs`

Instead of a list of names, `borgs` can be one of these words:

| Word | What it does |
|---|---|
| `borgs: vanilla` | The enemies are the ones of the original game. They are not randomized. |
| `borgs: random` | The enemies are randomized as usual, as if no entry above covered them. |

With `borgs: vanilla` you can randomize one part of the game and leave the rest as it was. If you write
`borgs: vanilla` for every mission and nothing else, you get the same enemies as with Enemy
Randomization set to `vanilla`.

These words go alone. You cannot mix them with borg names in the same `borgs`.

### Which enemies of the mission: `slots`

An entry with no `slots` covers every enemy of the mission that is allowed to change. That includes the
aces of rival commanders and the bosses, unless their own option is `vanilla` (see the top of this
page).

With `slots` you can make the entry smaller:

| Key | What it covers |
|---|---|
| `slots: regular` | Only the regular enemies. Aces, bosses and the borgs that come with a boss are left to their own options. |
| `slots: [0, 3]` | Only the enemies in those slots. |
| `slots: all` | The same as not writing `slots`. |

Every enemy of a mission has a slot number. The [enemy slots doc](enemy_slots_en.md) lists them all.

This turns the regular enemies of the whole game into ninjas. Aces and bosses stay as Commander Ace
Borgs and Boss Borgs set them:

```yaml
enemy_plando:
  - slots: regular
    borgs: [_ninja]
```

### Borgs that are in your blacklist: `force`

A plando entry can ask for a borg that you also put in Enemy Randomization Blacklist. `force` decides
who wins:

* `force: false` (the default): the blacklist wins. The entry uses the borgs of its list that are not
  blacklisted. If all of them are blacklisted, the entry is ignored, those enemies are randomized as
  usual, and the generation log has a warning that tells you why.
* `force: true`: the entry wins. It uses exactly the borgs you wrote.

You can set it in two places:

* The option `enemy_plando_force` sets it for all your entries.
* A `force` key inside an entry sets it for that entry only. This one counts when both are there.

```yaml
enemy_randomization_blacklist: [_dragon]
enemy_plando_force: false
enemy_plando:
  - mission: 45
    slots: [0]
    borgs: Cosmic Dragon
    force: true        # this entry may use a dragon
  - zone: Stone River
    borgs: [_dragon, _knight]   # no force here: only knights
```

`force` only matters for a list of borgs. `exclude`, `borgs: vanilla` and `borgs: random` never clash
with the blacklist.

## When two entries cover the same enemy

Entries are read from top to bottom, and the lower one wins:

* A `borgs` entry replaces what the entries above it said for that enemy.
* An `exclude` entry removes its borgs from what the entries above it allowed.

So write the general entries first and the specific ones after them:

```yaml
enemy_plando:
  - borgs: [_ninja, _gun]     # the whole game: ninjas and gun borgs
  - zone: The Pit
    exclude: [_ninja]         # in The Pit: only gun borgs are left
  - mission: 45
    slots: [0]
    borgs: Death ICBM         # this enemy: a Death ICBM
```

## How the borg is picked

* If the list has one borg, the enemy is that borg.
* If it has several, it depends on Enemy Randomization:
  * `chaos`: any borg of the list, at random.
  * `balanced`: a borg of the list that is about as strong as the enemy it replaces.
* With `exclude`, an enemy only changes if it was going to be one of the excluded borgs. Then another
  borg takes its place.

The same seed always gives the same enemies, and changing one entry does not shuffle the enemies of the
other missions.

## What is ignored

These do nothing and give no error, so you can use the same list in different seeds:

* A mission that is not in your seed, or a number that is not a mission.
* A slot number that the mission does not have.
* Missions 1, 22 and 137.
* Everything that is kept vanilla (see the top of this page).

When you name one of these on purpose, the generation log tells you. That is the case of a mission 1,
22 or 137 written by its number, of an entry that tries to change the slot of an ace or a boss kept
vanilla, and of the whole list when Enemy Randomization is `vanilla`.

## What stops the generation

A mistake in the list stops the generation with a message that says which entry is wrong:

* A borg, tribe or zone name that does not exist. For a borg name, the message suggests the closest one.
* A key that is not one of `mission`, `missions`, `zone`, `zones`, `slots`, `borgs`, `exclude` and
  `force`.
* An entry with no `borgs` and no `exclude`.

## Good to know

* Your gacha checks follow the enemies. A borg only has gacha checks if it shows up as an enemy in your
  seed, so a short `borgs` list for the whole game leaves you with few gacha checks.
* The logic follows the enemies too. Strong enemies make a mission ask for more GF Energy. A plando with
  very strong borgs in the first missions can make the seed fail to generate.
* A boss that brings other borgs with it (like the Dark Knight) stops being a group when you change the
  boss. The borgs that came with it and have their own slot stay, unless your entry covers them too.
* `borgs: vanilla` only brings back the original borg. Enemy AI Randomization and Enemy Level
  Randomization still apply to it.
* The Galactic Emperor cannot be placed. It can only fight in its own battle.
* Missions 7 and 12 share two enemies, so a change to them shows up in both. The enemy slots doc says
  which slots.
* Enemy Plando does not change the borgs of your partners.
