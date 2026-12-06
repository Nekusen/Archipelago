"""LZ10, the compression of the level files, with the match search and the parse of the BLZ encoder."""

from .blz import BLZ_MIN_MATCH, cheapest_parse, longest_matches

LZ10_MAGIC = 0x10
LZ10_MIN_MATCH = BLZ_MIN_MATCH       # both formats encode references of 3 to 18 bytes
LZ10_MAX_DIST = 0x1000               # encoded distance 0xFFF + 1


def compress(data: bytes) -> bytes:
    """The LZ10 stream of `data`, padded to a whole number of words."""
    n = len(data)
    lengths, where = longest_matches(data, LZ10_MAX_DIST)
    pick = cheapest_parse(lengths)
    out = bytearray((LZ10_MAGIC, *n.to_bytes(3, "little")))
    i = 0
    while i < n:
        flag_at = len(out)
        out.append(0)
        flags = 0
        for bit in range(7, -1, -1):
            if i >= n:
                break
            ln = pick[i]
            if ln:
                disp = i - where[i] - 1
                flags |= 1 << bit
                out += bytes((((ln - LZ10_MIN_MATCH) << 4) | (disp >> 8), disp & 0xFF))
                i += ln
            else:
                out.append(data[i])
                i += 1
        out[flag_at] = flags
    out += bytes(-len(out) & 3)
    return bytes(out)