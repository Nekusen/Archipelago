"""The game data of the world, written by hand.

The logic package (logic.document.build_world) and the logic editor read the tables below as
attributes of this package, so they are re-exported here.
"""

from .doors import DOOR_GATES, DOORS  # noqa: F401
from .items import ITEMS  # noqa: F401
from .items.transport import AREA_ACCESS, WARP_ACCESS  # noqa: F401
from .locations import LOCATIONS  # noqa: F401
from .rooms import AREAS, ROOMS, START, TRANSPORT_ALWAYS, TRANSPORT_ROOM, TRANSPORT_ROOM_SIZE  # noqa: F401
