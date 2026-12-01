@ Quick travel: SELECT opens the game's own "Target Area" map in the field (rom/travel.py).
@ The game tick reads the buttons just pressed to open the pause menu; the read becomes a call
@ to the cave, which answers the same halfword and runs a small state machine beside it. Idle,
@ with SELECT just pressed and the player in control (in game, no scene script, console or
@ menu, no fade, on land or in water, standing, running or afloat, no transformation pending, the sub-screen settled on any
@ of its screens and the map object idle, no boss fight, not in the Ouroboros or the NES stage,
@ not on the train while it runs), it opens the map the way the Transerver console does: map
@ mode 1 and a sub-screen mode request, with the pause blocked; the screen to come back to is
@ saved as the console saves it, so a Mega Man's own screen or the open grid returns after the
@ map. While the map is open the scene pad
@ holds the player still (the mechanism the scripts use), the map handles the touches, and a
@ touch that closes it (mode 3) either releases the player ("back", node 0xFF) or starts the
@ trip the console would: the fade and the music change, 45 frames, then the arrival the
@ console's last state computes (level word, arrival position, player fields, session state
@ 0x600 and the "arriving by Transerver" flag). Leaving the game with the map open (a death)
@ releases everything.
@ A trip also drops the "scene in progress" flags 911 and 912, which shut every door: a boss
@ room sets them when the player walks in and only the fight clears them, so a player who
@ leaves by this map (or by a console) would find the camp locked. The console's own trip goes
@ through the same departure cave.
@ The cave keeps three work bytes: S (0 idle, 1 map open, 2 counting down), T (frames), N (node).

        .thumb
        .global travel_work

.equ    depart,             0x0201F9AC  @ the departure routine of a trip, r0 = player

        .org    0x02006FA0
