@ RETRY (rom/sprites.py).
@ A pickup born while the icons were switched off, or while the client had the table's `checked`
@ bit of a location the server later released, keeps its vanilla look. The per-frame
@ animation-advance call of the disk think, of the expansion think and, for refills, inside the
@ mailbox cave (the think's own site belongs to the mailbox hook) goes through the cave: if the
@ entity does not carry the AP set yet and LOOKUP now resolves a code, it repeats the init's
@ attach and animation; it always calls the original routine, with its mask argument (r1 =
@ 0xFFFF) intact, and never downgrades an icon to the vanilla set.

        .thumb

.equ entity_attach_set,     0x020881D8  @ (ent, set)
.equ entity_set_anim,       0x02087678  @ (ent, anim)
.equ entity_anim_tick,      0x02087200  @ (ent, mask): per-frame animation advance

        .org    0x021A2760
icon_retry:
        push    {r4, r5, r6, lr}
        movs    r4, r0
        movs    r5, r1                  @ the mask of the displaced call
        ldrh    r2, [r4, #0x22]         @ attached set
        ldr     r3, lit_set
        cmp     r2, r3
        beq     tick                    @ already the AP set
        movs    r0, r4
        bl      icon_lookup
        cmp     r0, #0
        blt     tick                    @ still no code
        movs    r6, r0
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
        strb    r1, [r4, r2]            @ ent+0x2F: palette offset
        movs    r0, r4
        ldr     r1, lit_set
        ldr     r2, lit_attach_fn
        blx     r2                      @ attach the AP set
        movs    r0, r4
        movs    r1, r6
        ldr     r2, lit_anim_fn
        blx     r2                      @ animation = the code
tick:   movs    r0, r4
        movs    r1, r5
        ldr     r2, lit_tick_fn
        blx     r2                      @ the displaced call, always
        pop     {r4, r5, r6, pc}
        mov     r8, r8                  @ pad to a word
lit_set:        .word AP_SET
lit_attach_fn:  .word entity_attach_set + 1
lit_anim_fn:    .word entity_set_anim + 1
lit_tick_fn:    .word entity_anim_tick + 1

        .org    0x020711F8
@ Disk think (0x020711E4).
@ was:  bl      entity_anim_tick
        bl      icon_retry

        .org    0x0207140C
@ Life Up / Sub Tank / Weapon Energy Up think (0x020713F8).
@ was:  bl      entity_anim_tick
        bl      icon_retry

@ patch: icon_retry_chain

        .org    0x021A2542
@ Inside the mailbox cave (pickup_mailbox.s): the refill think's own site belongs to the mailbox hook.
@ was:  bl      entity_anim_tick
        bl      icon_retry
