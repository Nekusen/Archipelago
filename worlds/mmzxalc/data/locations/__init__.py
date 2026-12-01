from ..model import LocationData
from .bosses import BOSSES
from .disks import DISKS
from .missions import MISSIONS
from .pickups import PICKUPS
from .upgrades import UPGRADES
from .warps import WARPS

LOCATIONS: dict[str, LocationData] = {**DISKS, **UPGRADES, **WARPS, **BOSSES, **MISSIONS, **PICKUPS}
