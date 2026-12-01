@ Icon caves (rom/sprites.py).
@ LOOKUP returns the icon code of a pickup entity, or -1: the search itself lives in the pickup
@ table section (pickup_table.s), so LOOKUP only jumps there. ATTACH replaces the graphics-attach
@ call of the three pickup inits: with a code it attaches the AP set and clears the entity's
@ "dynamic set" and "foreign palette" bits and its palette offset. ANIM replaces the following
@ animation call: an entity carrying the AP set uses the LOOKUP code.

        .thumb
        .global icon_lookup

.equ entity_attach_set,     0x020881D8  @ (ent, set): stores the set in u16 ent+0x22
.equ entity_set_anim,       0x02087678  @ (ent, anim)

@ patch: item_icons

        .org    0x021A26F0
icon_lookup:                            @ lookup(ent) -> r0 = icon code, or -1
        ldr     r3, lit_lookup
        bx      r3                      @ the pickup table's lookup returns to our caller
lit_lookup:     .word pickup_lookup + 1

icon_attach:                            @ attach(ent, set): replaces `bl entity_attach_set`
        push    {r4, r5, lr}
        movs    r4, r0
        movs    r5, r1
        bl      icon_lookup
        cmp     r0, #0
        blt     attach_call             @ no code: vanilla set
        ldrb    r1, [r4, #0xb]
        movs    r2, #8
        bics    r1, r2                  @ ent+0xB bit 3: dynamic set
        strb    r1, [r4, #0xb]
        ldrb    r1, [r4, #0xc]
        movs    r2, #1
        bics    r1, r2                  @ ent+0xC bit 0: palette of another set
        strb    r1, [r4, #0xc]
        movs    r1, #0
        movs    r2, #0x2f
        strb    r1, [r4, r2]            @ ent+0x2F: palette offset (quest items use it)
        ldr     r5, lit_attach_set
attach_call:
        movs    r0, r4
        movs    r1, r5
        ldr     r2, lit_attach_fn
        blx     r2
        pop     {r4, r5, pc}
lit_attach_set: .word AP_SET
lit_attach_fn:  .word entity_attach_set + 1

icon_anim:                              @ anim(ent, anim): replaces `bl entity_set_anim`
        push    {r4, r5, lr}
        movs    r4, r0
        movs    r5, r1
        ldrh    r2, [r0, #0x22]         @ attached set
        ldr     r3, lit_anim_set
        cmp     r2, r3
        bne     anim_call               @ not the AP set: vanilla animation
        bl      icon_lookup
        cmp     r0, #0
        blt     anim_call
        movs    r5, r0                  @ the code is the animation
anim_call:
        movs    r0, r4
        movs    r1, r5
        ldr     r2, lit_anim_fn
        blx     r2
        pop     {r4, r5, pc}
        mov     r8, r8                  @ pad to a word
lit_anim_set:   .word AP_SET
lit_anim_fn:    .word entity_set_anim + 1

        .org    0x02071316
@ Disk init (0x020712D4), set 1.
@ was:  bl      entity_attach_set
        bl      icon_attach

        .org    0x020716F0
@ Life Up / Sub Tank / Weapon Energy Up init (0x0207154C).
@ was:  bl      entity_attach_set
        bl      icon_attach

        .org    0x02070D3A
@ Refill and quest item init (0x02070B80).
@ was:  bl      entity_attach_set
        bl      icon_attach

        .org    0x0207131E
@ Disk init (animation 8).
@ was:  bl      entity_set_anim
        bl      icon_anim

        .org    0x020716F8
@ Life Up / Sub Tank / Weapon Energy Up init.
@ was:  bl      entity_set_anim
        bl      icon_anim

        .org    0x02070D48
@ Refill and quest item init.
@ was:  bl      entity_set_anim
        bl      icon_anim
