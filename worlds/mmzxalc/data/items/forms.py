from ..forms import (
    ARGOYLE_UGOYLE,
    BIFROST,
    BUCKFIRE,
    CHRONOFORCE,
    HEDGESHOCK,
    MODEL_A,
    MODEL_F,
    MODEL_H,
    MODEL_L,
    MODEL_P,
    MODEL_ZX,
    QUEENBEE,
    ROSPARK,
    VULTURON,
)
from ..model import ASHE, GREY, FormItem, HumanFormItem

FORMS: dict[str, FormItem] = {
    "Model A": FormItem(id=0x0001, form=MODEL_A),
    "Model ZX": FormItem(id=0x0002, form=MODEL_ZX),
    "Model H": FormItem(id=0x0003, form=MODEL_H),
    "Model F": FormItem(id=0x0004, form=MODEL_F),
    "Model L": FormItem(id=0x0005, form=MODEL_L),
    "Model P": FormItem(id=0x0006, form=MODEL_P),
    "Buckfire": FormItem(id=0x0007, form=BUCKFIRE),
    "Chronoforce": FormItem(id=0x0008, form=CHRONOFORCE),
    "Rospark": FormItem(id=0x0009, form=ROSPARK),
    "Hedgeshock": FormItem(id=0x000A, form=HEDGESHOCK),
    "Vulturon": FormItem(id=0x000B, form=VULTURON),
    "Argoyle & Ugoyle": FormItem(id=0x000C, form=ARGOYLE_UGOYLE),
    "Queenbee": FormItem(id=0x000D, form=QUEENBEE),
    "Bifrost": FormItem(id=0x000E, form=BIFROST),
}

HUMAN_FORMS: dict[str, HumanFormItem] = {
    "Model Re": HumanFormItem(id=0x0010, character=GREY),
    "Model Hu": HumanFormItem(id=0x0011, character=ASHE),
}
