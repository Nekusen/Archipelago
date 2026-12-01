@ Doors that never shut on a scene (rom/doors.py).
@ Two save flags, 911 (bit 7 of the byte at 0x021212E1) and 912 (bit 0 of 0x021212E2), mean
@ "scene in progress": scene scripts set them with their intros and clear them with their
@ victories, and a few room handlers set them by code when the player steps into a boss
@ room. Every door and shutter whose role lacks bit 2 is shut while 911 is set, and every one
@ whose role lacks bit 3 while 912 is set; nothing else in the game reads either flag.
@ Rooms are entered in any order here, so a player who lands in a boss room before being
@ equipped for its boss must be able to walk back out. The nine reads of the two flags in the
@ door code (the shutter's shut state and the contact callbacks of shutters, front doors and
@ side doors) read the byte at 0x021212E0 instead: bit 7 is flag 903 and bit 0 flag 896, which
@ nothing in the game uses and only the boss rush of Ouroboros 2 sets (bossrush.s), so the
@ masks after each read stay as they are.

        .thumb

        .org    0x02068492
@ was:  ldrb    r1, [r0, #0x11]         @ shutter: back to its open state unless 911
        ldrb    r1, [r0, #0x10]

        .org    0x02068D12
@ was:  ldrb    r2, [r1, #0x11]         @ shutter contact: 911
        ldrb    r2, [r1, #0x10]

        .org    0x02068D28
@ was:  ldrb    r2, [r1, #0x12]         @ shutter contact: 912
        ldrb    r2, [r1, #0x10]

        .org    0x0206997E
@ was:  ldrb    r2, [r1, #0x11]         @ front door, arrival state: 911
        ldrb    r2, [r1, #0x10]

        .org    0x02069994
@ was:  ldrb    r2, [r1, #0x12]         @ front door, arrival state: 912
        ldrb    r2, [r1, #0x10]

        .org    0x02069CF8
@ was:  ldrb    r2, [r1, #0x11]         @ front door, idle state: 911
        ldrb    r2, [r1, #0x10]

        .org    0x02069D0E
@ was:  ldrb    r2, [r1, #0x12]         @ front door, idle state: 912
        ldrb    r2, [r1, #0x10]

        .org    0x0206A332
@ was:  ldrb    r2, [r1, #0x11]         @ side door contact: 911
        ldrb    r2, [r1, #0x10]

        .org    0x0206A34A
@ was:  ldrb    r2, [r1, #0x12]         @ side door contact: 912
        ldrb    r2, [r1, #0x10]
