@ Sprite guard: set without a VRAM slot (rom/sprites.py).
@ When the set registrar rejects a set because the tile or palette budget of its pool is
@ exhausted, the set's slot entry stays at 0xFF. Eight OBJ drawers then resolve the slot record
@ to a null pointer and read a halfword from address 2: a data abort and a grey screen. It is a
@ latent bug of the game that any extra resident graphics make reachable. At each site
@ `ldrh r0, [r0, #2]; movs r3, #1` becomes a call into the cave, which performs both
@ instructions only when the record pointer is non-zero.

        .thumb

        .org    0x021A27C0
spriteguard:
        cmp     r0, #0                  @ slot record pointer
        beq     skip                    @ null: leave r0 = 0
        ldrh    r0, [r0, #2]            @ the displaced read (VRAM tile base)
skip:   movs    r3, #1                  @ the displaced constant
        bx      lr

@ The eight drawer sites.

        .org    0x02086536
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
        .org    0x02086C76
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
        .org    0x02087046
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
        .org    0x0208747A
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
        .org    0x020878F6
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
        .org    0x02087CC2
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
        .org    0x02088088
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
        .org    0x02088444
@ was:  ldrh    r0, [r0, #2] ; movs r3, #1
        bl      spriteguard
