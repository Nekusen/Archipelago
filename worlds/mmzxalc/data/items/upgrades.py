from ..model import UpgradeItem

UPGRADES: dict[str, UpgradeItem] = {
    "Life Up": UpgradeItem(id=0x0080, copies=4),
    "Sub Tank": UpgradeItem(id=0x0081, copies=4),
    "Biometal Upgrade": UpgradeItem(id=0x0082, copies=4),
}
