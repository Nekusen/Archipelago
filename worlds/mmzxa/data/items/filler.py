from ..model import E_CRYSTALS, ENERGY_REFILL, EXTRA_LIFE, WEAPON_REFILL, FillerItem

FILLERS: dict[str, FillerItem] = {
    "25 E-Crystals": FillerItem(id=0x00C2, effect=E_CRYSTALS, amount=25, weight=3),
    "50 E-Crystals": FillerItem(id=0x00C3, effect=E_CRYSTALS, amount=50, weight=2),
    "100 E-Crystals": FillerItem(id=0x00C0, effect=E_CRYSTALS, amount=100, weight=1),
    "Energy Refill": FillerItem(id=0x00C4, effect=ENERGY_REFILL, weight=3),
    "Weapon Energy Refill": FillerItem(id=0x00C5, effect=WEAPON_REFILL, weight=2),
    "1-Up": FillerItem(id=0x00C1, effect=EXTRA_LIFE, weight=2),
}
