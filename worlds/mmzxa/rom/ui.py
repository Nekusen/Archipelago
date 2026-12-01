"""Patches on the game's screens: the goal progress line of the pause menu and the notice popup."""

import struct

from . import asm_data
from .arm9 import Arm9, write_blocks
from .nds import file_bytes, replace_file
from .table import CAVES_END, FREE_GAP_END, NOTICE_SECTION_LEN, PICKUP_TABLE_ADDR, PICKUP_TABLE_END

# NOTIFY: the client's text in the game's small non-blocking popup. The cave wraps the
# gameplay handler's message tick and opens the popup when the message system is idle. Cave
# and mailbox travel as a section of their own, so every boot starts with no request pending.
NOTIFY_PATCH = asm_data.NOTIFY_HOOKS
NOTIFY_CAVES = asm_data.NOTIFY_CAVES
NOTIFY_CAVE_RAM, NOTIFY_CAVE = NOTIFY_CAVES[0]
NOTIFY_ADDR = asm_data.SYMBOLS["notify_mailbox"]  # the mailbox: u8 request, u8 state, u16 duration, text
NOTIFY_CAVE_MAX = NOTIFY_ADDR - NOTIFY_CAVE_RAM
NOTIFY_REQUEST = 1  # request byte: a notice is waiting in the mailbox
NOTIFY_DUR_OFF = 2
NOTIFY_BUF_OFF = 4
NOTIFY_BUF_MAX = NOTICE_SECTION_LEN - NOTIFY_CAVE_MAX - NOTIFY_BUF_OFF
NOTIFY_POPUP_GLYPHS = 30  # one popup line

# The help box of the STATUS tab has two lines and the messages of its Transform row use one:
# the text file is rebuilt so they carry a blank second line, and the message pointer routine
# jumps into a cave that copies the client's buffer over it while the pause menu's file is the
# one loaded (the dialogue files share the bank).
GOAL_LINE_PATCH = asm_data.GOAL_LINE_HOOKS
GOAL_LINE_CAVES = asm_data.GOAL_LINE_CAVES
GOAL_LINE_ADDR = asm_data.SYMBOLS["goal_line_buf"]  # the client's buffer: a line, the separator, a line
GOAL_LINE_GLYPHS = 30
GOAL_LINE_LINES = 2
GOAL_LINE_BUF_LEN = GOAL_LINE_LINES * GOAL_LINE_GLYPHS + GOAL_LINE_LINES - 1
PAUSE_TEXT_FILE_ID = 250  # m_sub_en.bin
GOAL_LINE_MESSAGES = (126, 127, 129)  # the one-line help texts of the Transform row
PAUSE_SIGNATURE_INDEX = 136  # "You can switch main and": the cave's signature of the file
PAUSE_SIGNATURE = bytes.fromhex("394f")  # "Yo"
PAUSE_TEXT_LINE_BREAK = 0xFC
PAUSE_TEXT_END = 0xFE
PAUSE_TEXT_HEADER_LEN = 4  # u16 bytes that follow, u16 size of the offset table


def notice_section() -> bytes:
    """The cave, then the mailbox with no request in it."""
    section = bytearray(NOTICE_SECTION_LEN)
    for ram, code in NOTIFY_CAVES:
        section[ram - NOTIFY_CAVE_RAM : ram - NOTIFY_CAVE_RAM + len(code)] = code
    return bytes(section)


def patch_notify(arm9: Arm9) -> None:
    """Show the client's notices in the game's small popup, from the per-frame message tick."""
    assert NOTIFY_CAVE_RAM == PICKUP_TABLE_END and NOTIFY_CAVE_RAM + NOTICE_SECTION_LEN == FREE_GAP_END
    assert all(NOTIFY_CAVE_RAM <= ram and ram + len(code) <= FREE_GAP_END for ram, code in NOTIFY_CAVES)
    arm9.add_section(NOTIFY_CAVE_RAM, notice_section())
    write_blocks(arm9, NOTIFY_PATCH)