@ Game tick (0x02006AD0), the pause check
@ was:  ldr     r0, [pc, #0x16c]        @ =0x02110CB0, the pad
@ was:  ldrh    r0, [r0, #4]
        bl      travel_cave

        .org    0x021A2AA0
travel_cave:
        push    {r4, r5, r6, r7, lr}
        ldr     r5, =travel_work          @ +0 S, +1 T, +2 N
        ldr     r0, =0x02177328           @ session state
        ldr     r0, [r0]
        ldr     r1, =0x500
        cmp     r0, r1
        beq     in_game
        b       not_in_game
in_game:
        ldrb    r0, [r5, #0]
        cmp     r0, #1
        beq     t_open
        cmp     r0, #2
        beq     t_count
        cmp     r0, #0
        beq     idle
t_done: b       done                      @ trampolines: the conditional branches reach +-254 bytes
t_open: b       s_open
t_count: b      s_count
idle:   ldr     r0, =0x02110CB0           @ pad: +4 = just pressed, bit 2 = SELECT
        ldrh    r0, [r0, #4]
        movs    r1, #4
        tst     r0, r1
        beq     t_done
        ldr     r0, =0x0210BB7E           @ scene script byte: bit 0 running, bit 3 (the pause tests both)
        ldrb    r0, [r0]
        movs    r1, #9
        tst     r0, r1
        bne     t_done
        ldr     r0, =0x0210BB82           @ bit 1 console, bit 0 the other interaction (both block the pause)
        ldrb    r0, [r0]
        movs    r1, #3
        tst     r0, r1
        bne     t_done
        ldr     r0, =0x0210BCCC
        ldr     r1, [r0, #0x2C]           @ fade in progress
        cmp     r1, #0
        bne     t_done
        ldrb    r1, [r0, #0x1B]           @ menu open
        cmp     r1, #0
        bne     t_done
        ldr     r0, =0x0210BD40           @ scene events: bit 0 = a boss fight is on
        ldr     r0, [r0]
        movs    r1, #1
        tst     r0, r1
        bne     t_done
        ldr     r0, =0x021255A8           @ level index
        ldrb    r0, [r0]
        cmp     r0, #62
        bhs     t_done                    @ the Ouroboros and the NES stage: no way back
        cmp     r0, #6
        blo     level_ok
        cmp     r0, #9
        bhi     level_ok
        ldr     r1, =0x0212127A           @ the train: not while it runs (flag 87, byte 10 bit 7)
        ldrb    r1, [r1]
        movs    r0, #0x80
        tst     r1, r0
        bne     t_done
level_ok:
        ldr     r6, =0x02125F20           @ player
        ldr     r6, [r6]
        ldrb    r0, [r6, #0x11]           @ player state 0 = normal, 4 = in water (0xC door, 0xD dialogue, 0xE console)
        cmp     r0, #0
        beq     state_ok
        cmp     r0, #4
        bne     t_done
state_ok:
        movs    r0, #0x7C
        ldrb    r0, [r6, r0]              @ action: 02 standing, 05 walking, 06 dashing
        cmp     r0, #2
        beq     act_ok
        cmp     r0, #5
        beq     act_ok
        cmp     r0, #0x0A                 @ 0A afloat in water: the human form cannot swim down
        beq     act_ok
        cmp     r0, #6
        bne     t_done
act_ok: ldr     r0, =0x168                @ forced transformation pending
        ldrb    r0, [r6, r0]
        cmp     r0, #0
        bne     t_done
        ldr     r0, =0x12A                @ "busy" counter the UP handler also checks (< 2)
        ldrb    r0, [r6, r0]
        cmp     r0, #2
        bhs     t_done
        ldr     r4, =0x0217D424           @ sub-screen context
        ldr     r0, [r4, #0xC]            @ mode: 1 Rough Map, 2 grid, 3-6 a Mega Man's own screen; 0 while switching
        cmp     r0, #0
        beq     t_done
        ldr     r0, [r4, #0x10]           @ no mode request pending (bit 7)
        movs    r1, #0x80
        tst     r0, r1
        bne     t_done
        ldr     r6, =0x0217D624           @ Target Area map object
        ldrb    r0, [r6, #0xE]            @ map mode 0 and
        ldrb    r1, [r6, #8]              @ not switching
        orrs    r0, r1
        bne     t_done
        ldr     r0, =0x027E1304           @ message system: free, or showing a popup (type 2); a
        ldrh    r1, [r0, #0xA]            @ dialogue or a menu holds the map back
        cmp     r1, #0
        beq     msg_ok
        ldrb    r1, [r0, #0x18]
        cmp     r1, #2
        bne     t_done
msg_ok: movs    r0, #1                    @ open: map mode = Target Area, sub-screen mode request 1 | 0x80
        strb    r0, [r6, #0xE]
        strb    r0, [r5, #0]              @ S = 1
        ldr     r1, [r4, #0xC]
        str     r1, [r4, #0x18]           @ the mode to come back to, as FUN_0208e1dc(1) saves it
        movs    r1, #0x81
        str     r1, [r4, #0x10]
        ldr     r1, =0x0210BB82           @ block the pause like the console
        ldrb    r2, [r1]
        movs    r0, #2
        orrs    r2, r0
        strb    r2, [r1]
        b       freeze
s_open: ldr     r6, =0x0217D624
        ldrb    r0, [r6, #0xE]
        cmp     r0, #0                    @ 0 = the map is gone without a touch (a reload after a death:
        beq     release                   @ the tick does not run meanwhile, so this is where it shows)
        cmp     r0, #3                    @ 3 = closed by a touch ("go" or "back")
        bne     freeze
        ldrb    r2, [r6, #0xF]            @ chosen node, 0xFF = back
        cmp     r2, #0xFF
        beq     release
        strb    r2, [r5, #2]              @ N
        ldr     r0, =0x0210BCCC           @ the console's state 0xE: fade out and music
        movs    r1, #0x12
        str     r1, [r0, #0x2C]
        ldr     r4, [r0, #0x3C]
        lsls    r1, r2, #2
        ldr     r0, =0x020FB954           @ level word of the node
        ldr     r0, [r0, r1]
        bl      0x02004800                @ music of that level
        cmp     r4, r0
        beq     music_ok
        movs    r0, #0
        mvns    r0, r0
        cmp     r4, r0
        beq     music_ok
        movs    r0, r4
        bl      0x0207B920                @ stop the current track
        ldr     r0, =0x0210BCCC
        movs    r1, #0
        mvns    r1, r1
        str     r1, [r0, #0x3C]
music_ok:
        movs    r0, #0x2D                 @ 45 frames, like the console
        strb    r0, [r5, #1]
        movs    r0, #2
        strb    r0, [r5, #0]
        b       freeze
s_count:
        ldrb    r0, [r5, #1]
        subs    r0, r0, #1
        strb    r0, [r5, #1]
        bne     freeze
        ldr     r1, =0x0210BCCC           @ the console's state 0xF: load the destination
        ldrb    r2, [r1, #0x19]
        movs    r0, #1
        orrs    r2, r0
        strb    r2, [r1, #0x19]
        ldrb    r0, [r5, #2]
        lsls    r2, r0, #2
        ldr     r1, =0x020FB954
        ldr     r6, [r1, r2]              @ level word
        bl      0x0200FFE8                @ r0 = node -> (X << 8, Y << 8) of the arrival
        movs    r4, r0
        ldr     r7, =0x02125F20
        ldr     r7, [r7]                  @ player
        movs    r0, r7
        movs    r1, r6
        bl      0x0201F39C
        ldr     r0, [r4]
        str     r0, [r7, #0x60]
        ldr     r0, [r4, #4]
        str     r0, [r7, #0x64]
        movs    r0, r7
        bl      0x0201F410
        movs    r3, r7
        adds    r3, #0x40
        ldrb    r2, [r3, #0x1C]           @ player+0x5C &= ~0x40
        movs    r0, #0x40
        bics    r2, r0
        strb    r2, [r3, #0x1C]
        ldrb    r2, [r7, #0xA]            @ player+0xA &= ~0x10
        movs    r0, #0xEF
        ands    r2, r0
        strb    r2, [r7, #0xA]
        ldr     r0, =0x178
        str     r6, [r7, r0]              @ player+0x178 = level word
        movs    r0, r7
        bl      travel_depart             @ the console's 0x0201F9AC, after dropping the scene locks
        ldr     r0, =0x02176618
        ldr     r1, =0x600
        bl      0x0209C048                @ session_set_state(0x600)
        ldr     r1, =0x021212E3           @ flag 920: arriving by Transerver
        ldrb    r2, [r1]
        movs    r0, #1
        orrs    r2, r0
        strb    r2, [r1]
        b       release
not_in_game:
        ldrb    r0, [r5, #0]              @ out of the game with the map open (a death): let go
        cmp     r0, #0
        beq     done
release:
        ldr     r1, =0x0210BB82
        ldrb    r2, [r1]
        movs    r0, #2
        bics    r2, r0
        strb    r2, [r1]
        movs    r0, #0
        strb    r0, [r5, #0]              @ S = 0
        ldr     r1, =0x0210BCFC           @ scene pad: give the pad back
        strh    r0, [r1]
        b       done
freeze: ldr     r1, =0x0210BCFC           @ scene pad = 0x8000: script control, nothing pressed
        movs    r0, #0x80
        lsls    r0, r0, #8
        strh    r0, [r1]
done:   ldr     r0, =0x02110CB0
        ldrh    r0, [r0, #4]              @ the displaced read
        pop     {r4, r5, r6, r7, pc}
        .ltorg

        .org    0x021A2D00
travel_work:
        .space  3

        .org    0x0206E798
@ Console state 0xF (the trip), 0x0206E728
@ was:  bl      depart
        bl      travel_depart

        .org    0x021A2D10
@ Clear flags 911 and 912 (byte 0x021212E1 bit 7, byte 0x021212E2 bit 0) in the live block, then
@ run the departure routine both trips called, with the player still in r0.
travel_depart:
        ldr     r1, =0x021212E1
        ldrb    r2, [r1]
        movs    r3, #0x80
        bics    r2, r3
        strb    r2, [r1]
        ldrb    r2, [r1, #1]
        movs    r3, #1
        bics    r2, r3
        strb    r2, [r1, #1]
        ldr     r3, =depart + 1           @ Thumb
        bx      r3
        .ltorg
