"""The "AP" sprite set: item icons cut from the player's ROM at patch time.

sprites.install_icon_set inserts the set as ICON_SET and the icon caves draw it on pickups. Only
the three Archipelago logos in assets/ ship with the world (MIT, from the Metroid: Zero Mission
apworld); every other icon is a frame of the game's own sets (ICONS), quantised to one 15-colour
palette built from the icons themselves.

The set uses the classic OBJ layout (8x8 tiles, 4-byte entries) rather than the textured-quad
format most sets use: every room leaves that pool half free with six palettes to spare, while
the texture budget is nearly exhausted in some rooms.
"""

import struct

ICON_SET = 381  # empty in vanilla, inside an unused block of sets

FNT_HEADER_LEN = 0x14
FNT_FLAGS_4BPP = 0x8020  # 4bpp, classic layout (no 0x1000 flag)
FNT_FLAG_8BPP = 0x40
FNT_PALETTE_PTR_OFF = 0xC  # the palette pointer counts from its own field
FNT_PALETTE_LEN = 0x20  # 16 BGR555 colours
FNT_BPP_FIELD_4BPP = 8  # u16 +0x12: 8 = 4bpp (16-colour palettes)
DAT_TABLE_OFF = 0xC
ATTR_TILE_MASK = 0x3FF
ANIM_END = 0xFF
NEW_FORMAT_FLAG = 0x1000
FNT_TILE_LEN_MASK = 0x7FFFF  # the tile length keeps its low 19 bits
WCODE = {0: 8, 1: 16, 2: 32, 3: 64}

# The recipe, in animation order of the AP set:
# ("logo", gfx file), ("frame", set, frame[, palette]), ("entry", set, frame, entries, palette)
# for some entries of a frame, ("anim", set, anim, entries, palette) for an animation's first frame.
ICONS = [
    ("logo_useful", ("logo", "ap_logo_useful.gfx")),
    ("logo_progression", ("logo", "ap_logo_progression.gfx")),
    ("logo_filler", ("logo", "ap_logo.gfx")),
    ("life_up", ("frame", 450, 3)),  # Life Up, closed capsule frame
    ("sub_tank", ("frame", 450, 4)),  # Sub Tank
    ("weapon_energy_up", ("frame", 452, 0)),  # Biometal Upgrade
    ("secret_disk", ("frame", 1, 32)),  # the disk pickup
    # the forms: the symbol of the round badges of set 73, each with the animation and palette
    # the game's own badge table gives it (several badges share a drawing and differ by palette).
    ("Model A", ("anim", 73, 2, 0, 0)),
    ("Model ZX", ("anim", 73, 12, 0, 0)),
    ("Model H", ("anim", 73, 4, 0, 1)),
    ("Model F", ("anim", 73, 8, 0, 2)),
    ("Model L", ("anim", 73, 6, 0, 0)),
    ("Model P", ("anim", 73, 10, 0, 1)),
    ("Buckfire", ("anim", 73, 14, 0, 0)),
    ("Chronoforce", ("anim", 73, 16, 0, 0)),
    ("Rospark", ("anim", 73, 18, 0, 1)),
    ("Hedgeshock", ("anim", 73, 20, 0, 0)),
    ("Vulturon", ("anim", 73, 22, 0, 0)),
    ("Argoyle & Ugoyle", ("anim", 73, 24, 0, 1)),
    ("Queenbee", ("anim", 73, 26, 0, 0)),
    ("Bifrost", ("anim", 73, 28, 0, 0)),
    # the keys as the Item menu draws them: one drawing per card, recoloured by palette
    ("Red Card Key", ("frame", 479, 1, 1)),
    ("Green Card Key", ("frame", 479, 2, 1)),
    ("Init. Key", ("frame", 479, 3, 2)),
    # the chips as the Item menu lists them switched off, the way the client hands them over
    ("Absorber", ("anim", 481, 0, None, 0)),
    ("Eraser", ("anim", 481, 1, None, 0)),
    ("Featherweight", ("anim", 481, 2, None, 0)),
    ("Extender", ("anim", 481, 3, None, 0)),
    ("Ice Boots", ("anim", 481, 4, None, 0)),
    ("Wind Boots", ("anim", 481, 5, None, 0)),
    ("Frog", ("anim", 481, 6, None, 0)),
    ("Warrior Helmet", ("anim", 481, 7, None, 0)),
    ("Soccer Ball", ("anim", 481, 8, None, 0)),
    ("Magic Pumpkin", ("anim", 481, 9, None, 0)),
    ("Demon Buster", ("anim", 481, 10, None, 0)),
    ("Baby Doll", ("anim", 481, 11, None, 0)),
]
ICON_NAMES = [name for name, _ in ICONS]
# The code the pickup table holds for each icon: its animation plus one, so zero means none
ICON_CODES = {name: k + 1 for k, name in enumerate(ICON_NAMES)}

