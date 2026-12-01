@ Upgrades as items (rom/upgrades.py).
@ Life Ups: the pickup's grant routine sets the slot's "collected" bit and then raises the
@ maximum HP by four; the raise is dropped and the client sets the maximum from the items received.
@ Sub Tanks: the byte of owned tanks (low nibble, one bit per tank) doubled as the record of the
@ four pickups collected, so granting a tank erased a location. The pickup calls the "add tank"
@ routine with slot + 4, which sets bit 4 + slot, and the spawn gate of the pickup builds its
@ mask from bit 4. The gate keeps its `type - 8`: Weapon Energy Ups (types 4-7) go through the
@ same test with a shift out of range, an empty mask.
@ Weapon Energy Ups: the capacity routine at 0x02018698 counts bits 2-5 of the byte five past
@ its literal, the four "collected" flags. The literal points at the client state instead. No cave.

        .thumb
        .global WEAPON_ENERGY_UPS

.equ    WEAPON_ENERGY_UPS,  0x02121342  @ the byte of the client state that holds the upgrades granted

@ patch: life_ups

        .org    0x0201F0BE
@ was:  bl      0x0201F108              @ lifeup_add: max HP += 4 (r1 = 4)
        mov     r8, r8
        mov     r8, r8

@ patch: sub_tanks

        .org    0x02071470
@ was:  subs    r1, #8                  @ pickup: slot = type - 8
        subs    r1, #4

        .org    0x020716A2
@ was:  movs    r2, #1                  @ spawn gate: mask = 1 << slot
        movs    r2, #0x10

@ patch: weapon_energy_ups

        .org    0x020186DC
@ was:  .word   0x021212B0              @ the byte five past it holds flags 554-557
        .word   WEAPON_ENERGY_UPS - 5
