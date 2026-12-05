"""Automated verification tests for CPU8086, AssemblyParser, InstructionExecutor, and SimulatorSession."""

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
        self.session.load_program(code)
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


if __name__ == "__main__":
    unittest.main()
