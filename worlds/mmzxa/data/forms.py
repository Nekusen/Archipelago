from .model import Form

MODEL_A = Form(dna=1, owned_flag=124, form_id=8)
MODEL_ZX = Form(dna=2, owned_flag=118, form_id=2)
MODEL_H = Form(dna=3, owned_flag=119, form_id=3)
MODEL_F = Form(dna=4, owned_flag=120, form_id=4)
MODEL_L = Form(dna=5, owned_flag=121, form_id=5)
MODEL_P = Form(dna=6, owned_flag=122, form_id=6)
BUCKFIRE = Form(dna=7, owned_flag=125, form_id=9)
CHRONOFORCE = Form(dna=8, owned_flag=127, form_id=10)
ROSPARK = Form(dna=9, owned_flag=126, form_id=11)
HEDGESHOCK = Form(dna=10, owned_flag=131, form_id=12)
VULTURON = Form(dna=11, owned_flag=129, form_id=13)
ARGOYLE_UGOYLE = Form(dna=12, owned_flag=130, form_id=14)
QUEENBEE = Form(dna=13, owned_flag=128, form_id=15)
BIFROST = Form(dna=14, owned_flag=132, form_id=16)

ALL_FORMS: tuple[Form, ...] = (
    MODEL_A,
    MODEL_ZX,
    MODEL_H,
    MODEL_F,
    MODEL_L,
    MODEL_P,
    BUCKFIRE,
    CHRONOFORCE,
    ROSPARK,
    HEDGESHOCK,
    VULTURON,
    ARGOYLE_UGOYLE,
    QUEENBEE,
    BIFROST,
)

HUMAN_FORM_ID = 0
