@ Infinite lives (rom/lives.py).
@ Every death ends in the respawn routine (0x020064EC), the handler of the session's death
@ state: with no life left it turns to the Game Over state, otherwise it refills the weapon
@ energy, takes a life (lives_sub, 0x0201F004) and reloads the level from the checkpoint. While
@ one of four quests of Highway 3 is under way it skips the Game Over test and adds a life
@ (lives_add, 0x0201F024) before the one it takes, so that death is free.
@ The option makes the Game Over branch unconditional, drops the life the quests add and
@ replaces the call that takes the life.
@ The client's DeathLink told a death by that life, pits included, since they kill without
@ touching the HP: the call now goes to a cave that counts the death in the halfword after it,
@ which the pickup table section zeroes on every boot.

        .thumb
        .global death_count

.equ    lives_add,          0x0201F024
.equ    lives_sub,          0x0201F004

        .org    0x02006540
@ respawn routine, a quest under way (r0 = player, r1 = 1)
@ was:  bl      lives_add
        mov     r8, r8
        mov     r8, r8

        .org    0x02006550
@ respawn routine, after `cmp r0, #0` on the lives
@ was:  bne     0x0200655E
        b       0x0200655E

        .org    0x0200658C
@ respawn routine (r0 = player, r1 = 1; the result is not used)
@ was:  bl      lives_sub
        bl      count_death

        .org    0x021A2E34
@ the counter sits right after the cave, 6 bytes past the pc this reads
count_death:
        mov     r2, pc
        ldrh    r3, [r2, #6]
        adds    r3, #1
        strh    r3, [r2, #6]
        bx      lr
death_count:
        .hword  0
