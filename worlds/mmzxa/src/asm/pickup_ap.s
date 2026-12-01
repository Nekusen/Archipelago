@ PICKUP_AP: pickups replaced by AP items (rom/pickups.py).
@ The gate routine says whether an entity stands for a pending multiworld location; the answer
@ comes from the pickup table section (pickup_table.s), so the gate only jumps there. Five hooks
@ make such a pickup only chime, skipping its vanilla effect, popup or disk label:
@   refill  - the effect switch of the refill think (health, weapon energy, E-Crystals, 1-Up and
@             the quest items of roles 0x10-0x1C, which share the switch) is skipped for the
@             handler's epilogue, so the entity still vanishes as collected;
@   disk    - the call that creates the "M-04" label and chimes is diverted; the disk's flag is
@             written before the call by the think itself, so the detection stays; the label
@             routine is also the disk's state 2 handler, which is why the entity is moved to its
@             release state 4 here instead of only dropping the call;
@   lifeup, weup, subtank - the jingle + popup sequence of each expansion becomes a call that
@             only chimes for AP pickups; the grant routine before it is kept (the apworld's
@             upgrades.s turns the Sub Tank grant into a "collected" nibble).
@ The cave lives in the pickup table section and asks its `gate` (pickup_table.s).

        .thumb

.equ ITEM_HANDLER_TABLES,   0x020F4CDC  @ u32[subkind] -> u32[state] handler tables of the ITEM kind (entity +9 = subkind)
.equ play_sfx,              0x0207B870  @ (id)
.equ show_pickup_msg,       0x020898E0  @ (id, frames)
.equ disk_label_spawn,      0x020711B0  @ (ent): "M-04" label + chime; also the disk's state 2 handler
.equ refill_think_epilogue, 0x0207073A  @ the refill think after the effect switch: clears bits, hit record, state 3
.equ SFX_DISK_CHIME,        0x21
.equ SFX_EXPANSION,         0x2B        @ Life Up and Weapon Energy Up jingle
.equ SFX_SUB_TANK,          0x1F
.equ MSG_LIFE_UP,           0x400       @ "You got a Life Up!"
.equ MSG_SUB_TANK,          0x401
.equ MSG_WEAPON_UP,         0x402
.equ MSG_FRAMES,            0x3C

        .org    0x021A25B0
@ Seven routines, each with its own literal pool when it needs one.

gate:                                   @ gate(ent) -> r0 = 1 if a pending AP location
        ldr     r3, lit_gate
        bx      r3                      @ the pickup table's gate returns to our caller
lit_gate:       .word pickup_gate + 1

tail:                                   @ shared ending: chime and return
        movs    r0, #SFX_DISK_CHIME
        bl      play_sfx
        pop     {r4, pc}

refill:                                 @ from the refill think, r5 = entity
        push    {lr}
        movs    r0, r5
        bl      gate
        cmp     r0, #0
        beq     refill_vanilla
        movs    r0, #SFX_DISK_CHIME
        bl      play_sfx
        pop     {r0}                    @ drop the return address
        ldr     r0, lit_refill_epilogue
        bx      r0                      @ skip the effect switch