# OBJ shapes the packer may use, smallest first: ((shape, size), (w, h)).
SHAPES = [
    ((0, 0), (8, 8)),
    ((2, 0), (8, 16)),
    ((1, 0), (16, 8)),
    ((0, 1), (16, 16)),
    ((1, 2), (32, 16)),
    ((2, 2), (16, 32)),
    ((0, 2), (32, 32)),
]
DIMS = {
    (0, 0): (8, 8),
    (0, 1): (16, 16),
    (0, 2): (32, 32),
    (0, 3): (64, 64),
    (1, 0): (16, 8),
    (1, 1): (32, 8),
    (1, 2): (32, 16),
    (1, 3): (64, 32),
    (2, 0): (8, 16),
    (2, 1): (8, 32),
    (2, 2): (16, 32),
    (2, 3): (32, 64),
}

# Colours behind the palette indices of the Archipelago logos (indexed .gfx files).
LOGO_COLOURS = [
    (248, 248, 248),
    (192, 192, 200),
    (120, 120, 136),
    (40, 40, 64),
    (232, 48, 48),
    (144, 24, 64),
    (240, 136, 32),
    (248, 216, 48),
    (56, 184, 72),
    (24, 104, 56),
    (56, 88, 224),
    (128, 176, 248),
    (64, 208, 208),
    (144, 64, 200),
    (240, 128, 176),
]
LOGO_MAP = {
    0: 0,
    1: 1,
    2: 15,
    3: 6,
    4: 7,
    5: 8,
    6: 8,
    7: 10,
    8: 9,
    9: 9,
    10: 11,
    11: 11,
    12: 12,
    13: 14,
    14: 14,
    15: 14,
}
LOGO_MAP_GREY = {k: (0 if k == 0 else 1 if k == 1 else 2) for k in range(16)}


