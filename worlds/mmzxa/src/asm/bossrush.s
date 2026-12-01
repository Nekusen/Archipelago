@ The boss rush of Ouroboros 2 (rom/bossrush.py), overlay 134.
@ Four rooms in a row: the entrance, room A, a corridor and room B, each of the two rooms with
@ four capsules that lead to a rematch. The handler keeps the player in with the two flags that
@ also mean "scene in progress" (911, 912), which the door code no longer reads (doors.s). The
@ handler now writes the two flags the doors do read, 903 and 896: same bits, one byte lower.

        .thumb
@ overlay: 134

@ patch: rush_lock

        .org    0x021BD4C4
@ state 0, room A with its four down: 903 on, 896 off (out through the right door)
@ was:  ldrb    r2, [r1, #0x11] ; movs r0, #0x80 ; orrs r2, r0 ; strb r2, [r1, #0x11]
@ was:  ldrb    r2, [r1, #0x12] ; movs r0, #1    ; bics r2, r0 ; strb r2, [r1, #0x12]
        ldrb    r2, [r1, #0x10]
        movs    r0, #0x80
        orrs    r2, r0
        strb    r2, [r1, #0x10]
        ldrb    r2, [r1, #0x10]
        movs    r0, #1
        bics    r2, r0
        strb    r2, [r1, #0x10]

        .org    0x021BD4DC
@ state 0, room A with some left: both on
@ was:  ldrb    r2, [r1, #0x11] ; movs r0, #0x80 ; orrs r2, r0 ; strb r2, [r1, #0x11]
@ was:  ldrb    r2, [r1, #0x12] ; movs r0, #1    ; orrs r2, r0 ; strb r2, [r1, #0x12]
        ldrb    r2, [r1, #0x10]
        movs    r0, #0x80
        orrs    r2, r0
        strb    r2, [r1, #0x10]
        ldrb    r2, [r1, #0x10]
        movs    r0, #1
        orrs    r2, r0
        strb    r2, [r1, #0x10]

        .org    0x021BD548
@ state 0, room B with its four down: both off (mission 17 has just gone up)
@ was:  ldrb    r2, [r1, #0x11] ; movs r0, #0x80 ; bics r2, r0 ; strb r2, [r1, #0x11]
@ was:  ldrb    r2, [r1, #0x12] ; movs r0, #1    ; bics r2, r0 ; strb r2, [r1, #0x12]
        ldrb    r2, [r1, #0x10]
        movs    r0, #0x80
        bics    r2, r0
        strb    r2, [r1, #0x10]
        ldrb    r2, [r1, #0x10]
        movs    r0, #1
        bics    r2, r0
        strb    r2, [r1, #0x10]

        .org    0x021BD55C
@ state 0, room B with some left: both on
@ was:  ldrb    r2, [r1, #0x11] ; movs r0, #0x80 ; orrs r2, r0 ; strb r2, [r1, #0x11]
@ was:  ldrb    r2, [r1, #0x12] ; movs r0, #1    ; orrs r2, r0 ; strb r2, [r1, #0x12]
        ldrb    r2, [r1, #0x10]
        movs    r0, #0x80
        orrs    r2, r0
        strb    r2, [r1, #0x10]
        ldrb    r2, [r1, #0x10]
        movs    r0, #1
        orrs    r2, r0
        strb    r2, [r1, #0x10]

        .org    0x021BD61C
@ state 6, walking into room A: both on
@ was:  ldrb    r2, [r1, #0x11] ; movs r0, #0x80 ; orrs r2, r0 ; strb r2, [r1, #0x11]
@ was:  ldrb    r2, [r1, #0x12] ; movs r0, #1    ; orrs r2, r0 ; strb r2, [r1, #0x12]
        ldrb    r2, [r1, #0x10]
        movs    r0, #0x80
        orrs    r2, r0
        strb    r2, [r1, #0x10]
        ldrb    r2, [r1, #0x10]
        movs    r0, #1
        orrs    r2, r0
        strb    r2, [r1, #0x10]

        .org    0x021BD640
@ state 7, in the corridor: 903 off, 896 on (the way into room B opens, the way back shuts)
@ was:  ldrb    r2, [r1, #0x11] ; movs r0, #0x80 ; bics r2, r0 ; strb r2, [r1, #0x11]
@ was:  ldrb    r2, [r1, #0x12] ; movs r0, #1    ; orrs r2, r0 ; strb r2, [r1, #0x12]
        ldrb    r2, [r1, #0x10]
        movs    r0, #0x80
        bics    r2, r0
        strb    r2, [r1, #0x10]
        ldrb    r2, [r1, #0x10]
        movs    r0, #1
        orrs    r2, r0
        strb    r2, [r1, #0x10]

        .org    0x021BD664
@ state 8, walking into room B: both on
@ was:  ldrb    r2, [r1, #0x11] ; movs r0, #0x80 ; orrs r2, r0 ; strb r2, [r1, #0x11]
@ was:  ldrb    r2, [r1, #0x12] ; movs r0, #1    ; orrs r2, r0 ; strb r2, [r1, #0x12]
        ldrb    r2, [r1, #0x10]
        movs    r0, #0x80
        orrs    r2, r0
        strb    r2, [r1, #0x10]
        ldrb    r2, [r1, #0x10]
        movs    r0, #1
        orrs    r2, r0
        strb    r2, [r1, #0x10]

@ Option skip_boss_rush. State 5 runs once the entrance scene of the room ends, played or
@ skipped with START, before the player can reach a capsule. It raised mission 17 from 3 to 4
@ and went on to state 6. It now leaves what beating all eight leaves: flags 1 to 8 set, mission
@ 17 at 5 (the room above it adds 1, Albert 1, and the ending wants exactly 7) and the handler at
@ rest, the state it loads into from then on. The checkpoint stored here keeps it through a death.
@ It runs past its old end into state 6, which is never entered again.
@ Flag 0 is a constant 0 and flags 9 to 15, the rematch intros seen, have nothing to say.

@ patch: rush_skip

        .org    0x021BD5FE
@ on entry r0 = 0x021212F0, the mission bytes; 0x80 below them is the flag bitfield
@ was:  ldrb    r1, [r0, #0x1f] ; adds r1, r1, #1 ; strb r1, [r0, #0x1f]    @ mission 17 + 1
@ was:  ldrb    r0, [r4, #0xb]  ; adds r0, r0, #1 ; strb r0, [r4, #0xb]     @ on to state 6
@ was:  bl      0x02001B10                                                  @ checkpoint_store
@ was:  b       0x021BDCA6                                                  @ the handler's exit
@ was:  ldr     r1, [r2, #0x60] ; ldr r0, [pc, #0xf0]                       @ the start of state 6
        movs    r1, #5
        strb    r1, [r0, #0x1f]         @ mission 17 = 5
        subs    r0, #0x80
        movs    r1, #0xfe
        strb    r1, [r0]                @ flags 1 to 7
        movs    r1, #1
        strb    r1, [r0, #1]            @ flag 8
        strb    r1, [r4, #0xb]          @ handler state 1: at rest
        bl      0x02001B10              @ checkpoint_store
        b       0x021BDCA6              @ the handler's exit