refill_vanilla:
        pop     {r1}
        ldrb    r0, [r5, #0x14]         @ the displaced instructions: role, then the caller's cmp
        cmp     r0, #0
        bx      r1                      @ return with the flags intact
lit_refill_epilogue: .word refill_think_epilogue + 1

disk:                                   @ from the disk think, r0 = r4 = entity
        push    {r4, lr}
        movs    r4, r0
        bl      gate
        cmp     r0, #0
        bne     disk_ap
        movs    r0, r4
        bl      disk_label_spawn        @ vanilla: label + chime
        pop     {r4, pc}
disk_ap:
        movs    r0, #4
        str     r0, [r4, #0x10]         @ entity state = 4 (release), as the label routine does
        ldrb    r0, [r4, #9]            @ entity subkind
        lsls    r1, r0, #2
        ldr     r0, lit_item_handlers
        ldr     r1, [r0, r1]            @ handler table of the subkind
        ldr     r0, [r4, #0x10]
        lsls    r0, r0, #2
        ldr     r0, [r1, r0]
        str     r0, [r4, #0x18]         @ entity handler = table[state]
        b       tail
        mov     r8, r8                  @ pad to a word
lit_item_handlers:   .word ITEM_HANDLER_TABLES

lifeup:                                 @ from the Life Up branch, r0 = r4 = entity
        push    {r4, lr}
        movs    r4, r0
        bl      gate
        cmp     r0, #0
        bne     tail                    @ AP: chime only
        movs    r0, #SFX_EXPANSION      @ vanilla: jingle and popup (the displaced code)
        bl      play_sfx
        ldr     r0, lit_msg_life_up
        movs    r1, #MSG_FRAMES
        bl      show_pickup_msg
        pop     {r4, pc}
lit_msg_life_up:     .word MSG_LIFE_UP

weup:                                   @ from the Weapon Energy Up branch, r0 = r4 = entity
        push    {r4, lr}
        movs    r4, r0
        bl      gate
        cmp     r0, #0
        bne     tail                    @ AP: chime only
        movs    r0, #SFX_EXPANSION      @ vanilla: jingle and popup (the displaced code)
        bl      play_sfx
        ldr     r0, lit_msg_weapon_up
        movs    r1, #MSG_FRAMES
        bl      show_pickup_msg
        pop     {r4, pc}
lit_msg_weapon_up:   .word MSG_WEAPON_UP

subtank:                                @ from the Sub Tank branch, r0 = r4 = entity
        push    {r4, lr}
        movs    r4, r0
        bl      gate
        cmp     r0, #0
        bne     tail                    @ AP: chime only
        movs    r0, #SFX_SUB_TANK       @ vanilla: jingle and popup (the displaced code)
        bl      play_sfx
        ldr     r0, lit_msg_sub_tank
        movs    r1, #MSG_FRAMES
        bl      show_pickup_msg
        pop     {r4, pc}
lit_msg_sub_tank:    .word MSG_SUB_TANK

        .org    0x0207065E
@ Refill think (0x02070604), r5 = entity; the switch on the role starts here.
@ was:  ldrb    r0, [r5, #0x14] ; cmp r0, #0
        bl      refill

        .org    0x02071242
@ Disk think (0x020711E4), r0 = r4 = entity, after the disk's flag is set and its state is 2.
@ was:  bl      disk_label_spawn
        bl      disk

        .org    0x02071436
@ Life Up branch of the expansion think (0x020713F8), r4 = entity, after the Life Up is granted.
@ was:  movs    r0, #SFX_EXPANSION ; bl play_sfx
@ was:  ldr     r0, [pc, #0xf4]         @ =MSG_LIFE_UP
@ was:  movs    r1, #MSG_FRAMES ; bl show_pickup_msg
        adds    r0, r4, #0
        bl      lifeup
        mov     r8, r8
        mov     r8, r8
        mov     r8, r8
        mov     r8, r8

        .org    0x0207145C
@ Weapon Energy Up branch of the expansion think, r4 = entity, after the upgrade is granted.
@ was:  movs    r0, #SFX_EXPANSION ; bl play_sfx
@ was:  ldr     r0, [pc, #0xd8]         @ =MSG_WEAPON_UP
@ was:  movs    r1, #MSG_FRAMES ; bl show_pickup_msg
        adds    r0, r4, #0
        bl      weup
        mov     r8, r8
        mov     r8, r8
        mov     r8, r8
        mov     r8, r8

        .org    0x02071476
@ Sub Tank branch of the expansion think, r4 = entity, after the tank is granted (upgrades.s
@ patches the `subs r1, #8` at 0x02071470 just before).
@ was:  movs    r0, #SFX_SUB_TANK ; bl play_sfx
@ was:  ldr     r0, [pc, #0xc0]         @ =MSG_SUB_TANK
@ was:  movs    r1, #MSG_FRAMES ; bl show_pickup_msg
        adds    r0, r4, #0
        bl      subtank
        mov     r8, r8
        mov     r8, r8
        mov     r8, r8
        mov     r8, r8
