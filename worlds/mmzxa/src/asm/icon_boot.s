@ AP icon set (rom/sprites.py).
@ The AP icons are made resident like the item atlas, set 1: the resident list [0, 14, 1, 42]
@ becomes a five-entry list placed in the pickup table section (the vanilla list is followed by
@ another list, so it cannot grow in place), the pool word that points at it and the two length
@ constants change, and the boot cave replaces the VRAM upload of set 1 with that upload, the
@ static registration of the AP set with a palette of its own and its upload. The set is in the
@ classic OBJ sprite format, so it lands in the OBJ pool, where every room leaves half the units
@ and six of the fifteen palettes free.

        .thumb
        .global AP_SET

.equ AP_SET,                381         @ the AP icon set, empty in the game; icon_caves.s and icon_retry.s use it too
.equ ITEM_SET,              1           @ the item atlas: refills, 1-Up, Secret Disk
.equ GFX_MGR,               0x02122408  @ object graphics manager, screen 0
.equ FNT_BLOCK_TABLE,       0x02188D78  @ u32[set]: obj_fnt block of the set in RAM
.equ gfx_upload_set,        0x0209A898  @ (mgr, set, 0, 0, 0, 0, 1, 0): tiles and palette to VRAM
.equ gfx_register_static,   0x0209B66C  @ (mgr, fnt_block, set, 3, alloc_vram, alloc_pal)

        .org    0x021A2680
@ Data, not code: the resident set list, formerly u16[4] at 0x020FCE2C.
resident_list:
        .hword  0, 14, 1, 42, AP_SET
        .hword  0

        .org    0x020828D8
@ Literal pool of the global set loader (0x020825E0).
@ was:  .word   0x020FCE2C              @ the vanilla list
        .word   resident_list

        .org    0x02082604
@ was:  movs    r2, #4
        movs    r2, #5                  @ resident list length (obj_fnt)

        .org    0x020826D0
@ was:  movs    r2, #4
        movs    r2, #5                  @ resident list length (obj_dat)

        .org    0x020826C2
@ Global set loader: the upload of set 1.
@ was:  bl      gfx_upload_set
        bl      icon_boot

        .org    0x021A2690
icon_boot:
        push    {r4, lr}
        sub     sp, #0x10               @ four stack arguments
        movs    r4, #0
        str     r4, [sp]
        str     r4, [sp, #4]
        movs    r4, #1
        str     r4, [sp, #8]
        movs    r4, #0
        str     r4, [sp, #0xc]
        ldr     r0, lit_mgr
        movs    r1, #ITEM_SET
        movs    r2, #0
        movs    r3, #0
        bl      gfx_upload_set          @ gfx_upload_set(mgr, 1, 0, 0, 0, 0, 1, 0): the displaced call
        movs    r4, #1
        str     r4, [sp]                @ alloc_vram = 1
        str     r4, [sp, #4]            @ alloc_pal = 1: a palette of its own
        ldr     r0, lit_mgr
        ldr     r1, lit_fnt_block_ap
        ldr     r1, [r1]                @ obj_fnt block of the AP set
        ldr     r2, lit_ap_set
        movs    r3, #3
        bl      gfx_register_static     @ gfx_register_static(mgr, fnt[AP], AP, 3, 1, 1)
        movs    r4, #0
        str     r4, [sp]
        str     r4, [sp, #4]
        movs    r4, #1
        str     r4, [sp, #8]
        movs    r4, #0
        str     r4, [sp, #0xc]
        ldr     r0, lit_mgr
        ldr     r1, lit_ap_set
        movs    r2, #0
        movs    r3, #0
        bl      gfx_upload_set          @ gfx_upload_set(mgr, AP, 0, 0, 0, 0, 1, 0)
        add     sp, #0x10
        pop     {r4, pc}
lit_mgr:            .word GFX_MGR
lit_fnt_block_ap:   .word FNT_BLOCK_TABLE + AP_SET * 4
lit_ap_set:         .word AP_SET
