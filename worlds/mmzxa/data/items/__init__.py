from ..model import ItemData
from .chips import CHIPS
from .filler import FILLERS
from .forms import FORMS, HUMAN_FORMS
from .goal import GOAL_ITEMS
from .keys import KEYS
from .transport import AREA_ACCESS_ITEMS, WARP_POINT_ITEMS
from .upgrades import UPGRADES

ITEMS: dict[str, ItemData] = {
    **FORMS,
    **HUMAN_FORMS,
    **AREA_ACCESS_ITEMS,
    **WARP_POINT_ITEMS,
    **KEYS,
    **UPGRADES,
    **CHIPS,
    **GOAL_ITEMS,
    **FILLERS,
}
