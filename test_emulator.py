"""Automated verification tests for x86-64 NASM & 8086 MASM CPU, Parser, Executor, and Session."""

import tempfile
import unittest

from simulator import SimulatorSession


class TestMicroDebug8086(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.session = SimulatorSession(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_hello_world_int21(self):
        code = (
            ".MODEL SMALL\n"
            ".STACK 100H\n"
            ".DATA\n"
            "MSG DB 'Hello 8086!$'\n"
            ".CODE\n"
            "MAIN PROC\n"
            "    MOV AX, @DATA\n"
            "    MOV DS, AX\n"
            "    LEA DX, MSG\n"
            "    MOV AH, 09H\n"
            "    INT 21H\n"
            "    MOV AX, 4C00H\n"
            "    INT 21H\n"
            "MAIN ENDP\n"
            "END MAIN\n"
        )
        self.session.load_program(code)
        self.session.run(max_steps=5000)
        self.assertIsNone(self.session.last_error)
        self.assertTrue(self.session.cpu.halted)
        self.assertEqual(self.session.cpu.console_output, "Hello 8086!")

    def test_recursive_factorial(self):
        code = (
            ".STACK 100H\n"
            ".CODE\n"
            "MAIN PROC\n"
            "    MOV CX, 5\n"
            "    CALL FACT\n"
            "    MOV BX, AX\n"
            "    HLT\n"
            "MAIN ENDP\n"
            "FACT PROC\n"
            "    CMP CX, 1\n"
            "    JLE BASE\n"
            "    PUSH CX\n"
            "    DEC CX\n"
            "    CALL FACT\n"
            "    POP CX\n"
            "    MUL CX\n"
            "    RET\n"
            "BASE:\n"
            "    MOV AX, 1\n"
            "    RET\n"
            "FACT ENDP\n"
            "END MAIN\n"
        )
        self.session.load_program(code)
        self.session.run(max_steps=5000)
        self.assertEqual(self.session.cpu.get_register("AX"), 120)
        self.assertEqual(self.session.cpu.get_register("BX"), 120)

    def test_bubble_sort_memory(self):
        code = (
            ".DATA\n"
            "ARR DB 42, 17, 93, 8, 55\n"
            ".CODE\n"
            "    MOV CX, 4\n"
            "OUTER:\n"
            "    PUSH CX\n"
            "    MOV SI, OFFSET ARR\n"
            "INNER:\n"
            "    MOV AL, [SI]\n"
            "    MOV BL, [SI+1]\n"
            "    CMP AL, BL\n"
            "    JBE NOSWAP\n"
            "    MOV [SI], BL\n"
            "    MOV [SI+1], AL\n"
            "NOSWAP:\n"
            "    INC SI\n"
            "    LOOP INNER\n"
            "    POP CX\n"
            "    LOOP OUTER\n"
            "    HLT\n"
        )
        self.session.load_program(code)
        self.session.run(max_steps=5000)
        base = self.session.assembly["variables"]["ARR"]["offset"]
        sorted_bytes = [self.session.cpu.read_byte(base + i) for i in range(5)]
        self.assertEqual(sorted_bytes, [8, 17, 42, 55, 93])

    def test_interactive_input_and_ports(self):
        code = (
            "MOV AH, 01H\n"
            "INT 21H\n"
            "OUT 01H, AL\n"
            "OUT 02H, AL\n"
            "HLT\n"
        )
        self.session.load_program(code, arch="8086")
        self.session.run(max_steps=100)
        self.assertIsNotNone(self.session.cpu.waiting_for_input)
        self.session.provide_input("Z")
        self.session.run(max_steps=100)
        self.assertTrue(self.session.cpu.halted)
        self.assertEqual(self.session.cpu.ports[1], ord("Z"))
        self.assertEqual(self.session.cpu.ports[2], ord("Z"))

    def test_time_travel_step_back_and_goto(self):
        code = "MOV AX, 10\nADD AX, 25\nSUB AX, 5\nHLT\n"
        self.session.load_program(code)
        self.session.step()
        self.session.step()
        self.session.step()
        self.assertEqual(self.session.cpu.get_register("AX"), 30)

        self.session.step_back()
        self.assertEqual(self.session.cpu.get_register("AX"), 35)
        self.session.step_back()
        self.assertEqual(self.session.cpu.get_register("AX"), 10)
        self.session.goto_step(3)
        self.assertEqual(self.session.cpu.get_register("AX"), 30)


class TestX64NasmPracticals(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.session = SimulatorSession(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _run_with_inputs(self, code, inputs):
        self.session.load_program(code, arch="x64")
        self.assertEqual(self.session.assembly["diagnostics"], [])
        self.session.run(max_steps=50000)
        for line in inputs:
            if not self.session.cpu.waiting_for_input:
                break
            self.session.provide_input(line + "\n")
            self.session.run(max_steps=50000)
        self.assertIsNone(self.session.last_error)
        self.assertTrue(self.session.cpu.halted)
        return self.session.cpu.console_output

    def test_prac8_accept_and_display_5_hex64(self):
        code = """
%macro io 4
    mov rax, %1
    mov rdi, %2
    mov rsi, %3
    mov rdx, %4
    syscall
%endmacro

section .data
    msg1 db "Enter 5 hex:", 10
    len1 equ $-msg1
    nl db 10

section .bss
    arr resq 5
    buf resb 17
    outbuf resb 16

section .text
global _start
_start:
    io 1, 1, msg1, len1
    mov rcx, 5
    mov rbx, arr
.read_loop:
    push rcx
    push rbx
    io 0, 0, buf, 17
    call ascii_to_hex
    pop rbx
    mov [rbx], rax
    add rbx, 8
    pop rcx
    loop .read_loop

    mov rcx, 5
    mov rbx, arr
.disp_loop:
    push rcx
    push rbx
    mov rax, [rbx]
    call hex_to_ascii
    io 1, 1, nl, 1
    pop rbx
    add rbx, 8
    pop rcx
    loop .disp_loop
    mov rax, 60
    mov rdi, 0
    syscall

ascii_to_hex:
    mov rsi, buf
    xor rax, rax
.next:
    movzx rdx, byte [rsi]
    cmp dl, 10
    je .done
    cmp dl, 0
    je .done
    cmp dl, '9'
    jbe .digit
    cmp dl, 'F'
    jbe .upper
    sub dl, 32
.upper:
    sub dl, 7
.digit:
    sub dl, '0'
    shl rax, 4
    or al, dl
    inc rsi
    jmp .next
.done:
    ret

hex_to_ascii:
    mov rdi, outbuf
    mov rcx, 16
.loop:
    rol rax, 4
    mov dl, al
    and dl, 0Fh
    cmp dl, 9
    jbe .d
    add dl, 7
.d:
    add dl, '0'
    mov [rdi], dl
    inc rdi
    loop .loop
    io 1, 1, outbuf, 16
    ret
"""
        nums = ["123456789ABCDEF0", "0000000000000042", "DEADBEEFCAFEBABE", "0000000000000001", "FFFFFFFFFFFFFFFF"]
        out = self._run_with_inputs(code, nums)
        for n in nums:
            self.assertIn(n, out)

    def test_prac9_string_length(self):
        code = """
section .data
    msg db "Len="
    msglen equ $-msg
section .bss
    strbuf resb 64
    ans resb 4
section .text
global _start
_start:
    mov rax, 0
    mov rdi, 0
    mov rsi, strbuf
    mov rdx, 64
    syscall
    dec rax
    mov rbx, 10
    xor rdx, rdx
    div rbx
    add al, '0'
    add dl, '0'
    mov [ans], al
    mov [ans+1], dl
    mov rax, 1
    mov rdi, 1
    mov rsi, msg
    mov rdx, msglen
    syscall
    mov rax, 1
    mov rdi, 1
    mov rsi, ans
    mov rdx, 2
    syscall
    mov rax, 60
    xor rdi, rdi
    syscall
"""
        out = self._run_with_inputs(code, ["Vishwakarma"])
        self.assertIn("Len=11", out)

    def test_prac10_largest_byte_word_dword_qword(self):
        code = """
section .data
    arr_b db 12h, 9Ah, 44h, 7Fh
    arr_w dw 1234h, 0ABCDh, 5555h
    arr_d dd 00001000h, 0FFFFFF00h, 00009000h
    arr_q dq 0000000000000100h, 123456789ABCDEF0h, 0000000000005000h
section .text
global _start
_start:
    ; Largest byte (unsigned) -> r8b
    mov rsi, arr_b
    mov rcx, 4
    xor r8, r8
.lb:
    mov al, [rsi]
    cmp al, r8b
    jbe .nb
    mov r8b, al
.nb:
    inc rsi
    loop .lb

    ; Largest word -> r9w
    mov rsi, arr_w
    mov rcx, 3
    xor r9, r9
.lw:
    mov ax, [rsi]
    cmp ax, r9w
    jbe .nw
    mov r9w, ax
.nw:
    add rsi, 2
    loop .lw

    ; Largest dword -> r10d
    mov rsi, arr_d
    mov rcx, 3
    xor r10, r10
.ld:
    mov eax, [rsi]
    cmp eax, r10d
    jbe .nd
    mov r10d, eax
.nd:
    add rsi, 4
    loop .ld

    ; Largest qword -> r11
    mov rsi, arr_q
    mov rcx, 3
    xor r11, r11
.lq:
    mov rax, [rsi]
    cmp rax, r11
    jbe .nq
    mov r11, rax
.nq:
    add rsi, 8
    loop .lq

    mov rax, 60
    xor rdi, rdi
    syscall
"""
        self._run_with_inputs(code, [])
        self.assertEqual(self.session.cpu.get_register("R8"), 0x9A)
        self.assertEqual(self.session.cpu.get_register("R9"), 0xABCD)
        self.assertEqual(self.session.cpu.get_register("R10"), 0xFFFFFF00)
        self.assertEqual(self.session.cpu.get_register("R11"), 0x123456789ABCDEF0)

    def test_prac11_switch_case_macros_procs_arith(self):
        code = """
%macro print_hex64 1
    mov rax, %1
    call disp64
%endmacro

%macro wait_or_noop 1
    mov r9, %1
%%chk:
    dec r9
    jnz %%chk
%endmacro

section .data
    num1 dq 0000000000000020h
    num2 dq 0000000000000005h
section .bss
    choice resb 2
    outbuf resb 16
section .text
global _start
_start:
    wait_or_noop 2
    wait_or_noop 2
    mov rax, 0
    mov rdi, 0
    mov rsi, choice
    mov rdx, 2
    syscall

    mov al, [choice]
    cmp al, '1'
    je .do_add
    cmp al, '2'
    je .do_sub
    cmp al, '3'
    je .do_mul
    cmp al, '4'
    je .do_div
    jmp .exit
.do_add:
    call add_proc
    print_hex64 rax
    jmp .exit
.do_sub:
    call sub_proc
    print_hex64 rax
    jmp .exit
.do_mul:
    call mul_proc
    print_hex64 rax
    jmp .exit
.do_div:
    call div_proc
    print_hex64 rax
.exit:
    mov rax, 60
    xor rdi, rdi
    syscall

add_proc:
    mov rax, [num1]
    add rax, [num2]
    ret

sub_proc:
    mov rax, [num1]
    sub rax, [num2]
    ret

mul_proc:
    mov rax, [num1]
    mul qword [num2]
    ret

div_proc:
    xor rdx, rdx
    mov rax, [num1]
    div qword [num2]
    ret

disp64:
    mov rdi, outbuf
    mov rcx, 16
.lp:
    rol rax, 4
    mov dl, al
    and dl, 0Fh
    cmp dl, 9
    jbe .d
    add dl, 7
.d:
    add dl, '0'
    mov [rdi], dl
    inc rdi
    loop .lp
    mov rax, 1
    mov rdi, 1
    mov rsi, outbuf
    mov rdx, 16
    syscall
    ret
"""
        self.assertIn("0000000000000025", self._run_with_inputs(code, ["1"]))
        self.assertIn("000000000000001B", self._run_with_inputs(code, ["2"]))
        self.assertIn("00000000000000A0", self._run_with_inputs(code, ["3"]))
        self.assertIn("0000000000000006", self._run_with_inputs(code, ["4"]))

    def test_prac12_pos_neg_count(self):
        code = """
section .data
    arr dq 10, -5, 25, -100, 0, -1, 42
    pcnt dq 0
    ncnt dq 0
section .text
global _start
_start:
    mov rsi, arr
    mov rcx, 7
.next:
    mov rax, [rsi]
    bt rax, 63
    jc .neg
    inc qword [pcnt]
    jmp .cont
.neg:
    inc qword [ncnt]
.cont:
    add rsi, 8
    loop .next
    mov rbx, [pcnt]
    mov rdx, [ncnt]
    mov rax, 60
    xor rdi, rdi
    syscall
"""
        self._run_with_inputs(code, [])
        self.assertEqual(self.session.cpu.get_register("RBX"), 4)
        self.assertEqual(self.session.cpu.get_register("RDX"), 3)

    def test_prac13_hex_bcd_menu_int80(self):
        code = """
%macro disp 2
    mov eax, 4
    mov ebx, 1
    mov ecx, %1
    mov edx, %2
    int 80h
%endmacro

section .data
    nl db 10
section .bss
    choice resb 2
    inbuf resb 10
    outbuf resb 10
section .text
global _start
_start:
.menu:
    mov eax, 3
    mov ebx, 0
    mov ecx, choice
    mov edx, 2
    int 80h

    mov al, [choice]
    cmp al, 'a'
    je .hex2bcd
    cmp al, 'b'
    je .bcd2hex
    cmp al, 'c'
    je .exit
    jmp .menu

.hex2bcd:
    mov eax, 3
    mov ebx, 0
    mov ecx, inbuf
    mov edx, 10
    int 80h
    ; parse 4-digit hex
    mov rsi, inbuf
    xor rax, rax
    mov rcx, 4
.hloop:
    movzx rdx, byte [rsi]
    cmp dl, '9'
    jbe .hd
    sub dl, 7
.hd:
    sub dl, '0'
    shl rax, 4
    or al, dl
    inc rsi
    loop .hloop

    ; convert to 5-digit BCD
    mov rbx, 10
    mov rcx, 5
.dloop:
    xor rdx, rdx
    div rbx
    push rdx
    loop .dloop

    mov rdi, outbuf
    mov rcx, 5
.ploop:
    pop rdx
    add dl, '0'
    mov [rdi], dl
    inc rdi
    loop .ploop
    disp outbuf, 5
    disp nl, 1
    jmp .menu

.bcd2hex:
    mov eax, 3
    mov ebx, 0
    mov ecx, inbuf
    mov edx, 10
    int 80h
    mov rsi, inbuf
    xor rax, rax
    mov rbx, 10
    mov rcx, 5
.bloop:
    mul rbx
    movzx rdx, byte [rsi]
    sub dl, '0'
    add rax, rdx
    inc rsi
    loop .bloop

    mov rdi, outbuf
    mov rcx, 4
.hxloop:
    rol ax, 4
    mov dl, al
    and dl, 0Fh
    cmp dl, 9
    jbe .hxd
    add dl, 7
.hxd:
    add dl, '0'
    mov [rdi], dl
    inc rdi
    loop .hxloop
    disp outbuf, 4
    disp nl, 1
    jmp .menu

.exit:
    mov eax, 1
    mov ebx, 0
    int 80h
"""
        out = self._run_with_inputs(code, ["a", "FFFF", "b", "65535", "c"])
        self.assertIn("65535", out)
        self.assertIn("FFFF", out)


if __name__ == "__main__":
    unittest.main()
