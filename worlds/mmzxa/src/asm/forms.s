@ Transformation grid without Model A, and talking as any form (rom/forms.py).
@ The touch screen offers the grid only to a player who owns Model A (flag 124, bit 4 of the
@ byte at 0x0212127F): the handler of the grid button ignores the touch and the button sprite is
@ not drawn. The grid itself lists exactly the forms owned, so both tests go.
@ Starting an interaction with UP (NPC, warp point) turns the player into Model A unless the
@ form is the human one or Model A: the routine tests `form == 0`, then `form == 8`, and forces
@ the transformation otherwise. The first test becomes a call to a cave that answers 8 for the
@ forms allowed to talk as they are, so the second test lets them through; the others keep
@ their own id and the transformation.
@ Losing a life: the respawn handler reads the player's form, and unless the game is in its
@ Mega Man a mode or the form is the human one, replaces it with Model A before storing it in
@ the checkpoint the reload restores the player from. That replacement goes, so the player
@ comes back as the form it died as.

        .thumb

        .global INTERACT_FORMS_MASK     @ rom/forms.py reads it
.equ    INTERACT_FORMS_MASK, 0x1FB7D    @ one bit per form id: every form but Chronoforce (10)

@ patch: form_grid

        .org    0x0208D3F0
@ was:  beq     0x0208D4E4              @ touch handler: no Model A, ignore the touch
        mov     r8, r8

        .org    0x0208E356
@ was:  bne     0x0208E364              @ button sprite: drawn only with Model A
        b       0x0208E364

@ patch: interact_any_form

        .org    0x02016FC2
@ was:  cmp     r0, #0                  @ the human form talks as it is; `cmp r0, #8 ; beq` follows
@ was:  beq     0x02016FDA
        bl      interact_gate

        .org    0x021A27E0
interact_gate:                          @ gate(form) -> 8 if the form may talk as it is, else form
        push    {r1, r2}
        movs    r1, #1
        lsls    r1, r0
        ldr     r2, [pc, #12]           @ lit_mask (keystone relaxes a label here to ldr.w)
        tst     r1, r2
        beq     keep
        movs    r0, #8
keep:
        pop     {r1, r2}
        bx      lr
        mov     r8, r8                  @ pad to a word
lit_mask:       .word INTERACT_FORMS_MASK

@ patch: respawn_form

        .org    0x02006588
@ Respawn handler (0x020064EC); r4 = the player's form, stored into the checkpoint below.
@ was:  movs    r4, #8                  @ any form but the human one comes back as Model A
        mov     r8, r8
