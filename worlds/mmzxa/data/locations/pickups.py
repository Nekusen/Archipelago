from ..model import PICKUP_1UP, PICKUP_CRYSTAL, PICKUP_ENERGY, PICKUP_WEAPON, PickupLocation

PICKUPS: dict[str, PickupLocation] = {
    "Mysterious Lab 1: Energy Capsule L": PickupLocation(
        id=0x113C, category=PICKUP_ENERGY, room="a01", pos=(4968, 552), index=60, active=False
    ),
    "Mysterious Lab 1: Energy Capsule XL": PickupLocation(
        id=0x1120, category=PICKUP_ENERGY, room="a01", pos=(3199, 248), index=32, active=False
    ),
    "Mysterious Lab 3: 1-Up": PickupLocation(id=0x1324, category=PICKUP_1UP, room="a03", pos=(3512, 616), index=36),
    "Mysterious Lab 3: E-Crystal L": PickupLocation(
        id=0x130F, category=PICKUP_CRYSTAL, room="a03", pos=(2504, 936), index=15
    ),
    "Mysterious Lab 3: E-Crystal L (2)": PickupLocation(
        id=0x1310, category=PICKUP_CRYSTAL, room="a03", pos=(2520, 936), index=16
    ),
    "Mysterious Lab 3: E-Crystal L (3)": PickupLocation(
        id=0x1362, category=PICKUP_CRYSTAL, room="a03", pos=(9664, 360), index=98
    ),
    "Mysterious Lab 3: E-Crystal L (4)": PickupLocation(
        id=0x1363, category=PICKUP_CRYSTAL, room="a03", pos=(9680, 360), index=99
    ),
    "Mysterious Lab 3: E-Crystal L (5)": PickupLocation(
        id=0x1364, category=PICKUP_CRYSTAL, room="a03", pos=(9696, 360), index=100
    ),
    "Mysterious Lab 3: Energy Capsule L": PickupLocation(
        id=0x1367, category=PICKUP_ENERGY, room="a03", pos=(10328, 936), index=103
    ),
    "Mysterious Lab 3: Weapon Energy L": PickupLocation(
        id=0x132A, category=PICKUP_WEAPON, room="a03", pos=(3704, 312), index=42
    ),
    "Raider Pursuit: Energy Capsule L": PickupLocation(
        id=0x151E, category=PICKUP_ENERGY, room="b01", pos=(3722, 792), index=30, active=False
    ),
    "Raider Pursuit: Energy Capsule XL": PickupLocation(
        id=0x150C, category=PICKUP_ENERGY, room="b01", pos=(2033, 360), index=12, active=False
    ),
    "Train 1: Energy Capsule L": PickupLocation(id=0x1607, category=PICKUP_ENERGY, room="c01", pos=(976, 872), index=7),
    "Train 1: Weapon Energy L": PickupLocation(id=0x1608, category=PICKUP_WEAPON, room="c01", pos=(992, 872), index=8),
    "Train 2: Energy Capsule L": PickupLocation(id=0x1702, category=PICKUP_ENERGY, room="c02", pos=(384, 712), index=2),
    "Hunter's Camp 1: Weapon Energy L": PickupLocation(
        id=0x1A0A, category=PICKUP_WEAPON, room="d01", pos=(1352, 744), index=10
    ),
    "Hunter's Camp 3: E-Crystal L": PickupLocation(
        id=0x1C11, category=PICKUP_CRYSTAL, room="d03", pos=(1671, 456), index=17
    ),
    "Arctic Ice Floe 1: E-Crystal L": PickupLocation(
        id=0x1E06, category=PICKUP_CRYSTAL, room="e01", pos=(592, 872), index=6
    ),
    "Arctic Ice Floe 1: E-Crystal L (2)": PickupLocation(
        id=0x1E07, category=PICKUP_CRYSTAL, room="e01", pos=(608, 872), index=7
    ),
    "Arctic Ice Floe 2: Energy Capsule L": PickupLocation(
        id=0x1F07, category=PICKUP_ENERGY, room="e02", pos=(1064, 648), index=7
    ),
    "Arctic Ice Floe 2: Energy Capsule L (2)": PickupLocation(
        id=0x1F27, category=PICKUP_ENERGY, room="e02", pos=(3088, 745), index=39
    ),
    "Arctic Ice Floe 3: Energy Capsule L": PickupLocation(
        id=0x2013, category=PICKUP_ENERGY, room="e03", pos=(1296, 549), index=19
    ),
    "Arctic Ice Floe 3: Weapon Energy L": PickupLocation(
        id=0x2006, category=PICKUP_WEAPON, room="e03", pos=(616, 1496), index=6
    ),
    "Arctic Ice Floe 3: Weapon Energy L (2)": PickupLocation(
        id=0x2007, category=PICKUP_WEAPON, room="e03", pos=(616, 1880), index=7
    ),
    "Arctic Ice Floe 3: Weapon Energy L (3)": PickupLocation(
        id=0x2008, category=PICKUP_WEAPON, room="e03", pos=(616, 2264), index=8
    ),
    "Arctic Ice Floe 3: Weapon Energy L (4)": PickupLocation(
        id=0x2016, category=PICKUP_WEAPON, room="e03", pos=(1384, 1672), index=22
    ),
    "Arctic Ice Floe 3: Weapon Energy L (5)": PickupLocation(
        id=0x2017, category=PICKUP_WEAPON, room="e03", pos=(1384, 2072), index=23
    ),
    "Arctic Ice Floe 3: Weapon Energy L (6)": PickupLocation(
        id=0x2018, category=PICKUP_WEAPON, room="e03", pos=(1384, 2456), index=24
    ),
    "Tower of Verdure 1: E-Crystal L": PickupLocation(
        id=0x2211, category=PICKUP_CRYSTAL, room="f01", pos=(1304, 1320), index=17
    ),
    "Tower of Verdure 1: E-Crystal L (2)": PickupLocation(
        id=0x2216, category=PICKUP_CRYSTAL, room="f01", pos=(1480, 1400), index=22
    ),
    "Tower of Verdure 1: E-Crystal L (3)": PickupLocation(
        id=0x222B, category=PICKUP_CRYSTAL, room="f01", pos=(1848, 1576), index=43
    ),
    "Tower of Verdure 1: E-Crystal L (4)": PickupLocation(
        id=0x222E, category=PICKUP_CRYSTAL, room="f01", pos=(1864, 1576), index=46
    ),
    "Tower of Verdure 1: Energy Capsule L": PickupLocation(
        id=0x222C, category=PICKUP_ENERGY, room="f01", pos=(1858, 1752), index=44
    ),
    "Tower of Verdure 1: Energy Capsule XL": PickupLocation(
        id=0x2222, category=PICKUP_ENERGY, room="f01", pos=(1746, 309), index=34
    ),
    "Tower of Verdure 1: Energy Capsule XL (2)": PickupLocation(
        id=0x222A, category=PICKUP_ENERGY, room="f01", pos=(1826, 1240), index=42
    ),
    "Tower of Verdure 1: Weapon Energy L": PickupLocation(
        id=0x2213, category=PICKUP_WEAPON, room="f01", pos=(1384, 1576), index=19
    ),
    "Tower of Verdure 1: Weapon Energy L (2)": PickupLocation(
        id=0x2219, category=PICKUP_WEAPON, room="f01", pos=(1496, 984), index=25
    ),
    "Tower of Verdure 1: Weapon Energy L (3)": PickupLocation(
        id=0x222D, category=PICKUP_WEAPON, room="f01", pos=(1864, 1400), index=45
    ),
    "Tower of Verdure 3: E-Crystal L": PickupLocation(
        id=0x2407, category=PICKUP_CRYSTAL, room="f03", pos=(282, 520), index=7
    ),
    "Tower of Verdure 3: E-Crystal L (2)": PickupLocation(
        id=0x241A, category=PICKUP_CRYSTAL, room="f03", pos=(648, 1480), index=26
    ),
    "Tower of Verdure 3: Energy Capsule L": PickupLocation(
        id=0x2415, category=PICKUP_ENERGY, room="f03", pos=(520, 1896), index=21
    ),
    "Tower of Verdure 3: Energy Capsule L (2)": PickupLocation(
        id=0x2437, category=PICKUP_ENERGY, room="f03", pos=(1112, 2248), index=55
    ),
    "Tower of Verdure 3: Weapon Energy L": PickupLocation(
        id=0x2439, category=PICKUP_WEAPON, room="f03", pos=(1128, 2248), index=57
    ),
    "Tower of Verdure 4: Weapon Energy L": PickupLocation(
        id=0x2504, category=PICKUP_WEAPON, room="f04", pos=(1160, 552), index=4
    ),
    "Oil Field 1: 1-Up": PickupLocation(id=0x2632, category=PICKUP_1UP, room="g01", pos=(3560, 728), index=50),
    "Oil Field 1: 1-Up (2)": PickupLocation(id=0x2637, category=PICKUP_1UP, room="g01", pos=(3968, 472), index=55),
    "Oil Field 1: Energy Capsule L": PickupLocation(
        id=0x2630, category=PICKUP_ENERGY, room="g01", pos=(3488, 744), index=48
    ),
    "Oil Field 1: Weapon Energy L": PickupLocation(
        id=0x260F, category=PICKUP_WEAPON, room="g01", pos=(1560, 312), index=15
    ),
    "Oil Field 1: Weapon Energy L (2)": PickupLocation(
        id=0x262A, category=PICKUP_WEAPON, room="g01", pos=(2616, 600), index=42
    ),
    "Oil Field 2: 1-Up": PickupLocation(id=0x271D, category=PICKUP_1UP, room="g02", pos=(1864, 936), index=29),
    "Oil Field 2: 1-Up (2)": PickupLocation(id=0x2728, category=PICKUP_1UP, room="g02", pos=(2688, 648), index=40),
    "Oil Field 2: E-Crystal L": PickupLocation(
        id=0x2721, category=PICKUP_CRYSTAL, room="g02", pos=(2264, 872), index=33
    ),
    "Oil Field 2: E-Crystal L (2)": PickupLocation(
        id=0x2722, category=PICKUP_CRYSTAL, room="g02", pos=(2280, 872), index=34
    ),
    "Oil Field 2: E-Crystal L (3)": PickupLocation(
        id=0x273D, category=PICKUP_CRYSTAL, room="g02", pos=(4024, 760), index=61
    ),
    "Oil Field 2: Energy Capsule L": PickupLocation(
        id=0x273A, category=PICKUP_ENERGY, room="g02", pos=(3976, 760), index=58
    ),
    "Oil Field 2: Weapon Energy L": PickupLocation(
        id=0x273B, category=PICKUP_WEAPON, room="g02", pos=(4000, 760), index=59
    ),
    "Legion HQ 1: E-Crystal L": PickupLocation(
        id=0x2A27, category=PICKUP_CRYSTAL, room="h01", pos=(2792, 1880), index=39
    ),
    "Legion HQ 1: Energy Capsule L": PickupLocation(
        id=0x2A15, category=PICKUP_ENERGY, room="h01", pos=(2328, 920), index=21
    ),
    "Legion HQ 1: Energy Capsule L (2)": PickupLocation(
        id=0x2A26, category=PICKUP_ENERGY, room="h01", pos=(2792, 1080), index=38
    ),
    "Legion HQ 2: 1-Up": PickupLocation(id=0x2B7E, category=PICKUP_1UP, room="h02", pos=(9761, 904), index=126),
    "Legion HQ 2: E-Crystal L": PickupLocation(
        id=0x2B39, category=PICKUP_CRYSTAL, room="h02", pos=(4472, 872), index=57
    ),
    "Legion HQ 2: E-Crystal L (2)": PickupLocation(
        id=0x2B3A, category=PICKUP_CRYSTAL, room="h02", pos=(4488, 872), index=58
    ),
    "Legion HQ 2: E-Crystal L (3)": PickupLocation(
        id=0x2B3D, category=PICKUP_CRYSTAL, room="h02", pos=(4748, 680), index=61
    ),
    "Legion HQ 2: E-Crystal L (4)": PickupLocation(
        id=0x2B3F, category=PICKUP_CRYSTAL, room="h02", pos=(4764, 680), index=63
    ),
    "Legion HQ 2: E-Crystal L (5)": PickupLocation(
        id=0x2B5A, category=PICKUP_CRYSTAL, room="h02", pos=(7372, 648), index=90
    ),
    "Legion HQ 2: E-Crystal L (6)": PickupLocation(
        id=0x2B7B, category=PICKUP_CRYSTAL, room="h02", pos=(9672, 904), index=123
    ),
    "Legion HQ 2: E-Crystal L (7)": PickupLocation(
        id=0x2B80, category=PICKUP_CRYSTAL, room="h02", pos=(9848, 904), index=128
    ),
    "Legion HQ 2: E-Crystal L (8)": PickupLocation(
        id=0x2B87, category=PICKUP_CRYSTAL, room="h02", pos=(11672, 344), index=135
    ),
    "Legion HQ 2: E-Crystal L (9)": PickupLocation(
        id=0x2B88, category=PICKUP_CRYSTAL, room="h02", pos=(11688, 344), index=136
    ),
    "Legion HQ 2: E-Crystal L (10)": PickupLocation(
        id=0x2B89, category=PICKUP_CRYSTAL, room="h02", pos=(11704, 344), index=137
    ),
    "Legion HQ 2: Energy Capsule L": PickupLocation(
        id=0x2B45, category=PICKUP_ENERGY, room="h02", pos=(5091, 904), index=69
    ),
    "Legion HQ 2: Energy Capsule XL": PickupLocation(
        id=0x2B74, category=PICKUP_ENERGY, room="h02", pos=(8888, 328), index=116
    ),
    "Legion HQ 2: Energy Capsule XL (2)": PickupLocation(
        id=0x2B8D, category=PICKUP_ENERGY, room="h02", pos=(11752, 344), index=141
    ),
    "Legion HQ 2: Weapon Energy L": PickupLocation(
        id=0x2B73, category=PICKUP_WEAPON, room="h02", pos=(8872, 328), index=115
    ),
    "Legion HQ 2: Weapon Energy L (2)": PickupLocation(
        id=0x2B8B, category=PICKUP_WEAPON, room="h02", pos=(11720, 344), index=139
    ),
    "Legion HQ 2: Weapon Energy L (3)": PickupLocation(
        id=0x2B8C, category=PICKUP_WEAPON, room="h02", pos=(11736, 344), index=140
    ),
    "Control Center 3: Energy Capsule L": PickupLocation(
        id=0x3026, category=PICKUP_ENERGY, room="i03", pos=(472, 2648), index=38
    ),
    "Control Center 3: Energy Capsule XL": PickupLocation(
        id=0x3028, category=PICKUP_ENERGY, room="i03", pos=(480, 696), index=40
    ),
    "Highway 1: E-Crystal L": PickupLocation(id=0x3215, category=PICKUP_CRYSTAL, room="j01", pos=(1864, 680), index=21),
    "Highway 1: E-Crystal L (2)": PickupLocation(
        id=0x3216, category=PICKUP_CRYSTAL, room="j01", pos=(1896, 680), index=22
    ),
    "Floating Ruins 1: Weapon Energy L": PickupLocation(
        id=0x3607, category=PICKUP_WEAPON, room="k01", pos=(1288, 712), index=7
    ),
    "Floating Ruins 1: Weapon Energy L (2)": PickupLocation(
        id=0x3611, category=PICKUP_WEAPON, room="k01", pos=(2160, 888), index=17
    ),
    "Floating Ruins 1: Weapon Energy L (3)": PickupLocation(
        id=0x3614, category=PICKUP_WEAPON, room="k01", pos=(2416, 888), index=20
    ),
    "Floating Ruins 1: Weapon Energy L (4)": PickupLocation(
        id=0x361F, category=PICKUP_WEAPON, room="k01", pos=(2896, 888), index=31
    ),
    "Floating Ruins 2: 1-Up": PickupLocation(id=0x370C, category=PICKUP_1UP, room="k02", pos=(992, 808), index=12),
    "Floating Ruins 2: 1-Up (2)": PickupLocation(id=0x3717, category=PICKUP_1UP, room="k02", pos=(1824, 856), index=23),
    "Floating Ruins 2: E-Crystal L": PickupLocation(
        id=0x3707, category=PICKUP_CRYSTAL, room="k02", pos=(792, 472), index=7
    ),
    "Floating Ruins 2: E-Crystal L (2)": PickupLocation(
        id=0x3709, category=PICKUP_CRYSTAL, room="k02", pos=(808, 472), index=9
    ),
    "Floating Ruins 2: Energy Capsule L": PickupLocation(
        id=0x370E, category=PICKUP_ENERGY, room="k02", pos=(1312, 472), index=14
    ),
    "Floating Ruins 2: Weapon Energy L": PickupLocation(
        id=0x3716, category=PICKUP_WEAPON, room="k02", pos=(1824, 472), index=22
    ),
    "Floating Ruins 3: 1-Up": PickupLocation(id=0x3818, category=PICKUP_1UP, room="k03", pos=(2024, 840), index=24),
    "Scrapyard 1: 1-Up": PickupLocation(id=0x3A03, category=PICKUP_1UP, room="l01", pos=(352, 1080), index=3),
    "Scrapyard 1: Weapon Energy L": PickupLocation(
        id=0x3A1C, category=PICKUP_WEAPON, room="l01", pos=(1560, 1064), index=28
    ),
    "Scrapyard 2: 1-Up": PickupLocation(id=0x3B5D, category=PICKUP_1UP, room="l02", pos=(2224, 2264), index=93),
    "Scrapyard 2: E-Crystal L": PickupLocation(
        id=0x3B5E, category=PICKUP_CRYSTAL, room="l02", pos=(2256, 312), index=94
    ),
    "Scrapyard 2: Energy Capsule L": PickupLocation(
        id=0x3B4C, category=PICKUP_ENERGY, room="l02", pos=(1832, 3672), index=76
    ),
    "Scrapyard 2: Weapon Energy L": PickupLocation(
        id=0x3B52, category=PICKUP_WEAPON, room="l02", pos=(2008, 3672), index=82
    ),
    "Scrapyard 3: E-Crystal L": PickupLocation(
        id=0x3C21, category=PICKUP_CRYSTAL, room="l03", pos=(992, 1560), index=33
    ),
    "Scrapyard 3: E-Crystal L (2)": PickupLocation(
        id=0x3C40, category=PICKUP_CRYSTAL, room="l03", pos=(1648, 664), index=64
    ),
    "Scrapyard 3: Energy Capsule L": PickupLocation(
        id=0x3C34, category=PICKUP_ENERGY, room="l03", pos=(1440, 3224), index=52
    ),
    "Scrapyard 3: Energy Capsule XL": PickupLocation(
        id=0x3C2C, category=PICKUP_ENERGY, room="l03", pos=(1208, 1752), index=44
    ),
    "Quarry 1: E-Crystal L": PickupLocation(id=0x3E18, category=PICKUP_CRYSTAL, room="m01", pos=(2392, 648), index=24),
    "Quarry 1: E-Crystal L (2)": PickupLocation(
        id=0x3E21, category=PICKUP_CRYSTAL, room="m01", pos=(2552, 248), index=33
    ),
    "Quarry 1: E-Crystal L (3)": PickupLocation(
        id=0x3E22, category=PICKUP_CRYSTAL, room="m01", pos=(2600, 248), index=34
    ),
    "Quarry 1: E-Crystal L (4)": PickupLocation(
        id=0x3E25, category=PICKUP_CRYSTAL, room="m01", pos=(2744, 536), index=37
    ),
    "Quarry 1: Energy Capsule L": PickupLocation(
        id=0x3E14, category=PICKUP_ENERGY, room="m01", pos=(2328, 744), index=20
    ),
    "Quarry 3: E-Crystal L": PickupLocation(id=0x401A, category=PICKUP_CRYSTAL, room="m03", pos=(1240, 696), index=26),
    "Quarry 3: E-Crystal L (2)": PickupLocation(
        id=0x401B, category=PICKUP_CRYSTAL, room="m03", pos=(1240, 1128), index=27
    ),
    "Quarry 3: E-Crystal L (3)": PickupLocation(
        id=0x401D, category=PICKUP_CRYSTAL, room="m03", pos=(1256, 696), index=29
    ),
    "Quarry 3: E-Crystal L (4)": PickupLocation(
        id=0x401E, category=PICKUP_CRYSTAL, room="m03", pos=(1256, 1128), index=30
    ),
    "Quarry 3: Energy Capsule L": PickupLocation(
        id=0x4013, category=PICKUP_ENERGY, room="m03", pos=(1048, 856), index=19
    ),
    "Quarry 3: Weapon Energy L": PickupLocation(
        id=0x400C, category=PICKUP_WEAPON, room="m03", pos=(792, 1096), index=12
    ),
    "Quarry 3: Weapon Energy L (2)": PickupLocation(
        id=0x4019, category=PICKUP_WEAPON, room="m03", pos=(1240, 536), index=25
    ),
    "Quarry 3: Weapon Energy L (3)": PickupLocation(
        id=0x4027, category=PICKUP_WEAPON, room="m03", pos=(2872, 1400), index=39
    ),
    "Quarry 3: Weapon Energy L (4)": PickupLocation(
        id=0x4028, category=PICKUP_WEAPON, room="m03", pos=(2888, 1400), index=40
    ),
    "Waterfall Ruins 2: 1-Up": PickupLocation(id=0x4319, category=PICKUP_1UP, room="n02", pos=(1152, 632), index=25),
    "Waterfall Ruins 2: Weapon Energy L": PickupLocation(
        id=0x4315, category=PICKUP_WEAPON, room="n02", pos=(1008, 1448), index=21
    ),
    "Waterfall Ruins 3: 1-Up": PickupLocation(id=0x4404, category=PICKUP_1UP, room="n03", pos=(384, 1432), index=4),
    "Waterfall Ruins 3: E-Crystal L": PickupLocation(
        id=0x444D, category=PICKUP_CRYSTAL, room="n03", pos=(2208, 664), index=77
    ),
    "Waterfall Ruins 3: E-Crystal L (2)": PickupLocation(
        id=0x444E, category=PICKUP_CRYSTAL, room="n03", pos=(2240, 664), index=78
    ),
    "Waterfall Ruins 3: Weapon Energy L": PickupLocation(
        id=0x4426, category=PICKUP_WEAPON, room="n03", pos=(568, 1960), index=38
    ),
    "Waterfall Ruins 3: Weapon Energy L (2)": PickupLocation(
        id=0x4473, category=PICKUP_WEAPON, room="n03", pos=(4176, 808), index=115
    ),
    "Waterfall Ruins 3: Weapon Energy L (3)": PickupLocation(
        id=0x449A, category=PICKUP_WEAPON, room="n03", pos=(4736, 504), index=154
    ),
    "Waterfall Ruins 3: Weapon Energy L (4)": PickupLocation(
        id=0x449C, category=PICKUP_WEAPON, room="n03", pos=(4800, 664), index=156
    ),
    "Bio Lab 1: E-Crystal L": PickupLocation(id=0x4621, category=PICKUP_CRYSTAL, room="o01", pos=(4376, 424), index=33),
    "Bio Lab 1: E-Crystal L (2)": PickupLocation(
        id=0x4622, category=PICKUP_CRYSTAL, room="o01", pos=(4392, 424), index=34
    ),
    "Bio Lab 1: Energy Capsule L": PickupLocation(
        id=0x4631, category=PICKUP_ENERGY, room="o01", pos=(6232, 392), index=49
    ),
    "Bio Lab 2: 1-Up": PickupLocation(id=0x474E, category=PICKUP_1UP, room="o02", pos=(6000, 472), index=78),
    "Bio Lab 2: Energy Capsule L": PickupLocation(
        id=0x4751, category=PICKUP_ENERGY, room="o02", pos=(6142, 520), index=81
    ),
    "Bio Lab 2: Energy Capsule XL": PickupLocation(
        id=0x473E, category=PICKUP_ENERGY, room="o02", pos=(4814, 552), index=62
    ),
    "Bio Lab 2: Weapon Energy L": PickupLocation(
        id=0x470D, category=PICKUP_WEAPON, room="o02", pos=(1920, 632), index=13
    ),
    "Bio Lab 2: Weapon Energy L (2)": PickupLocation(
        id=0x4717, category=PICKUP_WEAPON, room="o02", pos=(2238, 552), index=23
    ),
    "Bio Lab 2: Weapon Energy L (3)": PickupLocation(
        id=0x471A, category=PICKUP_WEAPON, room="o02", pos=(2432, 504), index=26
    ),
    "Bio Lab 2: Weapon Energy L (4)": PickupLocation(
        id=0x4726, category=PICKUP_WEAPON, room="o02", pos=(3183, 520), index=38
    ),
    "Bio Lab 2: Weapon Energy L (5)": PickupLocation(
        id=0x472A, category=PICKUP_WEAPON, room="o02", pos=(3328, 472), index=42
    ),
    "Bio Lab 2: Weapon Energy L (6)": PickupLocation(
        id=0x4757, category=PICKUP_WEAPON, room="o02", pos=(6418, 520), index=87
    ),
    "Bio Lab 4: E-Crystal L": PickupLocation(id=0x490E, category=PICKUP_CRYSTAL, room="o04", pos=(728, 920), index=14),
    "Bio Lab 4: E-Crystal L (2)": PickupLocation(
        id=0x4910, category=PICKUP_CRYSTAL, room="o04", pos=(824, 1272), index=16
    ),
    "Bio Lab 4: E-Crystal L (3)": PickupLocation(
        id=0x4914, category=PICKUP_CRYSTAL, room="o04", pos=(984, 1704), index=20
    ),
    "Bio Lab 4: Energy Capsule L": PickupLocation(
        id=0x490C, category=PICKUP_ENERGY, room="o04", pos=(504, 1272), index=12
    ),
    "Bio Lab 4: Weapon Energy L": PickupLocation(
        id=0x4913, category=PICKUP_WEAPON, room="o04", pos=(984, 920), index=19
    ),
    "Bio Lab 4: Weapon Energy L (2)": PickupLocation(
        id=0x4915, category=PICKUP_WEAPON, room="o04", pos=(1000, 1704), index=21
    ),
    "Undersea Volcano 1: 1-Up": PickupLocation(id=0x4A07, category=PICKUP_1UP, room="p01", pos=(1136, 488), index=7),
    "Undersea Volcano 1: E-Crystal L": PickupLocation(
        id=0x4A2C, category=PICKUP_CRYSTAL, room="p01", pos=(6056, 728), index=44
    ),
    "Undersea Volcano 1: E-Crystal L (2)": PickupLocation(
        id=0x4A2D, category=PICKUP_CRYSTAL, room="p01", pos=(6072, 728), index=45
    ),
    "Undersea Volcano 1: Energy Capsule L": PickupLocation(
        id=0x4A28, category=PICKUP_ENERGY, room="p01", pos=(5400, 664), index=40
    ),
    "Undersea Volcano 1: Weapon Energy L": PickupLocation(
        id=0x4A2B, category=PICKUP_WEAPON, room="p01", pos=(6040, 728), index=43
    ),
    "Undersea Volcano 3: 1-Up": PickupLocation(id=0x4C3D, category=PICKUP_1UP, room="p03", pos=(3040, 1864), index=61),
    "Undersea Volcano 3: E-Crystal L": PickupLocation(
        id=0x4C3C, category=PICKUP_CRYSTAL, room="p03", pos=(3032, 1448), index=60
    ),
    "Undersea Volcano 3: Energy Capsule L": PickupLocation(
        id=0x4C3E, category=PICKUP_ENERGY, room="p03", pos=(3044, 1560), index=62
    ),
    "Undersea Volcano 3: Energy Capsule XL": PickupLocation(
        id=0x4C27, category=PICKUP_ENERGY, room="p03", pos=(2248, 3240), index=39
    ),
    "Undersea Volcano 3: Weapon Energy L": PickupLocation(
        id=0x4C20, category=PICKUP_WEAPON, room="p03", pos=(1736, 3208), index=32
    ),
    "Undersea Volcano 3: Weapon Energy L (2)": PickupLocation(
        id=0x4C21, category=PICKUP_WEAPON, room="p03", pos=(1763, 504), index=33
    ),
    "Undersea Volcano 3: Weapon Energy L (3)": PickupLocation(
        id=0x4C30, category=PICKUP_WEAPON, room="p03", pos=(2872, 2888), index=48
    ),
    "Undersea Volcano 3: Weapon Energy L (4)": PickupLocation(
        id=0x4C3F, category=PICKUP_WEAPON, room="p03", pos=(3048, 1448), index=63
    ),
    "Ouroboros 1: 1-Up": PickupLocation(id=0x4E1C, category=PICKUP_1UP, room="q01", pos=(4688, 552), index=28),
    "Ouroboros 1: Energy Capsule L": PickupLocation(
        id=0x4E15, category=PICKUP_ENERGY, room="q01", pos=(3630, 584), index=21
    ),
    "Ouroboros 1: Energy Capsule L (2)": PickupLocation(
        id=0x4E22, category=PICKUP_ENERGY, room="q01", pos=(5368, 728), index=34
    ),
    "Ouroboros 1: Energy Capsule XL": PickupLocation(
        id=0x4E19, category=PICKUP_ENERGY, room="q01", pos=(4432, 520), index=25
    ),
    "Ouroboros 1: Energy Capsule XL (2)": PickupLocation(
        id=0x4E29, category=PICKUP_ENERGY, room="q01", pos=(6104, 536), index=41
    ),
    "Ouroboros 1: Weapon Energy L": PickupLocation(
        id=0x4E18, category=PICKUP_WEAPON, room="q01", pos=(4360, 728), index=24
    ),
    "Ouroboros 1: Weapon Energy L (2)": PickupLocation(
        id=0x4E20, category=PICKUP_WEAPON, room="q01", pos=(5256, 728), index=32
    ),
    "Ouroboros 1: Weapon Energy L (3)": PickupLocation(
        id=0x4E27, category=PICKUP_WEAPON, room="q01", pos=(6072, 536), index=39
    ),
    "Ouroboros 1: Weapon Energy L (4)": PickupLocation(
        id=0x4E28, category=PICKUP_WEAPON, room="q01", pos=(6088, 536), index=40
    ),
    "Ouroboros 3: 1-Up": PickupLocation(id=0x5097, category=PICKUP_1UP, room="q03", pos=(3824, 536), index=151),
    "Ouroboros 3: Energy Capsule L": PickupLocation(
        id=0x502A, category=PICKUP_ENERGY, room="q03", pos=(1616, 504), index=42
    ),
    "Ouroboros 3: Energy Capsule L (2)": PickupLocation(
        id=0x508E, category=PICKUP_ENERGY, room="q03", pos=(3632, 728), index=142
    ),
    "Ouroboros 3: Energy Capsule L (3)": PickupLocation(
        id=0x50CF, category=PICKUP_ENERGY, room="q03", pos=(5072, 696), index=207
    ),
    "Ouroboros 3: Weapon Energy L": PickupLocation(
        id=0x5043, category=PICKUP_WEAPON, room="q03", pos=(2065, 696), index=67
    ),
    "Ouroboros 3: Weapon Energy L (2)": PickupLocation(
        id=0x5045, category=PICKUP_WEAPON, room="q03", pos=(2095, 472), index=69
    ),
    "Ouroboros 3: Weapon Energy L (3)": PickupLocation(
        id=0x5050, category=PICKUP_WEAPON, room="q03", pos=(2257, 472), index=80
    ),
    "Ouroboros 3: Weapon Energy L (4)": PickupLocation(
        id=0x50AA, category=PICKUP_WEAPON, room="q03", pos=(4239, 504), index=170
    ),
}
