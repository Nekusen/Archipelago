from ..bosses import (
    AEOLUS,
    ARGOYLE_UGOYLE,
    ATLAS,
    BIFROST,
    BUCKFIRE,
    CHRONOFORCE,
    HEDGESHOCK,
    PROMETHEUS_PANDORA,
    QUEENBEE,
    ROSPARK,
    SIARNAQ,
    SPIDRILL_NEO,
    THETIS,
    VENT_AILE,
    VULTURON,
)
from ..missions import Mission
from ..model import MissionLocation

MISSIONS: dict[str, MissionLocation] = {
    "Mission - Transport Container": MissionLocation(
        id=0x0303,
        mission=Mission.TRANSPORT_CONTAINER,
        room="c02",
        bosses=(BUCKFIRE,),
        after_bosses=7,
        offer=False,
        active=False,
    ),
    "Mission - Crash Site (Ice Floe)": MissionLocation(
        id=0x0304, mission=Mission.CRASH_SITE_ICE_FLOE, room="e04", bosses=(CHRONOFORCE,), after_bosses=3, active=False
    ),
    "Mission - Crash Site (Tower)": MissionLocation(
        id=0x0305, mission=Mission.CRASH_SITE_TOWER, room="f04", bosses=(ROSPARK,), after_bosses=3, active=False
    ),
    "Mission - Crash Site (Oil Field)": MissionLocation(
        id=0x0306, mission=Mission.CRASH_SITE_OIL_FIELD, room="g04", bosses=(ATLAS,), after_bosses=4, active=False
    ),
    "Mission - Deliver the Biometal": MissionLocation(
        id=0x0307, mission=Mission.DELIVER_THE_BIOMETAL, room="h03", bosses=(SIARNAQ,), after_bosses=3, active=False
    ),
    "Mission - Model W (Center)": MissionLocation(
        id=0x0308, mission=Mission.MODEL_W_CENTER, room="i04", bosses=(QUEENBEE,), after_bosses=3, active=False
    ),
    "Mission - Model W (Highway)": MissionLocation(
        id=0x0309, mission=Mission.MODEL_W_HIGHWAY, room="j04", bosses=(THETIS,), after_bosses=3, active=False
    ),
    "Mission - Model W (F.Ruins)": MissionLocation(
        id=0x030A, mission=Mission.MODEL_W_F_RUINS, room="k04", bosses=(AEOLUS,), after_bosses=3, active=False
    ),
    "Mission - Model W (Scrapyard)": MissionLocation(
        id=0x030B, mission=Mission.MODEL_W_SCRAPYARD, room="l04", bosses=(VULTURON,), after_bosses=3, active=False
    ),
    "Mission - Retrieve Model W": MissionLocation(
        id=0x030C,
        mission=Mission.RETRIEVE_MODEL_W,
        room="m04",
        bosses=(VENT_AILE, SPIDRILL_NEO),
        after_bosses=5,
        active=False,
    ),
    "Mission - Get Albert (Waterfall)": MissionLocation(
        id=0x030D,
        mission=Mission.GET_ALBERT_WATERFALL,
        room="n04",
        bosses=(ARGOYLE_UGOYLE,),
        after_bosses=3,
        active=False,
    ),
    "Mission - Get Albert (Lab)": MissionLocation(
        id=0x030E, mission=Mission.GET_ALBERT_LAB, room="a04", bosses=(HEDGESHOCK,), after_bosses=4, active=False
    ),
    "Mission - Get Albert (Bio Lab)": MissionLocation(
        id=0x030F, mission=Mission.GET_ALBERT_BIO_LAB, room="o03", bosses=(BIFROST,), after_bosses=4, active=False
    ),
    # the scene that would close it is the one the client arms for the last trip, so it counts
    # as done at the value the return to the hub leaves
    "Mission - To Albert's Hideout": MissionLocation(
        id=0x0310,
        mission=Mission.TO_ALBERTS_HIDEOUT,
        room="p04",
        bosses=(PROMETHEUS_PANDORA,),
        after_bosses=3,
        done_at=4,
        active=False,
    ),
}
