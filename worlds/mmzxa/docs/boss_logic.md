# The boss_logic option

`boss_logic` sets what you must have before the logic expects you to beat a boss or mini-boss. It only changes the
logic. In the game you can fight with whatever you have.

By default every boss and mini-boss asks for any Mega Man form (Model A, ZX, H, F, L or P). Albert asks for Model A.

A requirement you write here replaces the default. To keep the default, add `MEGAMAN` to yours (`Model A` for Albert).
An empty requirement (`""`) means nothing is needed for that fight.

## Bosses

Use the boss name or its room code as the key.

| Boss                 | Room | Area               |
|----------------------|------|--------------------|
| Hedgeshock           | A-4  | Mysterious Lab 4   |
| Buckfire             | C-2  | Train 2            |
| Chronoforce          | E-4  | Arctic Ice Floe 4  |
| Rospark              | F-4  | Tower of Verdure 4 |
| Atlas                | G-4  | Oil Field 4        |
| Siarnaq              | H-1  | Legion HQ 1        |
| Queenbee             | I-4  | Control Center 4   |
| Thetis               | J-4  | Highway 4          |
| Aeolus               | K-4  | Floating Ruins 4   |
| Vulturon             | L-4  | Scrapyard 4        |
| Vent/Aile            | M-2  | Quarry 2           |
| Spidrill Neo         | M-4  | Quarry 4           |
| Argoyle & Ugoyle     | N-1  | Waterfall Ruins 1  |
| Bifrost              | O-3  | Bio Lab 3          |
| Prometheus & Pandora | P-4  | Undersea Volcano 4 |
| Albert               | Q-4  | Ouroboros 4        |

The eight Pseudoroids (Buckfire, Chronoforce, Rospark, Hedgeshock, Vulturon, Argoyle & Ugoyle, Queenbee and Bifrost)
are fought again in the boss rush of Ouroboros 2. Their requirement applies there too, unless `skip_boss_rush` is on.

## Mini-bosses

| Mini-boss         | Room | Area               |
|-------------------|------|--------------------|
| Langbrach         | E-2  | Arctic Ice Floe 2  |
| Spidrill          | F-2  | Tower of Verdure 2 |
| Desert Aspis      | G-2  | Oil Field 2        |
| Capsule Converter | I-2  | Control Center 2   |
| Cankerfly         | J-2  | Highway 2          |
| Circrush          | J-3  | Highway 3          |
| Crushpactor DD    | M-3  | Quarry 3           |
| Giganto Bole      | N-4  | Waterfall Ruins 4  |

With `skip_minibosses: always` only Spidrill is fought (this is because you can't access the lower floors without it),
so the requirements of the others are ignored.

## Writing a requirement

A requirement is a text made of the pieces below, combined with `&` (and), `|` (or) and parentheses.

| Write                               | Meaning                                                   |
|-------------------------------------|-----------------------------------------------------------|
| `Model A`, `Model ZX`, `Model H`... | you have that form (short: `A`, `ZX`, `H`, `F`, `L`, `P`) |
| `Buckfire`, `Queenbee`...           | you have that Pseudoroid form                             |
| `Hu`                                | you have the human form of your character                 |
| `any Mega Man`, or `MEGAMAN`        | any of Model A, ZX, H, F, L or P                          |
| `Forms x3`, or `FORMS>=3`           | at least that many of the fourteen forms                  |
| `Life Up x2`, or `LIFEUP>=2`        | at least that many Life Ups (1 to 4)                      |
| `Sub Tank x1`, or `SUBTANK>=1`      | at least that many Sub Tanks (1 to 4)                     |
| `Biometal Upgrade x2`, or `WEUP>=2` | at least that many Biometal Upgrades (1 to 4)             |
| `ABSORBER`, `ICE_BOOTS`...          | you have that chip                                        |

The chips are `ABSORBER`, `ERASER`, `FEATHERWEIGHT`, `EXTENDER`, `ICE_BOOTS`, `WIND_BOOTS`, `FROG`, `WARRIOR_HELMET`,
`SOCCER_BALL`, `MAGIC_PUMPKIN`, `DEMON_BUSTER` and `BABY_DOLL`.

A Life Up, Sub Tank, Biometal Upgrade or chip named in a requirement becomes a progression item.

Keep in mind:

- A boss can only appear once. Its name and its room code are the same boss.
- A requirement can only name items, not other bosses or missions.
- If your requirements make the seed impossible, generation stops with an error that names the bosses.

## Example

```yaml
boss_logic:
  Chronoforce: "Model F | Buckfire"
  Queenbee: "MEGAMAN & Life Up x2"
  Spidrill: "MEGAMAN & ICE_BOOTS"
  Albert: "Model A & Forms x6 & Sub Tank x2 & Life Up x4"
  Buckfire: ""
```
