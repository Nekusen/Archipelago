FONT_FIRST = 0x20
ASCII_LAST = 0x7E
LATIN_FIRST = 0xA1
LATIN_LAST = 0xFF
SPACE = 0x00


def encode_text(text: str) -> bytes:
    """Encode text in the game's font."""
    return bytes(
        ord(ch) - FONT_FIRST if FONT_FIRST <= ord(ch) <= ASCII_LAST or LATIN_FIRST <= ord(ch) <= LATIN_LAST else SPACE
        for ch in text
    )
