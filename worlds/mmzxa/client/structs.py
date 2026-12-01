"""Structures of the game's RAM: read whole, changed by assigning to their fields, written back by commit()."""

from __future__ import annotations

import functools
from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

import worlds._bizhawk as bizhawk

from ..data.addresses import DOM

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

Write = tuple[int, bytes, str]


class Field:
    """A little-endian integer of `size` bytes at `offset` of its structure."""

    size = 0

    def __init__(self, offset: int, guard: bool = True) -> None:
        self.offset = offset
        self.guard = guard  # False: written without checking the bytes read before

    def __get__(self, obj: Struct | None, owner: type | None = None) -> Any:
        if obj is None:  # read from the class: the field itself, for its offset and size
            return self
        if self in obj.pending:
            return obj.pending[self]
        return self.decode(obj.raw[self.offset : self.offset + self.size])

    def __set__(self, obj: Struct, value: Any) -> None:
        self.encode(value)  # a value that does not fit fails here, where it is assigned
        obj.pending[self] = value

    def decode(self, raw: bytes) -> Any:
        return int.from_bytes(raw, "little")

    def encode(self, value: Any) -> bytes:
        return value.to_bytes(self.size, "little")


class U8(Field):
    size = 1


class U16(Field):
    size = 2


class U32(Field):
    size = 4


class Fixed(U32):
    """A coordinate in 24.8 fixed point, read and assigned in pixels."""

    def decode(self, raw: bytes) -> int:
        return super().decode(raw) >> 8

    def encode(self, value: int) -> bytes:
        return super().encode(value << 8)


class Raw(Field):
    """Bytes as they are, of a fixed length."""

    def __init__(self, offset: int, size: int, guard: bool = True) -> None:
        super().__init__(offset, guard)
        self.size = size

    def decode(self, raw: bytes) -> bytes:
        return bytes(raw)

    def encode(self, value: bytes) -> bytes:
        value = bytes(value)
        if len(value) != self.size:
            raise ValueError(f"{len(value)} bytes for a field of {self.size}")
        return value


@functools.cache
def byte_at(offset: int) -> U8:
    """The one field of the byte at an offset, so several bits of a byte compose into one write."""
    return U8(offset)


class Struct:
    """One copy of a structure: where it is, the bytes read from it and the changes not yet written."""

    SIZE = 0
    BASES: tuple[int, ...] = ()  # where it lives: the live copy first, then its checkpoint copy
    _OWN = ("base", "raw", "pending")

    def __init__(self, base: int, raw: bytes) -> None:
        self.base = base
        self.raw = raw
        self.pending: dict[Field, Any] = {}

    def __setattr__(self, name: str, value: Any) -> None:
        # a misspelled field would become a plain attribute and nothing would ever be written
        if name not in self._OWN and not isinstance(getattr(type(self), name, None), Field):
            raise AttributeError(f"{type(self).__name__} has no field {name!r}")
        super().__setattr__(name, value)

    @classmethod
    def requests(cls) -> list[tuple[type[Struct], int]]:
        """What load() takes to read every copy of this structure."""
        return [(cls, base) for base in cls.BASES]

    def get(self, field: Field) -> Any:
        """A field that is not declared as an attribute: a byte found by a number of the game."""
        return field.__get__(self)

    def put(self, field: Field, value: Any) -> None:
        field.__set__(self, value)

    def guard_of(self, field: Field) -> Write:
        """The guard that holds while a field still has the bytes read for it."""
        return self.base + field.offset, self.raw[field.offset : field.offset + field.size], DOM

    def changes(self) -> Iterator[tuple[Write, Write | None]]:
        """(write, guard or None) of every assigned field whose bytes really change."""
        for field, value in self.pending.items():
            guard = self.guard_of(field)
            new = field.encode(value)
            if new != guard[1]:
                yield (guard[0], new, DOM), (guard if field.guard else None)


async def load(ctx: BizHawkClientContext, *specs: tuple[type[Struct], int]) -> list[Any]:
    """Several structures in one read, so they all show the same instant of the game."""
    raws = await bizhawk.read(ctx.bizhawk_ctx, [(base, cls.SIZE, DOM) for cls, base in specs])
    return [cls(base, raw) for (cls, base), raw in zip(specs, raws, strict=True)]


async def commit(
    ctx: BizHawkClientContext, guards: list[Write], *structs: Struct, extra: list[Write] | tuple[Write, ...] = ()
) -> bool:
    """Write what was assigned in one guarded batch: all of it lands or none does.

    Each changed field is guarded on the bytes read for it, so a value the game moved in
    between is never overwritten. `extra` are writes built by hand; they go first.
    """
    writes = list(extra)
    all_guards = list(guards)
    for struct in structs:
        for write, guard in struct.changes():
            writes.append(write)
            if guard is not None:
                all_guards.append(guard)
        struct.pending.clear()
    if not writes:
        return True
    return await bizhawk.guarded_write(ctx.bizhawk_ctx, writes, all_guards)