def _bgr555(raw):
    return [
        ((c & 31) * 8, ((c >> 5) & 31) * 8, ((c >> 10) & 31) * 8) for c in struct.unpack("<%dH" % (len(raw) // 2), raw)
    ]


def set_slices(container):
    """Offsets of every set of an obj_fnt.bin / obj_dat.bin container."""
    n = struct.unpack_from("<I", container, 0)[0]
    return [struct.unpack_from("<I", container, 4 + i * 4)[0] for i in range(n + 1)]


def _set_block(container, setno):
    offs = set_slices(container)
    return container[offs[setno] : offs[setno + 1]]


def _chunk(fnt_block, k):
    """(tiles, palettes as lists of RGB, bpp, new_format) of chunk k of a set."""
    tile_off, tile_len, _, flags, pal_ptr, pal_len, _ = struct.unpack_from("<IIHHIHH", fnt_block, k * FNT_HEADER_LEN)
    tile_len &= FNT_TILE_LEN_MASK
    base = k * FNT_HEADER_LEN
    if tile_off == FNT_HEADER_LEN and k == 0:  # static: palette at the very end
        tiles = fnt_block[FNT_HEADER_LEN : FNT_HEADER_LEN + tile_len]
        pal = fnt_block[len(fnt_block) - pal_len :] if pal_len else b""
    else:
        tiles = fnt_block[base + tile_off : base + tile_off + tile_len]
        pal = fnt_block[base + pal_ptr + FNT_PALETTE_PTR_OFF : base + pal_ptr + FNT_PALETTE_PTR_OFF + pal_len]
    colours = _bgr555(pal)
    pals = [colours[i : i + 16] for i in range(0, len(colours), 16)] or [[(0, 0, 0)] * 16]
    return tiles, pals, (8 if flags & FNT_FLAG_8BPP else 4), bool(flags & NEW_FORMAT_FLAG)


def _frame(dat_block, frame, new_format):
    """(chunk, [(tile, hflip, vflip, w, h, dx, dy), ...]) of a frame of a set's dat block."""
    tab = struct.unpack_from("<I", dat_block, 0)[0] + 4
    off, count, chunk = struct.unpack_from("<HBB", dat_block, tab + frame * 4)
    ents = []
    for e in range(count):
        if new_format:
            tile, attr, dx, dy = struct.unpack_from("<HHbb", dat_block, tab + off + e * 6)
            ents.append((tile, attr & 1, (attr >> 1) & 1, WCODE[(attr >> 2) & 3], WCODE[(attr >> 5) & 3], dx, dy))
        else:
            attr, dx, dy = struct.unpack_from("<Hbb", dat_block, tab + off + e * 4)
            w, h = DIMS[((attr >> 14) & 3, (attr >> 12) & 3)]
            ents.append((attr & ATTR_TILE_MASK, (attr >> 10) & 1, (attr >> 11) & 1, w, h, dx, dy))
    return chunk, ents


def _pixels(tiles, bpp, new_format, tile, w, h):
    """The w x h index bitmap of one entry: linear rows (new format) or 8x8 tiles in 1D order."""
    px = [[0] * w for _ in range(h)]
    base = tile * 32
    if new_format:
        rowb = w // 2 if bpp == 4 else w
        for y in range(h):
            for x in range(w):
                i = base + y * rowb + (x // 2 if bpp == 4 else x)
                if i < len(tiles):
                    px[y][x] = ((tiles[i] & 15) if x % 2 == 0 else (tiles[i] >> 4)) if bpp == 4 else tiles[i]
        return px
    tsz = 32 if bpp == 4 else 64
    tw = w // 8
    for t in range((w // 8) * (h // 8)):
        tx, ty = (t % tw) * 8, (t // tw) * 8
        tb = base + t * tsz
        for y in range(8):
            for x in range(8):
                i = tb + y * 4 + x // 2 if bpp == 4 else tb + y * 8 + x
                if i < len(tiles):
                    px[ty + y][tx + x] = ((tiles[i] & 15) if x % 2 == 0 else (tiles[i] >> 4)) if bpp == 4 else tiles[i]
    return px


def _draw_entry(canvas, tiles, bpp, new_format, pal, ent, ox, oy):
    tile, hflip, vflip, w, h, dx, dy = ent
    px = _pixels(tiles, bpp, new_format, tile, w, h)
    for y in range(h):
        for x in range(w):
            v = px[h - 1 - y if vflip else y][w - 1 - x if hflip else x]
            if v:
                X, Y = ox + dx + x, oy + dy + y
                if 0 <= X < len(canvas[0]) and 0 <= Y < len(canvas):
                    canvas[Y][X] = pal[v % len(pal)]


def render_frame(fnt_file, dat_file, setno, frame, palette=0, entry=None, size=96):
    """A frame of a set as the game composes it, cropped to its drawn pixels.

    `palette` picks one of the set's 16-colour palettes; `entry` draws a single entry of the
    frame. Returns (width, height, rows) with rows[y][x] = (r, g, b) or None.
    """
    fnt_block = _set_block(fnt_file, setno)
    dat_block = _set_block(dat_file, setno)
    tile_off = struct.unpack_from("<I", fnt_block, 0)[0]
    new_format = bool(struct.unpack_from("<H", fnt_block, 0xA)[0] & NEW_FORMAT_FLAG)
    chunk, ents = _frame(dat_block, frame, new_format)
    nchunks = 1 if tile_off == FNT_HEADER_LEN else tile_off // FNT_HEADER_LEN
    tiles, pals, bpp, _ = _chunk(fnt_block, min(chunk, nchunks - 1))
    pal = pals[min(palette, len(pals) - 1)]
    if entry is not None:
        ents = [ents[e] for e in (entry if isinstance(entry, tuple) else (entry,))]
    canvas = [[None] * size for _ in range(size)]
    o = size // 2
    for ent in reversed(ents):
        _draw_entry(canvas, tiles, bpp, new_format, pal, ent, o, o)
    return _crop(canvas)


def _crop(canvas):
    ys = [y for y, row in enumerate(canvas) if any(p is not None for p in row)]
    xs = [x for x in range(len(canvas[0])) if any(row[x] is not None for row in canvas)]
    if not ys:
        return 0, 0, []
    y0, y1, x0, x1 = min(ys), max(ys) + 1, min(xs), max(xs) + 1
    return x1 - x0, y1 - y0, [row[x0:x1] for row in canvas[y0:y1]]


def render_logo(gfx, grey=False):
    """Frame 0 of an Archipelago logo .gfx (16x16, 4bpp) as RGB rows."""
    m = LOGO_MAP_GREY if grey else LOGO_MAP
    rows = [[None] * 16 for _ in range(16)]
    for t in range(4):
        tx, ty = (t % 2) * 8, (t // 2) * 8
        for y in range(8):
            for x in range(4):
                b = gfx[t * 32 + y * 4 + x]
                for k, v in ((0, b & 15), (1, b >> 4)):
                    idx = m[v]
                    if idx:
                        rows[ty + y][tx + x * 2 + k] = LOGO_COLOURS[idx - 1]
    return 16, 16, rows


def first_frame(dat_file, setno, anim):
    """The first frame of an animation script of a set."""
    dat_block = _set_block(dat_file, setno)
    scripts = 4 + struct.unpack_from("<I", dat_block, 4)[0]
    off = struct.unpack_from("<H", dat_block, scripts + anim * 2)[0]
    return dat_block[scripts + off]


def render_icons(fnt_file, dat_file, logo_data):
    """(name, w, h, rows) of every icon of ICONS, before quantisation."""
    out = []
    for name, src in ICONS:
        if src[0] == "logo":
            w, h, rows = render_logo(logo_data(src[1])[:128], grey=(name == "logo_filler"))
        elif src[0] == "frame":
            w, h, rows = render_frame(fnt_file, dat_file, src[1], src[2], src[3] if len(src) > 3 else 0)
        else:
            _, setno, frame, entry, palette = src
            if src[0] == "anim":
                frame = first_frame(dat_file, setno, frame)
            w, h, rows = render_frame(fnt_file, dat_file, setno, frame, palette, entry)
        out.append((name, w, h, rows))
    return out


def build_palette(icons):
    """15 colours for every icon at once: a median cut over the drawn pixels, 8-bit per channel."""
    pixels = [p for _, _, _, rows in icons for row in rows for p in row if p is not None]
    boxes = [pixels]
    while len(boxes) < 15:
        boxes.sort(key=lambda b: -max(max(c[k] for c in b) - min(c[k] for c in b) for k in range(3)) * len(b))
        box = boxes.pop(0)
        if len(set(box)) < 2:
            boxes.append(box)
            break
        k = max(range(3), key=lambda k: max(c[k] for c in box) - min(c[k] for c in box))
        box.sort(key=lambda c: c[k])
        mid = len(box) // 2
        boxes += [box[:mid], box[mid:]]
    colours = []
    for box in boxes:
        n = len(box)
        colours.append(tuple(sum(c[k] for c in box) // n for k in range(3)))
    while len(colours) < 15:
        colours.append((0, 0, 0))
    return colours


def _quantiser(colours):
    def nearest(c):
        return 1 + min(
            range(len(colours)),
            key=lambda k: (
                2 * (c[0] - colours[k][0]) ** 2 + 4 * (c[1] - colours[k][1]) ** 2 + 3 * (c[2] - colours[k][2]) ** 2
            ),
        )

    return nearest


def _pick_shape(w, h):
    for (shape, size), (W, H) in SHAPES:
        if w <= W and h <= H:
            return shape, size, W, H
    raise ValueError("MMZXA: icon too large (%dx%d)" % (w, h))


def build_icon_set(fnt_file, dat_file, logo_data):
    """Build the AP set from the player's obj_fnt.bin / obj_dat.bin.

    `logo_data(file)` returns the bytes of a logo .gfx from assets/. Returns
    (fnt block, dat block) ready to insert as a new set, in the classic OBJ format.
    """
    icons = render_icons(fnt_file, dat_file, logo_data)
    colours = build_palette(icons)
    nearest = _quantiser(colours)
    tiles = bytearray()
    frames = []
    unit = 0
    for name, w, h, rows in icons:
        shape, size, W, H = _pick_shape(w, h)
        ox, oy = (W - w) // 2, (H - h) // 2
        canvas = [[0] * W for _ in range(H)]
        for y in range(h):
            for x in range(w):
                if rows[y][x] is not None:
                    canvas[oy + y][ox + x] = nearest(rows[y][x])
        tw, th = W // 8, H // 8
        blob = bytearray()
        for t in range(tw * th):
            tx, ty = (t % tw) * 8, (t // tw) * 8
            for y in range(8):
                for x in range(0, 8, 2):
                    blob.append(canvas[ty + y][tx + x] | (canvas[ty + y][tx + x + 1] << 4))
        units = (len(blob) + 31) // 32
        blob += bytes(units * 32 - len(blob))
        # anchored like the Secret Disk: 16x16 at (-8, -13), visual centre (0, -5)
        frames.append((unit | (size << 12) | (shape << 14), -W // 2, -5 - H // 2))
        tiles += blob
        unit += units
    tile_len = len(tiles)
    header = struct.pack(
        "<IIHHIHH",
        FNT_HEADER_LEN,
        tile_len,
        tile_len // 4,
        FNT_FLAGS_4BPP,
        tile_len + 8,
        FNT_PALETTE_LEN,
        FNT_BPP_FIELD_4BPP,
    )
    palette = b"".join(
        struct.pack("<H", (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)) for r, g, b in [(0, 0, 0)] + list(colours)
    )
    fnt_block = header + bytes(tiles) + palette
    n = len(frames)
    table = b"".join(struct.pack("<HBB", 4 * n + 4 * i, 1, 0) for i in range(n))
    table += b"".join(struct.pack("<Hbb", attr, dx, dy) for attr, dx, dy in frames)
    scripts = b"".join(struct.pack("<H", 2 * n + 4 * i) for i in range(n))
    scripts += b"".join(struct.pack("<BBBB", i, 1, 0, ANIM_END) for i in range(n))
    dat_block = struct.pack("<III", 8, 8 + len(table), 4) + table + scripts
    return fnt_block, dat_block
