@ Pickup table: the per-seed table of pickup locations baked into the ROM (rom/table.py).
@ Every pickup that stands for a location has an entry (coords index, icon code, slot and flags)
@ under its level; two bitmaps by slot sit next to the table: `checked`, written by the client
@ when the server has the location, and `collected`, written by the game when a pickup is taken.
@ The three routines at the start of the section serve the icon caves (LOOKUP), the PICKUP_AP
@ gate and the mailbox cave, which only trampoline here.
@ A placed pickup is known by its spawn record: the room spawner allocates one per entity it
@ creates and stores the index of the entity's line in the room's coordinates table, counted
@ from 0 with the sentinel first line. Enemy drops and cut pieces have no record, so `find`
@ returns 0 for them.
@ The section starts at 0x021A2440, in the free gap between the menu overlays and the scene
@ overlays. rom/table.py lays out what follows the routines and checks the five addresses below.

        .thumb
        .global pickup_lookup
        .global pickup_gate
        .global pickup_collect
        .global PICKUP_FLAGS
        .global PICKUP_CHECKED
        .global PICKUP_COLLECTED
        .global PICKUP_INDEX
        .global PICKUP_ENTRIES

.equ LEVEL_INDEX,           0x021255A8  @ u8 level index (0..66) the room spawner indexes its tables with
.equ SPAWN_LIST_HEAD,       0x02125574  @ ptr: active spawn records [+0 next, +4 entity, +8 u16 coords index, +10 attr]
.equ PICKUP_FLAGS,          0x021A2E40  @ u8, 1 = icons off
.equ PICKUP_CHECKED,        0x021A2E44  @ u8[64] by slot, location already sent
.equ PICKUP_COLLECTED,      0x021A2E84  @ u8[64] by slot, pickup taken since boot
.equ PICKUP_INDEX,          0x021A2EC4  @ u16 start[68], first entry of each level
.equ PICKUP_ENTRIES,        0x021A2F50  @ [u8 coords index, u8 code, u16 slot | flags << 12]
.equ INDEX_LEVELS,          67
@ From the switch to the end of the section: the data rom/table.py lays out, no room for caves
@ reserved: 0x021A2E40 0x021A3C00
@ ENTRY_SLOT_BITS = 12: the slot fills the low 12 bits of the halfword, the flags the 4 above
@ (keystone relaxes every later literal load to Thumb-2 when a shift uses an .equ, so the shifts are literal).
.equ ENTRY_RESPAWNS,        1           @ flags bit 0: the pickup respawns (a refill)

        .org    0x021A2440
pickup_lookup:                          @ lookup(ent) -> r0 = animation of the AP set, or -1
        push    {r4, lr}
        bl      find
        cmp     r0, #0
        beq     l_none
        movs    r4, r0
        ldr     r0, lit_flags
        ldrb    r0, [r0]
        cmp     r0, #0
        bne     l_none                  @ icons switched off by the client
        ldrh    r0, [r4, #2]
        lsls    r0, r0, #20
        lsrs    r0, r0, #20             @ slot: the low SLOT_BITS of the halfword
        bl      checked
        cmp     r0, #0
        bne     l_none                  @ already sent: vanilla look
        ldrb    r0, [r4, #1]            @ code
        subs    r0, #1                  @ code - 1 = animation; 0 (no icon) becomes -1
        pop     {r4, pc}
l_none: movs    r0, #0
        mvns    r0, r0                  @ -1
        pop     {r4, pc}
        mov     r8, r8                  @ pad to a word
lit_flags:      .word PICKUP_FLAGS

pickup_gate:                            @ gate(ent) -> r0 = 1 if the pickup stands for a pending location
        push    {r4, lr}
        bl      find
        cmp     r0, #0
        beq     g_no
        ldrh    r0, [r0, #2]
        lsrs    r1, r0, #12             @ flags: the bits above the slot
        lsrs    r1, r1, #1
        bcc     g_yes                   @ never respawns: pending even after a collect
        lsls    r0, r0, #20
        lsrs    r0, r0, #20             @ slot
        bl      checked
        movs    r1, #1
        eors    r0, r1                  @ pending = not sent
        pop     {r4, pc}
g_yes:  movs    r0, #1
        pop     {r4, pc}
g_no:   movs    r0, #0
        pop     {r4, pc}

pickup_collect:                         @ collect(ent): set the pickup's bit in `collected`
        push    {r4, lr}
        bl      find
        cmp     r0, #0
        beq     c_done
        ldrh    r1, [r0, #2]
        lsls    r1, r1, #20
        lsrs    r1, r1, #20             @ slot
        ldr     r2, lit_collected
        lsrs    r3, r1, #3
        adds    r2, r2, r3              @ byte of the slot
        movs    r3, #7
        ands    r3, r1
        movs    r1, #1
        lsls    r1, r3                  @ bit of the slot
        ldrb    r3, [r2]
        orrs    r3, r1
        strb    r3, [r2]
c_done: pop     {r4, pc}
        mov     r8, r8                  @ pad to a word
lit_collected:  .word PICKUP_COLLECTED

find:                                   @ find(ent) -> r0 = the entry of the entity's location, or 0
        push    {r4, r5, lr}
        ldr     r1, lit_spawn_list
        ldr     r1, [r1]
f_loop: cmp     r1, #0
        beq     f_none                  @ entity has no spawn record
        ldr     r2, [r1, #4]
        cmp     r2, r0
        beq     f_found
        ldr     r1, [r1]
        b       f_loop
f_found:
        ldrh    r2, [r1, #8]            @ coords index
        ldr     r3, lit_level
        ldrb    r3, [r3]
        cmp     r3, #INDEX_LEVELS
        bhs     f_none
        ldr     r4, lit_index
        lsls    r3, r3, #1
        ldrh    r0, [r4, r3]            @ start[level]
        adds    r3, #2
        ldrh    r5, [r4, r3]            @ start[level + 1]
        ldr     r4, lit_entries
        lsls    r0, r0, #2
        adds    r0, r0, r4              @ first entry of the level
        lsls    r5, r5, #2
        adds    r5, r5, r4              @ one past its last entry
f_scan: cmp     r0, r5
        bhs     f_none
        ldrb    r3, [r0]
        cmp     r3, r2
        beq     f_ret
        adds    r0, #4
        b       f_scan
f_none: movs    r0, #0
f_ret:  pop     {r4, r5, pc}
lit_spawn_list: .word SPAWN_LIST_HEAD
lit_level:      .word LEVEL_INDEX
lit_index:      .word PICKUP_INDEX
lit_entries:    .word PICKUP_ENTRIES

checked:                                @ checked(slot) -> r0 = 1 if the location is marked as sent
        ldr     r2, lit_checked
        lsrs    r3, r0, #3
        ldrb    r2, [r2, r3]            @ byte of the slot
        movs    r3, #7
        ands    r3, r0
        lsrs    r2, r3
        movs    r0, #1
        ands    r0, r2                  @ bit of the slot
        bx      lr
        mov     r8, r8                  @ pad to a word
lit_checked:    .word PICKUP_CHECKED
