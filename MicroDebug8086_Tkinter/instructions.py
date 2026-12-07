class InstructionExecutor:
    """Executes a practical educational subset of 8086 instructions."""

    def __init__(self, cpu):
        self.cpu = cpu
        self.labels = {}

    def set_labels(self, labels):
        self.labels = {key.upper(): value for key, value in labels.items()}

    def _split_memory(self, operand):
        text = operand.strip().upper()
        if not (text.startswith("[") and text.endswith("]")):
            return None
        expression = text[1:-1].replace(" ", "")
        # Supported effective address terms: BX, BP, SI, DI and signed constants.
        import re
        tokens = re.findall(r"[+-]?[^+-]+", expression)
        offset = 0
        uses_bp = False
        for token in tokens:
            sign = -1 if token.startswith("-") else 1
            term = token.lstrip("+-")
            if term in ("BX", "BP", "SI", "DI"):
                offset += sign * self.cpu.get_register(term)
                uses_bp = uses_bp or term == "BP"
            elif term:
                offset += sign * self.parse_number(term)
        segment = self.cpu.registers["SS"] if uses_bp else self.cpu.registers["DS"]
        return segment, offset & 0xFFFF

    def parse_number(self, operand):
        text = operand.upper()
        if text.endswith("H"):
            return int(text[:-1], 16)
        if text.endswith("B") and set(text[:-1]) <= {"0", "1"}:
            return int(text[:-1], 2)
        if text.endswith("D"):
            return int(text[:-1], 10)
        return int(text, 10)

    def get_value(self, operand, width=None):
        operand = operand.upper()
        if operand in self.cpu.registers or operand in (
            "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH"
        ):
            return self.cpu.get_register(operand)
        memory = self._split_memory(operand)
        if memory:
            segment, offset = memory
            use_width = width or 16
            return (self.cpu.read_memory8(segment, offset) if use_width == 8
                    else self.cpu.read_memory16(segment, offset))
        try:
            return self.parse_number(operand)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid operand: {operand}")

    def operand_width(self, operand, other=None):
        operand = operand.upper()
        if operand in self.cpu.registers or operand in (
            "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH"
        ):
            return self.cpu.register_width(operand)
        if other:
            other = other.upper()
            if other in self.cpu.registers or other in (
                "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH"
            ):
                return self.cpu.register_width(other)
        return 16

    def set_value(self, operand, value, width=None):
        operand = operand.upper()
        if operand in self.cpu.registers or operand in (
            "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH"
        ):
            self.cpu.set_register(operand, value)
            return
        memory = self._split_memory(operand)
        if memory:
            segment, offset = memory
            use_width = width or 16
            if use_width == 8:
                self.cpu.write_memory8(segment, offset, value)
            else:
                self.cpu.write_memory16(segment, offset, value)
            return
        raise ValueError(f"Invalid destination: {operand}")

    def _require(self, operands, count, name):
        if len(operands) != count:
            raise ValueError(f"{name} requires {count} operand(s)")

    def _binary_arithmetic(self, operands, operation):
        self._require(operands, 2, operation)
        dest, src = operands
        width = self.operand_width(dest, src)
        mask = (1 << width) - 1
        a = self.get_value(dest, width)
        b = self.get_value(src, width)
        if operation == "ADD":
            raw = a + b
            self.cpu.update_add_flags(a, b, raw, width)
        else:
            raw = a - b
            self.cpu.update_sub_flags(a, b, raw, width)
        self.set_value(dest, raw & mask, width)
        return None

    def _logic(self, operands, operation):
        self._require(operands, 2, operation)
        dest, src = operands
        width = self.operand_width(dest, src)
        a, b = self.get_value(dest, width), self.get_value(src, width)
        result = {"AND": a & b, "OR": a | b, "XOR": a ^ b}[operation]
        self.set_value(dest, result, width)
        self.cpu.update_logic_flags(result, width)
        return None

    def _jump_target(self, operands, name):
        self._require(operands, 1, name)
        target = operands[0].upper()
        if target not in self.labels:
            raise ValueError(f"Unknown label: {target}")
        return self.labels[target]

    def execute(self, instruction, operands):
        op = instruction.upper()
        operands = [x.upper() for x in operands]

        if op == "MOV":
            self._require(operands, 2, op)
            dest, src = operands
            width = self.operand_width(dest, src)
            self.set_value(dest, self.get_value(src, width), width)
            return None

        if op in ("ADD", "SUB"):
            return self._binary_arithmetic(operands, op)

        if op in ("AND", "OR", "XOR"):
            return self._logic(operands, op)

        if op in ("INC", "DEC"):
            self._require(operands, 1, op)
            dest = operands[0]
            width = self.operand_width(dest)
            old_cf = self.cpu.flags["CF"]
            value = self.get_value(dest, width)
            result = value + (1 if op == "INC" else -1)
            if op == "INC":
                self.cpu.update_add_flags(value, 1, result, width)
            else:
                self.cpu.update_sub_flags(value, 1, result, width)
            self.cpu.flags["CF"] = old_cf  # INC/DEC do not modify CF.
            self.set_value(dest, result, width)
            return None

        if op == "CMP":
            self._require(operands, 2, op)
            width = self.operand_width(operands[0], operands[1])
            a, b = self.get_value(operands[0], width), self.get_value(operands[1], width)
            self.cpu.update_sub_flags(a, b, a - b, width)
            return None

        if op == "TEST":
            self._require(operands, 2, op)
            width = self.operand_width(operands[0], operands[1])
            self.cpu.update_logic_flags(
                self.get_value(operands[0], width) & self.get_value(operands[1], width),
                width
            )
            return None

        if op in ("NOT", "NEG"):
            self._require(operands, 1, op)
            dest = operands[0]
            width = self.operand_width(dest)
            mask = (1 << width) - 1
            value = self.get_value(dest, width)
            if op == "NOT":
                result = (~value) & mask
            else:
                result = (-value) & mask
                self.cpu.update_sub_flags(0, value, result, width)
            self.set_value(dest, result, width)
            return None

        if op in ("MUL", "DIV"):
            self._require(operands, 1, op)
            src = operands[0]
            width = self.operand_width(src)
            value = self.get_value(src, width)
            if value == 0 and op == "DIV":
                raise ZeroDivisionError("DIV by zero")
            if width == 8:
                accumulator = self.cpu.get_register("AL")
                if op == "MUL":
                    result = accumulator * value
                    self.cpu.set_register("AX", result)
                    self.cpu.flags["CF"] = self.cpu.flags["OF"] = int((result >> 8) != 0)
                else:
                    dividend = self.cpu.get_register("AX")
                    quotient, remainder = divmod(dividend, value)
                    if quotient > 0xFF:
                        raise ValueError("DIV quotient overflow")
                    self.cpu.set_register("AL", quotient)
                    self.cpu.set_register("AH", remainder)
            else:
                accumulator = self.cpu.get_register("AX")
                if op == "MUL":
                    result = accumulator * value
                    self.cpu.set_register("AX", result & 0xFFFF)
                    self.cpu.set_register("DX", (result >> 16) & 0xFFFF)
                    self.cpu.flags["CF"] = self.cpu.flags["OF"] = int(self.cpu.get_register("DX") != 0)
                else:
                    dividend = (self.cpu.get_register("DX") << 16) | self.cpu.get_register("AX")
                    quotient, remainder = divmod(dividend, value)
                    if quotient > 0xFFFF:
                        raise ValueError("DIV quotient overflow")
                    self.cpu.set_register("AX", quotient)
                    self.cpu.set_register("DX", remainder)
            return None

        if op in ("SHL", "SAL", "SHR", "SAR", "ROL", "ROR"):
            self._require(operands, 2, op)
            dest, count_operand = operands
            width = self.operand_width(dest)
            bits = width
            mask = (1 << bits) - 1
            value = self.get_value(dest, width)
            count = self.get_value(count_operand) & 0x1F
            if count == 0:
                return None
            for _ in range(count):
                if op in ("SHL", "SAL"):
                    self.cpu.flags["CF"] = (value >> (bits - 1)) & 1
                    value = (value << 1) & mask
                elif op == "SHR":
                    self.cpu.flags["CF"] = value & 1
                    value >>= 1
                elif op == "SAR":
                    self.cpu.flags["CF"] = value & 1
                    sign = value & (1 << (bits - 1))
                    value = (value >> 1) | sign
                elif op == "ROL":
                    top = (value >> (bits - 1)) & 1
                    value = ((value << 1) | top) & mask
                    self.cpu.flags["CF"] = top
                elif op == "ROR":
                    low = value & 1
                    value = (value >> 1) | (low << (bits - 1))
                    self.cpu.flags["CF"] = low
            self.set_value(dest, value, width)
            if op in ("SHL", "SAL", "SHR", "SAR"):
                self.cpu.set_szp(value, width)
            if count == 1 and op in ("SHL", "SAL"):
                self.cpu.flags["OF"] = ((value >> (bits - 1)) & 1) ^ self.cpu.flags["CF"]
            return None

        if op in ("PUSH", "POP"):
            self._require(operands, 1, op)
            if op == "PUSH":
                self.cpu.push(self.get_value(operands[0], 16))
            else:
                self.set_value(operands[0], self.cpu.pop(), 16)
            return None

        if op == "JMP":
            return self._jump_target(operands, op)

        if op in ("JE", "JZ", "JNE", "JNZ", "JC", "JNC", "JO", "JNO",
                  "JS", "JNS", "JP", "JNP", "JA", "JAE", "JB", "JBE",
                  "JG", "JGE", "JL", "JLE"):
            f = self.cpu.flags
            conditions = {
                "JE": f["ZF"] == 1, "JZ": f["ZF"] == 1,
                "JNE": f["ZF"] == 0, "JNZ": f["ZF"] == 0,
                "JC": f["CF"] == 1, "JNC": f["CF"] == 0,
                "JO": f["OF"] == 1, "JNO": f["OF"] == 0,
                "JS": f["SF"] == 1, "JNS": f["SF"] == 0,
                "JP": f["PF"] == 1, "JNP": f["PF"] == 0,
                "JA": f["CF"] == 0 and f["ZF"] == 0,
                "JAE": f["CF"] == 0, "JB": f["CF"] == 1,
                "JBE": f["CF"] == 1 or f["ZF"] == 1,
                "JG": f["ZF"] == 0 and f["SF"] == f["OF"],
                "JGE": f["SF"] == f["OF"],
                "JL": f["SF"] != f["OF"],
                "JLE": f["ZF"] == 1 or f["SF"] != f["OF"]
            }
            self._require(operands, 1, op)
            return self._jump_target(operands, op) if conditions[op] else None

        if op == "LOOP":
            self._require(operands, 1, op)
            self.cpu.set_register("CX", self.cpu.get_register("CX") - 1)
            return self._jump_target(operands, op) if self.cpu.get_register("CX") != 0 else None

        if op == "JCXZ":
            self._require(operands, 1, op)
            return self._jump_target(operands, op) if self.cpu.get_register("CX") == 0 else None

        if op == "CALL":
            target = self._jump_target(operands, op)
            self.cpu.push((self.cpu.registers["IP"] + 1) & 0xFFFF)
            return target

        if op == "RET":
            self._require(operands, 0, op)
            return self.cpu.pop()

        if op == "CLC":
            self._require(operands, 0, op)
            self.cpu.flags["CF"] = 0
            return None
        if op == "STC":
            self._require(operands, 0, op)
            self.cpu.flags["CF"] = 1
            return None
        if op == "CMC":
            self._require(operands, 0, op)
            self.cpu.flags["CF"] ^= 1
            return None
        if op == "NOP":
            self._require(operands, 0, op)
            return None
        if op == "HLT":
            self._require(operands, 0, op)
            return "HALT"

        raise ValueError(f"Unknown or unsupported instruction: {op}")
