@ Story gates (rom/story.py).
@ The lift of Bio Lab 3 to the Undersea Volcano (0x0206D718) answers UP by looking first at
@ mission 16: once it is closed (0xFF) the lift only talks. Then it looks at the flag the
@ Init. Key item sets (480) and rides. The randomizer closes the mission on its own terms and
@ wants the area open as long as the key is owned, so the first test falls through.
@ The handler of Hunter's Camp 1 (overlay 81) fires the scene that offers the trip to the
@ Ouroboros when the player stands in its rectangle with mission 16 at 4. The scene now waits
@ for a value the story never writes there; the client writes it once the goal requirement of
@ the slot is met.
@ The car of Train 1 (overlay 77) carries the player across to Train 2 once mission 6 is done.
@ Its readiness test now reads the flag the client sets when the Train Repair item is owned.
@ The handler of Legion HQ 1 (overlay 97), at load with mission 7 at 1 and the player outside
@ Siarnaq's intro rectangle, takes the state that waits for the player at the entrance of the
@ hall to play the arrival scene; Siarnaq's arena stays empty until then, which strands a
@ player who walked in from Legion HQ 2. The compare that picks that state becomes a call to a
@ cave that also wants the player on the entrance side of the room (x < 1536).
@ The handler of Highway 3 (overlay 107) arms its vehicle mid-boss whenever the room loads with
@ flag 230 clear, and the intro takes the walkway away under the player; coming in from Highway 4
@ the trigger is met from the far side, on the low road under it, and the player falls. The
@ compare that arms it becomes a call to a cave that rests the handler instead when the room
@ loaded beyond the walkway (x > 3584).

        .thumb
        .global OUROBOROS_SCENE_VALUE

.equ    OUROBOROS_SCENE_VALUE, 0x40     @ what the client writes into mission 16 to offer the trip
.equ    LEVEL_CONTEXT,      0x0210BA4C  @ +8 the player

@ patch: lift

        .org    0x0206D768
@ was:  bne     0x0206D774              @ mission 16 still open: look at the flags
        b       0x0206D774

@ patch: ouroboros_scene

        .org    0x021BE23E
@ overlay: 81
@ was:  cmp     r2, #4                  @ mission 16 as the return to the camp leaves it
        cmp     r2, #OUROBOROS_SCENE_VALUE

@ patch: train_car

        .org    0x021BE8B8
@ overlay: 77
@ The car's readiness test: returns 0 while the train cannot leave.
@ was:  ldr     r1, [pc, #0x20]         @ the mission bytes
@ was:  ldrb    r1, [r1, #0x14]         @ mission 6
@ was:  cmp     r1, #0xff
@ was:  beq     0x021BE8C4
@ was:  movs    r0, #0 ; bx lr
        ldr     r1, [pc, #0x24]         @ the flag bitfield, the next word of the routine's pool
        ldrb    r1, [r1, #0x19]         @ flag 202, the train repaired: byte 25
        lsls    r1, r1, #29             @ its bit 2 into the sign
        bmi     0x021BE8C4
        movs    r0, #0
        bx      lr

@ patch: legion_arrival

        .org    0x021BD83A
@ overlay: 97
@ Legion HQ 1 handler, state 0 (r0 = mission 7)
@ was:  cmp     r0, #1
@ was:  bne     0x021BD844              @ idle
        bl      legion_arrival

        .org    0x021A2D40
@ r0 = mission 7; returns to "state 0x10" (the arrival scene) or jumps to the handler's idle branch
legion_arrival:
        cmp     r0, #1
        bne     idle
        ldr     r1, =LEVEL_CONTEXT
        ldr     r1, [r1, #8]
        ldr     r1, [r1, #0x60]         @ x << 8
        ldr     r2, =0x00060000         @ 1536 px: the entrance side of the room
        cmp     r1, r2
        bge     idle
        bx      lr
idle:   ldr     r1, =0x021BD845         @ movs r0, #1 ; strb r0, [r4, #0xb] (Thumb)
        bx      r1
        mov     r8, r8
        .pool

@ patch: highway_vehicle

        .org    0x021BD906
@ overlay: 107
@ Highway 3 handler, state 0 (r1 = flag 230, r4 = handler, r5 = player)
@ was:  cmp     r1, #0
@ was:  beq     0x021BD9B0              @ armed
        bl      highway_vehicle

        .org    0x021A2D70
@ flag 230 set: back to the quest branch; clear: state 2 (the trigger) on the near side, 7 (rest) beyond
highway_vehicle:
        cmp     r1, #0
        bne     quest
        ldr     r0, [r5, #0x60]         @ x << 8
        ldr     r2, =0x000E0000         @ 3584 px: the walkway the vehicle takes away
        cmp     r0, r2
        ble     armed
        movs    r0, #7
        strb    r0, [r4, #0xb]
        ldr     r1, =0x021BDCEF         @ the handler's exit (Thumb)
        bx      r1
armed:  movs    r0, #0                  @ the state the game adds 2 to
        ldr     r1, =0x021BD9B1         @ adds r0, #2 ; strb r0, [r4, #0xb] (Thumb)
        bx      r1
quest:  bx      lr
        .pool

        @ patch: train_sets

        .org    0x020FCFC0
@ The table of sprite set lists by level, entry 8: Train 3.
@ was:  .word   0x021BEA40              @ the vanilla list, in the room's overlay
        .word   train_3_sets

        .org    0x021BF9F4
@ overlay: 79
@ Data, not code: after the door's template, the vanilla list of Train 3 and set 139. An entry is
@ the set, the set it is filed under, a group, a variant (0xFF any), the VRAM registration (0:
@ blocks in RAM only, the doors draw through a shared slot) and a zero.
train_3_sets:
        .hword  5, 5
        .byte   0, 0, 3, 0
        .hword  30, 30
        .byte   0, 0, 3, 0
        .hword  31, 31
        .byte   0, 0, 2, 0
        .hword  34, 34
        .byte   0, 0, 2, 0
        .hword  26, 26
        .byte   0, 0, 3, 0
        .hword  46, 46
        .byte   0, 0, 3, 0
        .hword  53, 53
        .byte   0, 0, 3, 0
        .hword  97, 97
        .byte   0, 0, 2, 0
        .hword  108, 108
        .byte   0, 0xFF, 0, 0
        .hword  109, 109
        .byte   0, 0xFF, 0, 0
        .hword  126, 126
        .byte   0, 0xFF, 2, 0
        .hword  127, 127
        .byte   0, 0xFF, 2, 0
        .hword  128, 128
        .byte   0, 0xFF, 2, 0
        .hword  129, 129
        .byte   0, 0xFF, 2, 0
        .hword  131, 131
        .byte   0, 0xFF, 3, 0
        .hword  169, 169
        .byte   0, 0xFF, 2, 0
        .hword  89, 89
        .byte   0, 0xFF, 0, 0
        .hword  266, 266
        .byte   0, 0xFF, 0, 0
        .hword  269, 269
        .byte   0, 0xFF, 0, 0
        .hword  167, 167
        .byte   0, 0xFF, 2, 0
        .hword  139, 139                @ the locked side door
        .byte   0, 0xFF, 0, 0
        .hword  0xFFFF, 0xFFFF          @ the end mark
        .byte   0xFF, 0xFF, 0, 0

