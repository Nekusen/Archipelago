from ..doors import GREEN_CARD_KEY_FLAG, RED_CARD_KEY_FLAG, TRAIN_REPAIRED_FLAG
from ..missions import Mission
from ..model import KeyItem

KEYS: dict[str, KeyItem] = {
    "Red Card Key": KeyItem(id=0x0090, flag=RED_CARD_KEY_FLAG),
    "Green Card Key": KeyItem(id=0x0091, flag=GREEN_CARD_KEY_FLAG),
    "Init. Key": KeyItem(id=0x0092, flag=480),
    "Train Repair": KeyItem(id=0x0093, flag=TRAIN_REPAIRED_FLAG, after_mission=Mission.TRANSPORT_CONTAINER),
}
