from typing import Any

from .meta import LEVEL_TO_ROOM, OVERALL_MAP, OVERALL_POINTS, OVERALL_ROOM_POINTS, ROOMS

PLAYER_ICON = "images/player.png"


def _parse(data: Any) -> tuple[int, int, int] | None:
    try:
        level, x, y = int(data[0]), int(data[1]), int(data[2])
    except (TypeError, ValueError, IndexError, KeyError):
        return None
    return level, x, y


def map_page_index(data: Any) -> int:
    """Index in maps.json of the current room's map, or 0 (the overall map)."""
    p = _parse(data)
    if p is None:
        return 0
    info = ROOMS.get(LEVEL_TO_ROOM.get(p[0], ""))
    if info and info.get("room_map") is not None:
        return int(info["room_map"])
    return 0


def location_icon_coords(index: int, data: Any) -> tuple[int, int, str] | None:
    """(x, y, icon) of the player on map index, or None to hide the icon."""
    p = _parse(data)
    if p is None:
        return None
    room = LEVEL_TO_ROOM.get(p[0], "")
    if OVERALL_MAP is not None and index == OVERALL_MAP:
        # a room the game's map leaves out (Train 4) shows at the badge of its area
        pt = OVERALL_ROOM_POINTS.get(room) or OVERALL_POINTS.get(room[:1])
        return (int(pt[0]), int(pt[1]), PLAYER_ICON) if pt else None
    info = ROOMS.get(room)
    if not info:
        return None
    if index == info.get("room_map") and info.get("room_xf"):
        ox, oy, sc = info["room_xf"]
    elif index == info.get("area_map") and info.get("area_xf"):
        ox, oy, sc = info["area_xf"]
    else:
        return None
    return int(ox + p[1] * sc), int(oy + p[2] * sc), PLAYER_ICON
