.MODEL SMALL
.STACK 100H

.DATA
    MSG DB 'HELLO$'   ; '$' marks the end of the string in DOS

.CODE
MAIN PROC
    MOV AX, @DATA     ; Initialize the data segment
    MOV DS, AX

    LEA DX, MSG       ; Load the address of MSG into DX
    MOV AH, 09H       ; DOS interrupt function 09H (Print String)
    INT 21H           ; Execute interrupt

    MOV AH, 4CH       ; DOS interrupt function 4CH (Exit Program)
    INT 21H
MAIN ENDP
END MAIN
