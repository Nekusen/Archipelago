@ The A-Trans tutorial after Buckfire is skipped (rom/tutorials.py).
@ The room handler of Train 2 (overlay 78) is a state machine, run once per frame before the
@ scene scripts. When Buckfire falls on the story branch, state 10 starts the victory scene and
@ state 12 waits for it, then steps into the practice (states 13 to 18); state 19 plays the exit
@ scene, which sends the player back to Train 1, and state 20 writes the boss flags, advances
@ the mission and stores the checkpoint. The handler no longer runs once a scene has asked for
@ the room change, so the order of the last two states is swapped: 12 goes to 20, 20 goes to 19
@ and 19 ends in the idle state 1. A scene skipped with START ends at once and the handler
@ resumes at the state the scene left pending, so state 10 leaves state 20 pending instead of
@ the practice setup. The scene records the patch blanks are data, not code.

        .thumb
@ overlay: 78

        .org    0x021BDAD4
@ state 10, story branch: the state a START skip resumes at
@ was:  adds    r0, r1, #1              @ 11: the practice setup
        movs    r0, #20                 @ 20: the boss flags

        .org    0x021BDB3C
@ state 12, the victory scene has ended
@ was:  adds    r0, r0, #1              @ 13: wait for the player to become Buckfire
        movs    r0, #20                 @ 20: the boss flags

        .org    0x021BDCE0
@ state 20, after the flags, the mission and the checkpoint
@ was:  movs    r0, #1                  @ 1: idle
        movs    r0, #19                 @ 19: the exit scene

        .org    0x021BDC88
@ state 19, the exit scene has been started
@ was:  adds    r0, r0, #1              @ 20: the boss flags
        movs    r0, #1                  @ 1: idle
