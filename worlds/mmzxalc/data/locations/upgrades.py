from ..model import LIFE_UP, SUB_TANK, WEAPON_ENERGY_UP, UpgradeLocation

UPGRADES: dict[str, UpgradeLocation] = {
    "Tower of Verdure 3: Life Up": UpgradeLocation(
        id=0x0100, category=LIFE_UP, slot=0, room="f03", pos=(920, 824), index=34
    ),
    "Control Center 1: Life Up": UpgradeLocation(
        id=0x0101, category=LIFE_UP, slot=1, room="i01", pos=(1560, 264), index=22
    ),
    "Scrapyard 2: Life Up": UpgradeLocation(id=0x0102, category=LIFE_UP, slot=2, room="l02", pos=(352, 3992), index=10),
    "Waterfall Ruins 2: Life Up": UpgradeLocation(
        id=0x0103, category=LIFE_UP, slot=3, room="n02", pos=(384, 2072), index=6
    ),
    "Arctic Ice Floe 2: Sub Tank": UpgradeLocation(
        id=0x0110, category=SUB_TANK, slot=0, room="e02", pos=(3320, 488), index=44
    ),
    "Legion HQ 2: Sub Tank": UpgradeLocation(
        id=0x0111, category=SUB_TANK, slot=1, room="h02", pos=(4312, 904), index=52
    ),
    "Mysterious Lab 3: Sub Tank": UpgradeLocation(
        id=0x0112, category=SUB_TANK, slot=2, room="a03", pos=(10672, 936), index=106
    ),
    "Floating Ruins 3: Sub Tank": UpgradeLocation(id=0x0113, category=SUB_TANK, slot=3, room="k03", active=False),
    "Oil Field 2: Biometal Upgrade": UpgradeLocation(
        id=0x0120, category=WEAPON_ENERGY_UP, slot=0, room="g02", pos=(4224, 840), index=65
    ),
    "Highway 1: Biometal Upgrade": UpgradeLocation(
        id=0x0121, category=WEAPON_ENERGY_UP, slot=1, room="j01", pos=(3344, 1064), index=40
    ),
    "Quarry 3: Biometal Upgrade": UpgradeLocation(
        id=0x0122, category=WEAPON_ENERGY_UP, slot=2, room="m03", pos=(3488, 1400), index=41
    ),
    "Bio Lab 2: Biometal Upgrade": UpgradeLocation(
        id=0x0123, category=WEAPON_ENERGY_UP, slot=3, room="o02", pos=(2136, 744), index=19
    ),
}
