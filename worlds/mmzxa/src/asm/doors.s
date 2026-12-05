@ Doors that shut on a scene only while a boss is alive (rom/doors.py).
@ Two save flags, 911 (bit 7 of the byte at 0x021212E1) and 912 (bit 0 of 0x021212E2), mean
@ "scene in progress": scene scripts set them with their intros and clear them with their
@ victories, and a few room handlers set them by code when the player steps into a boss
@ room. Every door and shutter whose role lacks bit 2 is shut while 911 is set, and every one
@ whose role lacks bit 3 while 912 is set; nothing else in the game reads either flag.
@ Rooms are entered in any order here, so a player who lands in a boss room from the opposite side
@ might need to be able to walk back out.
@ The nine reads of the two flags in the door code (the shutter's shut state and the contact
@ callbacks of shutters, front doors and side doors) call a cave instead, which returns the
@ byte at 0x021212E0 (bit 7 flag 903, bit 0 flag 896: nothing in the game uses them and only
@ the boss rush of Ouroboros 2 sets them, bossrush.s) merged with the flag's own byte while
@ the boss list is not empty, so the masks after each call stay as they are. The cave returns
@ the byte in r2 and in r1, the register the shutter's open-state check reads, and keeps the
@ others: the role sits in r0 at every call. The functions it is called from save lr.

        .thumb

.equ    SAVE_FLAGS_D0,      0x021212D0      @ +0x10 flags 896..903, +0x11 904..911, +0x12 912..919
.equ    BOSS_LIST,          0x02177428      @ list head: points at itself when no boss is alive

        .org    0x02068490
@ shutter: back to its open state unless 911
@ was:  ldr     r0, [pc, #0x18] ; ldrb    r1, [r0, #0x11]
        bl      door_lock_911

        .org    0x02068D10
@ shutter contact: 911
@ was:  ldr     r1, [pc, #0xec] ; ldrb    r2, [r1, #0x11]
        bl      door_lock_911

        .org    0x02068D26
@ shutter contact: 912
@ was:  ldr     r1, [pc, #0xd8] ; ldrb    r2, [r1, #0x12]
        bl      door_lock_912

        .org    0x0206997C
@ front door, arrival state: 911
@ was:  ldr     r1, [pc, #0x2d8] ; ldrb    r2, [r1, #0x11]
        bl      door_lock_911

        .org    0x02069992
@ front door, arrival state: 912
@ was:  ldr     r1, [pc, #0x2c4] ; ldrb    r2, [r1, #0x12]
        bl      door_lock_912

        .org    0x02069CF6
@ front door, idle state: 911
@ was:  ldr     r1, [pc, #0x300] ; ldrb    r2, [r1, #0x11]
        bl      door_lock_911

        .org    0x02069D0C
@ front door, idle state: 912
@ was:  ldr     r1, [pc, #0x2e8] ; ldrb    r2, [r1, #0x12]
        bl      door_lock_912

        .org    0x0206A330
@ side door contact: 911
@ was:  ldr     r1, [pc, #0x120] ; ldrb    r2, [r1, #0x11]
        bl      door_lock_911

        .org    0x0206A348
@ side door contact: 912
@ was:  ldr     r1, [pc, #0x108] ; ldrb    r2, [r1, #0x12]
        bl      door_lock_912

        .org    0x021A3C90
@ in the free room of the notice section, after the notice cave (notify.s)
door_lock_911:
        movs    r1, #0x11
        b       door_lock
door_lock_912:
        movs    r1, #0x12
door_lock:
        push    {r3}
        ldr     r2, lit_boss_list
        ldr     r3, [r2]
        cmp     r3, r2
        ldr     r2, lit_save_flags
        beq     no_boss
        ldrb    r3, [r2, r1]            @ 911 or 912: the scene seals the room while a boss is alive
        b       merge
no_boss:
        movs    r3, #0
merge:
        ldrb    r2, [r2, #0x10]         @ 903 or 896: the boss rush
        orrs    r2, r3
        adds    r1, r2, #0
        pop     {r3}
        bx      lr
        mov     r8, r8                  @ the literals go on a word boundary
lit_boss_list:  .word BOSS_LIST
lit_save_flags: .word SAVE_FLAGS_D0
