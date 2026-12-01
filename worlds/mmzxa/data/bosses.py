from .model import Boss

BUCKFIRE = Boss(defeated_flag=206)
ROSPARK = Boss(defeated_flag=223)
CHRONOFORCE = Boss(defeated_flag=224)
QUEENBEE = Boss(defeated_flag=225)
VULTURON = Boss(defeated_flag=226)
ARGOYLE_UGOYLE = Boss(defeated_flag=227)
HEDGESHOCK = Boss(defeated_flag=228)
BIFROST = Boss(defeated_flag=229)
SPIDRILL_NEO = Boss(defeated_flag=232)
PROMETHEUS_PANDORA = Boss(defeated_flag=234)
AEOLUS = Boss(defeated_flag=240)
THETIS = Boss(defeated_flag=241)
ATLAS = Boss(defeated_flag=242)
SIARNAQ = Boss(defeated_flag=243)
VENT_AILE = Boss(defeated_flag=244)
ALBERT = Boss(defeated_flag=18)

ALL_BOSSES: tuple[Boss, ...] = (
    BUCKFIRE,
    ROSPARK,
    CHRONOFORCE,
    QUEENBEE,
    VULTURON,
    ARGOYLE_UGOYLE,
    HEDGESHOCK,
    BIFROST,
    SPIDRILL_NEO,
    PROMETHEUS_PANDORA,
    AEOLUS,
    THETIS,
    ATLAS,
    SIARNAQ,
    VENT_AILE,
    ALBERT,
)
