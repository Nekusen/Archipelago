@ NOTIFY: on-screen notices (rom/ui.py).
@ The gameplay handler's per-frame call to the message tick goes through the cave: with a
@ request in the mailbox and the message system idle, no scene script running and no console
@ open, it opens the small popup the game uses for "You got a Life Up!" on the client's text,
@ as FUN_020898e0 (id, duration) does for a message id, then runs the tick. The request is
@ cleared once that popup reaches its closing phase. The cave knows its popup by the text
@ pointer: when a room change resets the message system, or a message of the game takes the
@ window over, the notice counts as not shown and is opened again when the system is idle.
@ The cave and the mailbox make up the notice section the patch adds to the ARM9.

        .thumb
        .global notify_mailbox

.equ MSG_SYS,           0x027E1304      @ message system (DTCM): +0xE u16 another window is open
.equ MSG_OBJ,           0x027E130C      @ MSG_SYS + 8: +2 state (0 idle), +4 style, +0xC duration, +0x10 type, +0x11 phase, +0x1C text
.equ SCENE_SCRIPT,      0x0210BB7C      @ +2 u8: bit 0 = a scene script is running; +6 u8: bit 1 = a console is open
.equ msg_close_window,  0x0207CACC      @ (0): closes the other window (called when MSG_SYS+0xE != 0)
.equ msg_obj_init,      0x020897E8      @ (obj)
.equ msg_obj_parse,     0x0208964C      @ (obj): copies the page to the decode buffer, parses controls
.equ msg_tick,          0x02089A1C      @ per-frame message tick

        .org    0x02006EB0
@ Gameplay handler (0x02006AD0)
@ was:  bl      msg_tick
        bl      notify

        .org    0x021A3C00
notify:
        push    {r4, r5, lr}
        ldr     r4, lit_notify
        ldr     r5, lit_msg_sys
        ldrb    r0, [r4]                @ request
        cmp     r0, #0
        beq     done                    @ nothing pending
        adds    r1, r4, #4              @ our text
        ldrb    r0, [r4, #1]            @ state: 1 = our popup was opened
        cmp     r0, #0
        beq     check_idle
        ldr     r0, [r5, #0x24]         @ MSG_OBJ+0x1C: the text of the message on screen
        cmp     r0, r1
        bne     lost                    @ a message of the game took the window over
        ldrb    r0, [r5, #0x18]         @ MSG_OBJ+0x10 type
        cmp     r0, #0
        beq     lost                    @ a room change reset the message system
        ldrb    r0, [r5, #0x19]         @ MSG_OBJ+0x11 phase
        cmp     r0, #6                  @ 6 = closing: the notice is over
        bne     done
        movs    r0, #0
        strb    r0, [r4]                @ clear the request
lost:   movs    r0, #0
        strb    r0, [r4, #1]            @ state = not opened: a notice still requested is opened again
        b       done
check_idle:
        ldrh    r0, [r5, #0xa]          @ MSG_OBJ+2 state: 0 = free
        cmp     r0, #0
        bne     done
        ldr     r0, [r5, #0x18]         @ MSG_OBJ+0x10 type word: 0 = no message
        cmp     r0, #0
        bne     done
        ldr     r2, lit_scene
        ldrb    r0, [r2, #2]
        lsrs    r0, r0, #1
        bcs     done                    @ scene script running
        ldrb    r0, [r2, #6]
        lsrs    r0, r0, #2
        bcs     done                    @ console open
        movs    r0, #1
        strb    r0, [r4, #1]            @ state = opened
        str     r1, [r5, #0x24]         @ MSG_OBJ+0x1C = our text
        ldrh    r0, [r4, #2]
        str     r0, [r5, #0x14]         @ MSG_OBJ+0xC = duration
        ldrh    r0, [r5, #0xe]          @ MSG_SYS+0xE: another window to close first
        cmp     r0, #0
        beq     skip_close
        movs    r0, #0
        bl      msg_close_window
skip_close:
        adds    r0, r5, #0
        adds    r0, #8                  @ MSG_OBJ
        bl      msg_obj_init
        adds    r0, r5, #0
        adds    r0, #8                  @ MSG_OBJ
        bl      msg_obj_parse
        ldrb    r0, [r5, #0xc]          @ MSG_OBJ+4 style: 0 = small popup
        cmp     r0, #0
        beq     type_popup
        movs    r0, #1                  @ type 1 = dialogue window
        b       set_type
type_popup:
        movs    r0, #2                  @ type 2 = popup
set_type:
        str     r0, [r5, #0x18]         @ MSG_OBJ+0x10 = type
done:   bl      msg_tick                @ the displaced call, always
        pop     {r4, r5, pc}
lit_notify:     .word notify_mailbox
lit_msg_sys:    .word MSG_SYS
lit_scene:      .word SCENE_SCRIPT

        .org    0x021A3D00
notify_mailbox:                         @ +0 u8 request, +1 u8 state (the cave's), +2 u16 duration, +4 text
        .space  0x100