def patch_goal_line(arm9: Arm9) -> None:
    """Route the message pointer routine through the cave that fills the goal line."""
    assert dict(GOAL_LINE_CAVES)[GOAL_LINE_ADDR] == bytes(GOAL_LINE_BUF_LEN)
    assert all(ram + len(code) <= PICKUP_TABLE_ADDR + CAVES_END for ram, code in GOAL_LINE_CAVES)
    write_blocks(arm9, GOAL_LINE_PATCH, GOAL_LINE_CAVES)


def parse_texts(data: bytes) -> tuple[int, list[bytes]]:
    """(size of the offset table, the messages without their end mark) of a text file."""
    total, tsize = struct.unpack_from("<HH", data, 0)
    offsets = struct.unpack_from("<%dH" % (tsize // 2), data, PAUSE_TEXT_HEADER_LEN)
    base = PAUSE_TEXT_HEADER_LEN + tsize
    texts = []
    for off in offsets:
        end = data.index(bytes([PAUSE_TEXT_END]), base + off)
        texts.append(bytes(data[base + off : end]))
    return tsize, texts


def pack_texts(tsize: int, texts: list[bytes]) -> bytes:
    """A text file from its messages; identical messages share one copy."""
    body = bytearray()
    where: dict[bytes, int] = {}
    offsets = []
    for text in texts:
        if text not in where:
            where[text] = len(body)
            body += text + bytes([PAUSE_TEXT_END])
        offsets.append(where[text])
    return struct.pack("<HH", tsize + len(body), tsize) + struct.pack("<%dH" % len(offsets), *offsets) + bytes(body)


def goal_line_installed(data: bytes) -> bool:
    """Whether the Transform row's messages already carry the reserved second line."""
    _tsize, texts = parse_texts(data)
    return all(
        len(texts[k]) == GOAL_LINE_BUF_LEN and texts[k][GOAL_LINE_GLYPHS] == PAUSE_TEXT_LINE_BREAK
        for k in GOAL_LINE_MESSAGES
    )


def pause_texts_with_goal_line(data: bytes) -> bytes:
    """m_sub_en.bin with the Transform row's messages laid out as two lines of GOAL_LINE_GLYPHS.

    The game loads the file into a buffer of the vanilla file's size, so the rebuilt file must
    not be bigger: the messages the file repeats share one copy, which more than pays for the
    three second lines.
    """
    tsize, texts = parse_texts(data)
    for k in GOAL_LINE_MESSAGES:
        if PAUSE_TEXT_LINE_BREAK in texts[k]:
            raise ValueError("MMZXA: pause menu text %d already has two lines" % k)
        if len(texts[k]) > GOAL_LINE_GLYPHS:
            raise ValueError("MMZXA: pause menu text %d is longer than a goal line" % k)
        texts[k] = texts[k].ljust(GOAL_LINE_GLYPHS, b"\x00") + bytes([PAUSE_TEXT_LINE_BREAK]) + bytes(GOAL_LINE_GLYPHS)
    if not texts[PAUSE_SIGNATURE_INDEX].startswith(PAUSE_SIGNATURE):
        raise ValueError("MMZXA: pause menu text %d is not the expected signature" % PAUSE_SIGNATURE_INDEX)
    out = pack_texts(tsize, texts)
    if len(out) > len(data):
        raise ValueError("MMZXA: the rebuilt pause menu texts do not fit the game's buffer")
    return out


def install_pause_texts(rom: bytearray) -> None:
    """Rebuild m_sub_en.bin with the goal line; a ROM patched before is left alone."""
    data = file_bytes(rom, PAUSE_TEXT_FILE_ID)
    if goal_line_installed(data):
        return
    replace_file(rom, PAUSE_TEXT_FILE_ID, pause_texts_with_goal_line(data))
