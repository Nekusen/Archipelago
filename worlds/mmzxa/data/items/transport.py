from ..model import TransportItem

# Without warpsanity: the first room of each of the four areas
AREA_ACCESS_ITEMS: dict[str, TransportItem] = {
    "Area Access - Control Center": TransportItem(id=0x0049, room="i01"),
    "Area Access - Highway": TransportItem(id=0x004A, room="j01"),
    "Area Access - Floating Ruins": TransportItem(id=0x004B, room="k01"),
    "Area Access - Scrapyard": TransportItem(id=0x004C, room="l01"),
}

# With warpsanity: one item per warp point
WARP_POINT_ITEMS: dict[str, TransportItem] = {
    "Warp Point - Mysterious Lab 3": TransportItem(id=0x0103, room="a03"),
    "Warp Point - Mysterious Lab 4": TransportItem(id=0x0104, room="a04"),
    "Warp Point - Train 1": TransportItem(id=0x0106, room="c01"),
    "Warp Point - Train 3": TransportItem(id=0x0108, room="c03"),
    "Warp Point - Arctic Ice Floe 1": TransportItem(id=0x010E, room="e01"),
    "Warp Point - Arctic Ice Floe 2": TransportItem(id=0x010F, room="e02"),
    "Warp Point - Arctic Ice Floe 3": TransportItem(id=0x0110, room="e03"),
    "Warp Point - Arctic Ice Floe 4": TransportItem(id=0x0111, room="e04"),
    "Warp Point - Tower of Verdure 2": TransportItem(id=0x0113, room="f02"),
    "Warp Point - Tower of Verdure 3": TransportItem(id=0x0114, room="f03"),
    "Warp Point - Tower of Verdure 4": TransportItem(id=0x0115, room="f04"),
    "Warp Point - Oil Field 1": TransportItem(id=0x0116, room="g01"),
    "Warp Point - Oil Field 2": TransportItem(id=0x0117, room="g02"),
    "Warp Point - Oil Field 3": TransportItem(id=0x0118, room="g03"),
    "Warp Point - Oil Field 4": TransportItem(id=0x0119, room="g04"),
    "Warp Point - Legion HQ 1": TransportItem(id=0x011A, room="h01"),
    "Warp Point - Legion HQ 2": TransportItem(id=0x011B, room="h02"),
    "Warp Point - Legion HQ 4": TransportItem(id=0x011D, room="h04"),
    "Warp Point - Control Center 1": TransportItem(id=0x011E, room="i01"),
    "Warp Point - Control Center 2": TransportItem(id=0x011F, room="i02"),
    "Warp Point - Control Center 3": TransportItem(id=0x0120, room="i03"),
    "Warp Point - Control Center 4": TransportItem(id=0x0121, room="i04"),
    "Warp Point - Highway 1": TransportItem(id=0x0122, room="j01"),
    "Warp Point - Highway 2": TransportItem(id=0x0123, room="j02"),
    "Warp Point - Highway 3": TransportItem(id=0x0124, room="j03"),
    "Warp Point - Highway 4": TransportItem(id=0x0125, room="j04"),
    "Warp Point - Floating Ruins 1": TransportItem(id=0x0126, room="k01"),
    "Warp Point - Floating Ruins 2": TransportItem(id=0x0127, room="k02"),
    "Warp Point - Floating Ruins 3": TransportItem(id=0x0128, room="k03"),
    "Warp Point - Floating Ruins 4": TransportItem(id=0x0129, room="k04"),
    "Warp Point - Scrapyard 1": TransportItem(id=0x012A, room="l01"),
    "Warp Point - Scrapyard 2": TransportItem(id=0x012B, room="l02"),
    "Warp Point - Scrapyard 3": TransportItem(id=0x012C, room="l03"),
    "Warp Point - Scrapyard 4": TransportItem(id=0x012D, room="l04"),
    "Warp Point - Quarry 1": TransportItem(id=0x012E, room="m01"),
    "Warp Point - Waterfall Ruins 1": TransportItem(id=0x0132, room="n01"),
    "Warp Point - Waterfall Ruins 2": TransportItem(id=0x0133, room="n02"),
    "Warp Point - Waterfall Ruins 3": TransportItem(id=0x0134, room="n03"),
    "Warp Point - Waterfall Ruins 4": TransportItem(id=0x0135, room="n04"),
    "Warp Point - Bio Lab 1": TransportItem(id=0x0136, room="o01"),
    "Warp Point - Bio Lab 2": TransportItem(id=0x0137, room="o02"),
    "Warp Point - Bio Lab 3": TransportItem(id=0x0138, room="o03"),
    "Warp Point - Bio Lab 4": TransportItem(id=0x0139, room="o04"),
}

WARP_ACCESS = {item.room: name for name, item in WARP_POINT_ITEMS.items()}
AREA_ACCESS = {item.room: name for name, item in AREA_ACCESS_ITEMS.items()}
