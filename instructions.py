"""Full 8086 Instruction Executor supporting 8/16-bit operands, addressing modes,
arithmetic/logic/shift/string/stack/branch instructions, I/O ports, and DOS INT 21h."""

import re


class InstructionExecutor:
    """Executes parsed 8086 assembly instructions against a CPU8086 instance."""

    def __init__(self, cpu):
        self.cpu = cpu
        self.program = []
        self.labels = {}
        self.variables = {}
        self.equ_table = {}

    def load_context(self, program=None, labels=None, variables=None, equ_table=None):
        self.program = program or []
        self.labels = labels or {}
        self.variables = variables or {}
        self.equ_table = equ_table or {}

    # ==================================================================
    # Operand parsing & resolution
    # ==================================================================
    def _parse_immediate(self, token):
        s = token.strip()
        if not s:
            raise ValueError("Empty operand")

        # Char literal `'A'` or `'AB'`
        if len(s) >= 3 and s[0] == s[-1] and s[0] in ("'", '"'):
            inner = s[1:-1]
            if len(inner) == 1:
                return ord(inner)
            if len(inner) == 2:
                return (ord(inner[0]) << 8) | ord(inner[1])
            raise ValueError(f"Character literal too long: {s}")

        upper = s.upper()
        if upper == "@DATA":
            return 0
        if upper == "$":
            return self.cpu.registers["IP"]
        if upper in self.equ_table:
            return self.equ_table[upper]
        if upper in self.labels:
            return self.labels[upper]

        sign = 1
        if upper[0] in ("+", "-"):
            if upper[0] == "-":
                sign = -1
            upper = upper[1:].strip()

        if upper.startswith("0X"):
            return sign * int(upper[2:], 16)
        if upper.startswith("0B") and upper != "0B":
            return sign * int(upper[2:], 2)
        if upper.endswith("H") and not self.cpu.is_valid_register(upper):
            return sign * int(upper[:-1], 16)
        if upper.endswith("B") and len(upper) > 1 and all(c in "01" for c in upper[:-1]):
            return sign * int(upper[:-1], 2)
        if upper.endswith(("O", "Q")) and len(upper) > 1:
            return sign * int(upper[:-1], 8)
        if upper.endswith("D") and upper[:-1].isdigit():
            return sign * int(upper[:-1], 10)
        return sign * int(upper, 10)

    def _parse_memory_operand(self, op):
        """Parse `[BX+SI+4]`, `BYTE PTR ES:[DI]`, `ARR[SI]`, or variable name `VAR`.

        Returns `(segment_name, offset, explicit_width_or_None)` or `None` if not memory.
        """
        s = op.strip()
        upper = s.upper()
        explicit_width = None

        for prefix, w in (("BYTE PTR ", 8), ("WORD PTR ", 16), ("DWORD PTR ", 16)):
            if upper.startswith(prefix):
                explicit_width = w
                s = s[len(prefix):].strip()
                upper = s.upper()
                break

        # Direct variable name without brackets: `VAR`
        if upper in self.variables:
            info = self.variables[upper]
            w = explicit_width or (info["size"] * 8)
            return ("DS", info["offset"] & 0xFFFF, w)

        # `VAR[expr]` -> `DS:[VAR + expr]`
        var_bracket = re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*)\s*\[(.+)\]$", upper)
        if var_bracket and var_bracket.group(1) not in ("CS", "DS", "SS", "ES"):
            base_name = var_bracket.group(1)
            inner = var_bracket.group(2)
            s = f"[{base_name} + {inner}]"
            upper = s.upper()

        # Optional segment override `ES:[...]`
        seg_override = None
        seg_match = re.match(r"^(CS|DS|SS|ES)\s*:\s*(\[.+\])$", upper)
        if seg_match:
            seg_override = seg_match.group(1)
            upper = seg_match.group(2)

        if not (upper.startswith("[") and upper.endswith("]")):
            return None

        expr = upper[1:-1].strip()
        if not expr:
            raise ValueError(f"Empty memory expression: {op}")

        # Tokenize + / - terms
        tokens = re.findall(r"[+-]?[^+-]+", expr.replace(" ", ""))
        offset = 0
        uses_bp = False
        for tok in tokens:
            sign = 1
            body = tok
            if body.startswith("+"):
                body = body[1:]
            elif body.startswith("-"):
                sign = -1
                body = body[1:]

            if self.cpu.is_valid_register(body):
                if body == "BP":
                    uses_bp = True
                offset += sign * self.cpu.get_register(body)
            elif body in self.variables:
                offset += sign * self.variables[body]["offset"]
                if explicit_width is None:
                    explicit_width = self.variables[body]["size"] * 8
            elif body in self.equ_table:
                offset += sign * self.equ_table[body]
            else:
                offset += sign * self._parse_immediate(body)

        segment = seg_override or ("SS" if uses_bp else "DS")
        return (segment, offset & 0xFFFF, explicit_width)

    def _infer_width(self, op1, op2=None):
        """Infer 8-bit or 16-bit operation width from operands."""
        for op in (op1, op2):
            if not op:
                continue
            upper = op.strip().upper()
            if upper.startswith("BYTE PTR "):
                return 8
            if upper.startswith("WORD PTR "):
                return 16
            if self.cpu.is_valid_register(upper):
                return self.cpu.get_register_width(upper)
        for op in (op1, op2):
            if not op:
                continue
            mem = self._parse_memory_operand(op)
            if mem and mem[2] is not None:
                return mem[2]
        return 16

    def _is_writable(self, op):
        upper = op.strip().upper()
        if self.cpu.is_valid_register(upper):
            return True
        if self._parse_memory_operand(op) is not None:
            return True
        return False

    def get_value(self, operand, width=None):
        """Read immediate, register, OFFSET, or memory value."""
        s = operand.strip()
        upper = s.upper()

        if upper.startswith("OFFSET "):
            sym = upper[7:].strip()
            if sym in self.variables:
                return self.variables[sym]["offset"] & 0xFFFF
            if sym in self.labels:
                return self.labels[sym] & 0xFFFF
            if sym in self.equ_table:
                return self.equ_table[sym] & 0xFFFF
            raise ValueError(f"Unknown symbol for OFFSET: {sym}")

        if upper.startswith("SEG "):
            return 0

        if self.cpu.is_valid_register(upper):
            return self.cpu.get_register(upper)

        mem = self._parse_memory_operand(s)
        if mem is not None:
            seg, off, mem_w = mem
            w = width or mem_w or 16
            phys = self.cpu.physical_address(seg, off)
            return self.cpu.read_byte(phys) if w == 8 else self.cpu.read_word(phys)

        try:
            val = self._parse_immediate(s)
            mask = 0xFF if width == 8 else 0xFFFF
            return val & mask
        except ValueError as err:
            raise ValueError(f"Invalid operand: {operand}") from err

    def set_value(self, operand, value, width=None):
        """Write value into register or memory operand."""
        s = operand.strip()
        upper = s.upper()
        if self.cpu.is_valid_register(upper):
            self.cpu.set_register(upper, value)
            return

        mem = self._parse_memory_operand(s)
        if mem is not None:
            seg, off, mem_w = mem
            w = width or mem_w or 16
            phys = self.cpu.physical_address(seg, off)
            if w == 8:
                self.cpu.write_byte(phys, value)
            else:
                self.cpu.write_word(phys, value)
            return

        raise ValueError(f"Invalid destination operand: {operand}")

    def _record_alu(self, op_name, width, a, b, result, notes=""):
        mask = 0xFF if width == 8 else 0xFFFF
        self.cpu.last_alu_detail = {
            "op": op_name,
            "width": width,
            "a": a & mask,
            "b": None if b is None else (b & mask),
            "result": result & mask,
            "raw_result": result,
            "flags": dict(self.cpu.flags),
            "notes": notes,
        }

    def _resolve_branch_target(self, operand):
        s = operand.strip().upper()
        for qual in ("SHORT ", "NEAR PTR ", "FAR PTR "):
            if s.startswith(qual):
                s = s[len(qual):].strip()
                break
        if s == "$":
            return self.cpu.registers["IP"]
        if s in self.labels:
            return self.labels[s]
        if self.cpu.is_valid_register(s) or self._parse_memory_operand(s) is not None:
            return self.get_value(s, 16)
        return self._parse_immediate(s)

    # ==================================================================
    # Data Transfer
    # ==================================================================
    def mov(self, operands):
        if len(operands) != 2:
            raise ValueError("MOV requires 2 operands")
        dst, src = operands
        if not self._is_writable(dst):
            raise ValueError(f"Invalid destination operand: {dst}")
        if self._parse_memory_operand(dst) and self._parse_memory_operand(src):
            raise ValueError("MOV cannot transfer memory-to-memory directly")
        w = self._infer_width(dst, src)
        val = self.get_value(src, w)
        self.set_value(dst, val, w)
        return f"MOV {dst}, {src}"

    def xchg(self, operands):
        if len(operands) != 2:
            raise ValueError("XCHG requires 2 operands")
        a, b = operands
        if not (self._is_writable(a) and self._is_writable(b)):
            raise ValueError("XCHG operands must be registers or memory")
        w = self._infer_width(a, b)
        va = self.get_value(a, w)
        vb = self.get_value(b, w)
        self.set_value(a, vb, w)
        self.set_value(b, va, w)
        return f"XCHG {a}, {b}"

    def lea(self, operands):
        if len(operands) != 2:
            raise ValueError("LEA requires 2 operands")
        dst, src = operands
        mem = self._parse_memory_operand(src)
        if mem is None:
            raise ValueError(f"LEA source must be memory expression: {src}")
        _, offset, _ = mem
        self.set_value(dst, offset, 16)
        return f"LEA {dst}, {src}"

    def lds_les(self, seg_reg, operands):
        if len(operands) != 2:
            raise ValueError(f"L{seg_reg[0]}S requires 2 operands")
        dst, src = operands
        mem = self._parse_memory_operand(src)
        if mem is None:
            raise ValueError(f"Source must be memory operand: {src}")
        phys = self.cpu.physical_address(mem[0], mem[1])
        off = self.cpu.read_word(phys)
        seg = self.cpu.read_word(phys + 2)
        self.set_value(dst, off, 16)
        self.cpu.set_register(seg_reg, seg)
        return f"L{seg_reg[0]}S {dst}, {src}"

    def push(self, operands):
        if len(operands) != 1:
            raise ValueError("PUSH requires 1 operand")
        val = self.get_value(operands[0], 16)
        self.cpu.push_word(val)
        return f"PUSH {operands[0]}"

    def pop(self, operands):
        if len(operands) != 1:
            raise ValueError("POP requires 1 operand")
        val = self.cpu.pop_word()
        self.set_value(operands[0], val, 16)
        return f"POP {operands[0]}"

    def pusha(self):
        sp_before = self.cpu.get_register("SP")
        for r in ("AX", "CX", "DX", "BX"):
            self.cpu.push_word(self.cpu.get_register(r))
        self.cpu.push_word(sp_before)
        for r in ("BP", "SI", "DI"):
            self.cpu.push_word(self.cpu.get_register(r))
        return "PUSHA"

    def popa(self):
        for r in ("DI", "SI", "BP"):
            self.cpu.set_register(r, self.cpu.pop_word())
        self.cpu.pop_word()  # discard SP
        for r in ("BX", "DX", "CX", "AX"):
            self.cpu.set_register(r, self.cpu.pop_word())
        return "POPA"

    def xlat(self):
        bx = self.cpu.get_register("BX")
        al = self.cpu.get_register("AL")
        phys = self.cpu.physical_address("DS", (bx + al) & 0xFFFF)
        self.cpu.set_register("AL", self.cpu.read_byte(phys))
        return "XLAT"

    def in_instr(self, operands):
        if len(operands) != 2:
            raise ValueError("IN requires 2 operands")
        dst, port_op = operands
        w = self._infer_width(dst)
        port = self.get_value(port_op, 16) & 0xFF
        val = self.cpu.ports[port]
        if w == 16:
            val = val | (self.cpu.ports[(port + 1) & 0xFF] << 8)
        self.set_value(dst, val, w)
        return f"IN {dst}, {port_op}"

    def out_instr(self, operands):
        if len(operands) != 2:
            raise ValueError("OUT requires 2 operands")
        port_op, src = operands
        w = self._infer_width(src)
        port = self.get_value(port_op, 16) & 0xFF
        val = self.get_value(src, w)
        self.cpu.ports[port] = val & 0xFF
        if w == 16:
            self.cpu.ports[(port + 1) & 0xFF] = (val >> 8) & 0xFF
        return f"OUT {port_op}, {src}"

    # ==================================================================
    # Arithmetic
    # ==================================================================
    def _add_like(self, name, operands, with_carry=False):
        if len(operands) != 2:
            raise ValueError(f"{name} requires 2 operands")
        dst, src = operands
        w = self._infer_width(dst, src)
        mask = 0xFF if w == 8 else 0xFFFF
        a = self.get_value(dst, w)
        b = self.get_value(src, w)
        cin = self.cpu.flags["CF"] if with_carry else 0
        raw = a + b + cin
        res = raw & mask
        self.set_value(dst, res, w)
        self.cpu.update_add_flags(a, b, cin, raw, width=w, update_cf=True)
        self._record_alu(name, w, a, b, res, f"Carry in={cin}, raw={raw}")
        return f"{name} {dst}, {src}"

    def _sub_like(self, name, operands, with_borrow=False, store=True):
        if len(operands) != 2:
            raise ValueError(f"{name} requires 2 operands")
        dst, src = operands
        w = self._infer_width(dst, src)
        mask = 0xFF if w == 8 else 0xFFFF
        a = self.get_value(dst, w)
        b = self.get_value(src, w)
        bin_val = self.cpu.flags["CF"] if with_borrow else 0
        raw = a - b - bin_val
        res = raw & mask
        if store:
            self.set_value(dst, res, w)
        self.cpu.update_sub_flags(a, b, bin_val, raw, width=w, update_cf=True)
        self._record_alu(name, w, a, b, res, f"Borrow in={bin_val}, diff={raw}")
        return f"{name} {dst}, {src}"

    def inc(self, operands):
        if len(operands) != 1:
            raise ValueError("INC requires 1 operand")
        dst = operands[0]
        w = self._infer_width(dst)
        mask = 0xFF if w == 8 else 0xFFFF
        a = self.get_value(dst, w)
        raw = a + 1
        res = raw & mask
        self.set_value(dst, res, w)
        self.cpu.update_add_flags(a, 1, 0, raw, width=w, update_cf=False)
        self._record_alu("INC", w, a, 1, res, "CF preserved per 8086 spec")
        return f"INC {dst}"

    def dec(self, operands):
        if len(operands) != 1:
            raise ValueError("DEC requires 1 operand")
        dst = operands[0]
        w = self._infer_width(dst)
        mask = 0xFF if w == 8 else 0xFFFF
        a = self.get_value(dst, w)
        raw = a - 1
        res = raw & mask
        self.set_value(dst, res, w)
        self.cpu.update_sub_flags(a, 1, 0, raw, width=w, update_cf=False)
        self._record_alu("DEC", w, a, 1, res, "CF preserved per 8086 spec")
        return f"DEC {dst}"

    def neg(self, operands):
        if len(operands) != 1:
            raise ValueError("NEG requires 1 operand")
        dst = operands[0]
        w = self._infer_width(dst)
        mask = 0xFF if w == 8 else 0xFFFF
        a = self.get_value(dst, w)
        raw = 0 - a
        res = raw & mask
        self.set_value(dst, res, w)
        self.cpu.update_sub_flags(0, a, 0, raw, width=w, update_cf=True)
        self.cpu.set_flag("CF", 0 if a == 0 else 1)
        self._record_alu("NEG", w, 0, a, res, "Two's complement negation")
        return f"NEG {dst}"

    @staticmethod
    def _to_signed(val, width):
        if width == 8:
            return val - 256 if (val & 0x80) else val
        return val - 65536 if (val & 0x8000) else val

    def mul(self, operands, signed=False):
        if len(operands) != 1:
            raise ValueError(f"{'IMUL' if signed else 'MUL'} requires 1 operand")
        src = operands[0]
        w = self._infer_width(src)
        b_raw = self.get_value(src, w)
        if w == 8:
            a_raw = self.cpu.get_register("AL")
            a = self._to_signed(a_raw, 8) if signed else a_raw
            b = self._to_signed(b_raw, 8) if signed else b_raw
            prod = a * b
            self.cpu.set_register("AX", prod & 0xFFFF)
            if signed:
                overflow = not (-128 <= prod <= 127)
            else:
                overflow = (prod >> 8) != 0
            self.cpu.set_flag("CF", 1 if overflow else 0)
            self.cpu.set_flag("OF", 1 if overflow else 0)
            self._record_alu("IMUL" if signed else "MUL", 16, a_raw, b_raw, prod & 0xFFFF, "AX = AL * src")
        else:
            a_raw = self.cpu.get_register("AX")
            a = self._to_signed(a_raw, 16) if signed else a_raw
            b = self._to_signed(b_raw, 16) if signed else b_raw
            prod = a * b
            lo = prod & 0xFFFF
            hi = (prod >> 16) & 0xFFFF
            self.cpu.set_register("AX", lo)
            self.cpu.set_register("DX", hi)
            if signed:
                overflow = not (-32768 <= prod <= 32767)
            else:
                overflow = hi != 0
            self.cpu.set_flag("CF", 1 if overflow else 0)
            self.cpu.set_flag("OF", 1 if overflow else 0)
            self._record_alu("IMUL" if signed else "MUL", 16, a_raw, b_raw, lo, f"DX:AX = {hi:04X}:{lo:04X}")
        return f"{'IMUL' if signed else 'MUL'} {src}"

    def div(self, operands, signed=False):
        if len(operands) != 1:
            raise ValueError(f"{'IDIV' if signed else 'DIV'} requires 1 operand")
        src = operands[0]
        w = self._infer_width(src)
        d_raw = self.get_value(src, w)
        d = self._to_signed(d_raw, w) if signed else d_raw
        if d == 0:
            raise ZeroDivisionError("Divide error (INT 0): division by zero")

        if w == 8:
            num_raw = self.cpu.get_register("AX")
            num = self._to_signed(num_raw, 16) if signed else num_raw
            if signed:
                q = int(num / d)
                r = num - q * d
                if not (-128 <= q <= 127):
                    raise OverflowError("IDIV 8-bit quotient overflow")
            else:
                q, r = num // d, num % d
                if q > 0xFF:
                    raise OverflowError("DIV 8-bit quotient overflow")
            self.cpu.set_register("AL", q & 0xFF)
            self.cpu.set_register("AH", r & 0xFF)
            self._record_alu("IDIV" if signed else "DIV", 8, num_raw, d_raw, q & 0xFF, f"Quotient AL={q & 0xFF}, Rem AH={r & 0xFF}")
        else:
            dx = self.cpu.get_register("DX")
            ax = self.cpu.get_register("AX")
            num_raw = (dx << 16) | ax
            num = (num_raw - 0x100000000) if (signed and (num_raw & 0x80000000)) else num_raw
            if signed:
                q = int(num / d)
                r = num - q * d
                if not (-32768 <= q <= 32767):
                    raise OverflowError("IDIV 16-bit quotient overflow")
            else:
                q, r = num // d, num % d
                if q > 0xFFFF:
                    raise OverflowError("DIV 16-bit quotient overflow")
            self.cpu.set_register("AX", q & 0xFFFF)
            self.cpu.set_register("DX", r & 0xFFFF)
            self._record_alu("IDIV" if signed else "DIV", 16, ax, d_raw, q & 0xFFFF, f"Quotient AX={q & 0xFFFF}, Rem DX={r & 0xFFFF}")
        return f"{'IDIV' if signed else 'DIV'} {src}"

    def cbw(self):
        al = self.cpu.get_register("AL")
        self.cpu.set_register("AH", 0xFF if (al & 0x80) else 0x00)
        return "CBW"

    def cwd(self):
        ax = self.cpu.get_register("AX")
        self.cpu.set_register("DX", 0xFFFF if (ax & 0x8000) else 0x0000)
        return "CWD"

    def daa(self):
        al = self.cpu.get_register("AL")
        old_al = al
        old_cf = self.cpu.flags["CF"]
        cf = 0
        if (al & 0x0F) > 9 or self.cpu.flags["AF"]:
            al = (al + 6) & 0xFF
            cf = 1 if (old_cf or (old_al + 6) > 0xFF) else 0
            self.cpu.set_flag("AF", 1)
        else:
            self.cpu.set_flag("AF", 0)
        if old_al > 0x99 or old_cf:
            al = (al + 0x60) & 0xFF
            cf = 1
        self.cpu.set_register("AL", al)
        self.cpu.set_flag("CF", cf)
        self.cpu.update_flags(al, width=8)
        return "DAA"

    def das(self):
        al = self.cpu.get_register("AL")
        old_al = al
        old_cf = self.cpu.flags["CF"]
        cf = 0
        if (al & 0x0F) > 9 or self.cpu.flags["AF"]:
            al = (al - 6) & 0xFF
            cf = 1 if (old_cf or old_al < 6) else 0
            self.cpu.set_flag("AF", 1)
        else:
            self.cpu.set_flag("AF", 0)
        if old_al > 0x99 or old_cf:
            al = (al - 0x60) & 0xFF
            cf = 1
        self.cpu.set_register("AL", al)
        self.cpu.set_flag("CF", cf)
        self.cpu.update_flags(al, width=8)
        return "DAS"

    def aaa(self):
        al = self.cpu.get_register("AL")
        if (al & 0x0F) > 9 or self.cpu.flags["AF"]:
            self.cpu.set_register("AX", (self.cpu.get_register("AX") + 0x0106) & 0xFFFF)
            self.cpu.set_flag("AF", 1)
            self.cpu.set_flag("CF", 1)
        else:
            self.cpu.set_flag("AF", 0)
            self.cpu.set_flag("CF", 0)
        self.cpu.set_register("AL", self.cpu.get_register("AL") & 0x0F)
        return "AAA"

    def aas(self):
        al = self.cpu.get_register("AL")
        if (al & 0x0F) > 9 or self.cpu.flags["AF"]:
            self.cpu.set_register("AX", (self.cpu.get_register("AX") - 6) & 0xFFFF)
            self.cpu.set_register("AH", (self.cpu.get_register("AH") - 1) & 0xFF)
            self.cpu.set_flag("AF", 1)
            self.cpu.set_flag("CF", 1)
        else:
            self.cpu.set_flag("AF", 0)
            self.cpu.set_flag("CF", 0)
        self.cpu.set_register("AL", self.cpu.get_register("AL") & 0x0F)
        return "AAS"

    def aam(self, operands):
        base = self.get_value(operands[0], 8) if operands else 10
        if base == 0:
            raise ZeroDivisionError("AAM base cannot be zero")
        al = self.cpu.get_register("AL")
        self.cpu.set_register("AH", al // base)
        self.cpu.set_register("AL", al % base)
        self.cpu.update_flags(self.cpu.get_register("AL"), width=8)
        return "AAM"

    def aad(self, operands):
        base = self.get_value(operands[0], 8) if operands else 10
        al = self.cpu.get_register("AL")
        ah = self.cpu.get_register("AH")
        res = (al + ah * base) & 0xFF
        self.cpu.set_register("AL", res)
        self.cpu.set_register("AH", 0)
        self.cpu.update_flags(res, width=8)
        return "AAD"

    # ==================================================================
    # Logic, Shift, Rotate
    # ==================================================================
    def _logic_binary(self, name, operands, fn, store=True):
        if len(operands) != 2:
            raise ValueError(f"{name} requires 2 operands")
        dst, src = operands
        w = self._infer_width(dst, src)
        mask = 0xFF if w == 8 else 0xFFFF
        a = self.get_value(dst, w)
        b = self.get_value(src, w)
        res = fn(a, b) & mask
        if store:
            self.set_value(dst, res, w)
        self.cpu.update_logic_flags(res, width=w)
        self._record_alu(name, w, a, b, res)
        return f"{name} {dst}, {src}"

    def not_instr(self, operands):
        if len(operands) != 1:
            raise ValueError("NOT requires 1 operand")
        dst = operands[0]
        w = self._infer_width(dst)
        mask = 0xFF if w == 8 else 0xFFFF
        a = self.get_value(dst, w)
        res = (~a) & mask
        self.set_value(dst, res, w)
        self._record_alu("NOT", w, a, None, res, "Flags unchanged per 8086 spec")
        return f"NOT {dst}"

    def _shift_rotate(self, name, operands):
        if len(operands) != 2:
            raise ValueError(f"{name} requires 2 operands")
        dst, count_op = operands
        w = self._infer_width(dst)
        mask = 0xFF if w == 8 else 0xFFFF
        sign_bit = 0x80 if w == 8 else 0x8000
        val = self.get_value(dst, w)
        count = self.get_value(count_op, 8) & 0x1F
        if count == 0:
            return f"{name} {dst}, {count_op}"

        orig = val
        cf = self.cpu.flags["CF"]
        for _ in range(count):
            if name in ("SHL", "SAL"):
                cf = 1 if (val & sign_bit) else 0
                val = (val << 1) & mask
            elif name == "SHR":
                cf = val & 1
                val = val >> 1
            elif name == "SAR":
                cf = val & 1
                msb = val & sign_bit
                val = (val >> 1) | msb
            elif name == "ROL":
                cf = 1 if (val & sign_bit) else 0
                val = ((val << 1) | cf) & mask
            elif name == "ROR":
                cf = val & 1
                val = (val >> 1) | (sign_bit if cf else 0)
            elif name == "RCL":
                new_cf = 1 if (val & sign_bit) else 0
                val = ((val << 1) | cf) & mask
                cf = new_cf
            elif name == "RCR":
                new_cf = val & 1
                val = (val >> 1) | (sign_bit if cf else 0)
                cf = new_cf

        self.set_value(dst, val, w)
        self.cpu.set_flag("CF", cf)
        if name in ("SHL", "SAL", "SHR", "SAR"):
            self.cpu.update_flags(val, width=w)
        if count == 1:
            if name in ("SHL", "SAL", "ROL", "RCL"):
                self.cpu.set_flag("OF", ((1 if (val & sign_bit) else 0) ^ cf))
            elif name == "SHR":
                self.cpu.set_flag("OF", 1 if (orig & sign_bit) else 0)
            elif name == "SAR":
                self.cpu.set_flag("OF", 0)
            elif name in ("ROR", "RCR"):
                b1 = 1 if (val & sign_bit) else 0
                b2 = 1 if (val & (sign_bit >> 1)) else 0
                self.cpu.set_flag("OF", b1 ^ b2)

        self._record_alu(name, w, orig, count, val, f"Shifted/rotated by {count} bit(s)")
        return f"{name} {dst}, {count_op}"

    # ==================================================================
    # String instructions
    # ==================================================================
    def _string_step(self, name, prefix=None):
        is_word = name.endswith("W")
        step = (2 if is_word else 1) * (-1 if self.cpu.flags["DF"] else 1)
        count = self.cpu.get_register("CX") if prefix else 1
        max_iters = 65536
        done = 0

        while done < count and done < max_iters:
            si = self.cpu.get_register("SI")
            di = self.cpu.get_register("DI")
            ds_phys = self.cpu.physical_address("DS", si)
            es_phys = self.cpu.physical_address("ES", di)

            if name in ("MOVSB", "MOVSW"):
                if is_word:
                    self.cpu.write_word(es_phys, self.cpu.read_word(ds_phys))
                else:
                    self.cpu.write_byte(es_phys, self.cpu.read_byte(ds_phys))
                self.cpu.set_register("SI", si + step)
                self.cpu.set_register("DI", di + step)
            elif name in ("STOSB", "STOSW"):
                if is_word:
                    self.cpu.write_word(es_phys, self.cpu.get_register("AX"))
                else:
                    self.cpu.write_byte(es_phys, self.cpu.get_register("AL"))
                self.cpu.set_register("DI", di + step)
            elif name in ("LODSB", "LODSW"):
                if is_word:
                    self.cpu.set_register("AX", self.cpu.read_word(ds_phys))
                else:
                    self.cpu.set_register("AL", self.cpu.read_byte(ds_phys))
                self.cpu.set_register("SI", si + step)
            elif name in ("CMPSB", "CMPSW"):
                w = 16 if is_word else 8
                a = self.cpu.read_word(ds_phys) if is_word else self.cpu.read_byte(ds_phys)
                b = self.cpu.read_word(es_phys) if is_word else self.cpu.read_byte(es_phys)
                self.cpu.update_sub_flags(a, b, 0, a - b, width=w)
                self.cpu.set_register("SI", si + step)
                self.cpu.set_register("DI", di + step)
            elif name in ("SCASB", "SCASW"):
                w = 16 if is_word else 8
                a = self.cpu.get_register("AX" if is_word else "AL")
                b = self.cpu.read_word(es_phys) if is_word else self.cpu.read_byte(es_phys)
                self.cpu.update_sub_flags(a, b, 0, a - b, width=w)
                self.cpu.set_register("DI", di + step)

            done += 1
            if prefix:
                cx = (self.cpu.get_register("CX") - 1) & 0xFFFF
                self.cpu.set_register("CX", cx)
                if name in ("CMPSB", "CMPSW", "SCASB", "SCASW"):
                    if prefix in ("REPE", "REPZ") and self.cpu.flags["ZF"] == 0:
                        break
                    if prefix in ("REPNE", "REPNZ") and self.cpu.flags["ZF"] == 1:
                        break
                if cx == 0:
                    break

        return f"{prefix + ' ' if prefix else ''}{name}"

    # ==================================================================
    # Interrupts
    # ==================================================================
    def _interrupt(self, operands):
        if len(operands) != 1:
            raise ValueError("INT requires 1 operand")
        num = self.get_value(operands[0], 8) & 0xFF

        if num == 0x03:
            return ("INT 3", "BREAKPOINT")

        if num == 0x20:
            self.cpu.halted = True
            self.cpu.exit_code = 0
            return ("INT 20H (Program Terminated)", "HALT")

        if num == 0x10:
            ah = self.cpu.get_register("AH")
            if ah == 0x0E:
                ch = chr(self.cpu.get_register("AL"))
                self.cpu.console_output += ch
                return (f"INT 10H (Teletype '{ch}')", "OK")
            return (f"INT 10H (AH={ah:02X}H)", "OK")

        if num == 0x21:
            ah = self.cpu.get_register("AH")
            if ah == 0x01:
                if not self.cpu.input_buffer:
                    self.cpu.waiting_for_input = {"mode": "char", "echo": True}
                    return ("INT 21H AH=01H (Waiting for key input...)", "WAIT_INPUT")
                ch = self.cpu.input_buffer.pop(0)
                self.cpu.set_register("AL", ord(ch))
                self.cpu.console_output += ch
                return (f"INT 21H AH=01H (Read '{ch}')", "OK")

            if ah in (0x07, 0x08):
                if not self.cpu.input_buffer:
                    self.cpu.waiting_for_input = {"mode": "char", "echo": False}
                    return (f"INT 21H AH={ah:02X}H (Waiting for key input...)", "WAIT_INPUT")
                ch = self.cpu.input_buffer.pop(0)
                self.cpu.set_register("AL", ord(ch))
                return (f"INT 21H AH={ah:02X}H (Read char)", "OK")

            if ah == 0x02:
                dl = self.cpu.get_register("DL")
                ch = chr(dl)
                self.cpu.console_output += ch
                self.cpu.set_register("AL", dl)
                return (f"INT 21H AH=02H (Print {repr(ch)})", "OK")

            if ah == 0x06:
                dl = self.cpu.get_register("DL")
                if dl == 0xFF:
                    if self.cpu.input_buffer:
                        ch = self.cpu.input_buffer.pop(0)
                        self.cpu.set_register("AL", ord(ch))
                        self.cpu.set_flag("ZF", 0)
                    else:
                        self.cpu.set_flag("ZF", 1)
                    return ("INT 21H AH=06H (Direct Input)", "OK")
                ch = chr(dl)
                self.cpu.console_output += ch
                return (f"INT 21H AH=06H (Print {repr(ch)})", "OK")

            if ah == 0x09:
                dx = self.cpu.get_register("DX")
                chars = []
                for i in range(4096):
                    phys = self.cpu.physical_address("DS", (dx + i) & 0xFFFF)
                    b = self.cpu.read_byte(phys)
                    if b == ord("$"):
                        break
                    chars.append(chr(b))
                text = "".join(chars)
                self.cpu.console_output += text
                return (f"INT 21H AH=09H (Print string: {repr(text[:32])})", "OK")

            if ah == 0x0A:
                if not self.cpu.input_buffer:
                    self.cpu.waiting_for_input = {"mode": "line", "echo": True}
                    return ("INT 21H AH=0AH (Waiting for line input...)", "WAIT_INPUT")
                line_chars = []
                while self.cpu.input_buffer:
                    ch = self.cpu.input_buffer.pop(0)
                    if ch in ("\n", "\r"):
                        break
                    line_chars.append(ch)
                dx = self.cpu.get_register("DX")
                max_len = self.cpu.read_byte(self.cpu.physical_address("DS", dx))
                if max_len == 0:
                    max_len = 80
                usable = line_chars[: max(0, max_len - 1)]
                self.cpu.write_byte(self.cpu.physical_address("DS", (dx + 1) & 0xFFFF), len(usable))
                for idx, ch in enumerate(usable):
                    self.cpu.write_byte(self.cpu.physical_address("DS", (dx + 2 + idx) & 0xFFFF), ord(ch))
                self.cpu.write_byte(self.cpu.physical_address("DS", (dx + 2 + len(usable)) & 0xFFFF), 0x0D)
                self.cpu.console_output += "".join(usable) + "\n"
                return (f"INT 21H AH=0AH (Read line {len(usable)} chars)", "OK")

            if ah == 0x4C:
                code = self.cpu.get_register("AL")
                self.cpu.halted = True
                self.cpu.exit_code = code
                return (f"INT 21H AH=4CH (Exit code {code})", "HALT")

            return (f"INT 21H (AH={ah:02X}H)", "OK")

        return (f"INT {num:02X}H", "OK")

    # ==================================================================
    # Branch Evaluation
    # ==================================================================
    def _condition_met(self, instr):
        f = self.cpu.flags
        cx = self.cpu.get_register("CX")
        table = {
            "JMP": True,
            "JE": f["ZF"] == 1,
            "JZ": f["ZF"] == 1,
            "JNE": f["ZF"] == 0,
            "JNZ": f["ZF"] == 0,
            "JG": f["ZF"] == 0 and f["SF"] == f["OF"],
            "JNLE": f["ZF"] == 0 and f["SF"] == f["OF"],
            "JGE": f["SF"] == f["OF"],
            "JNL": f["SF"] == f["OF"],
            "JL": f["SF"] != f["OF"],
            "JNGE": f["SF"] != f["OF"],
            "JLE": f["ZF"] == 1 or f["SF"] != f["OF"],
            "JNG": f["ZF"] == 1 or f["SF"] != f["OF"],
            "JA": f["CF"] == 0 and f["ZF"] == 0,
            "JNBE": f["CF"] == 0 and f["ZF"] == 0,
            "JAE": f["CF"] == 0,
            "JNB": f["CF"] == 0,
            "JNC": f["CF"] == 0,
            "JB": f["CF"] == 1,
            "JNAE": f["CF"] == 1,
            "JC": f["CF"] == 1,
            "JBE": f["CF"] == 1 or f["ZF"] == 1,
            "JNA": f["CF"] == 1 or f["ZF"] == 1,
            "JS": f["SF"] == 1,
            "JNS": f["SF"] == 0,
            "JO": f["OF"] == 1,
            "JNO": f["OF"] == 0,
            "JP": f["PF"] == 1,
            "JPE": f["PF"] == 1,
            "JNP": f["PF"] == 0,
            "JPO": f["PF"] == 0,
            "JCXZ": cx == 0,
        }
        return table.get(instr, False)

    # ==================================================================
    # Unified Execution Entry Points
    # ==================================================================
    def execute_step(self, current_index, item):
        """Execute a parsed instruction item and return structured metadata."""
        instruction = item["instruction"].upper()
        operands = item.get("operands", [])
        prefix = item.get("prefix")
        next_ip = current_index + 1
        status = "OK"
        jumped = False
        summary = ""
        datapath = ["CU", "IP"]

        if instruction == "MOV":
            summary = self.mov(operands)
            datapath += ["REG", "BUS"]
        elif instruction == "XCHG":
            summary = self.xchg(operands)
            datapath += ["REG", "BUS"]
        elif instruction == "LEA":
            summary = self.lea(operands)
            datapath += ["REG", "BUS"]
        elif instruction == "LDS":
            summary = self.lds_les("DS", operands)
            datapath += ["REG", "MEM", "BUS"]
        elif instruction == "LES":
            summary = self.lds_les("ES", operands)
            datapath += ["REG", "MEM", "BUS"]
        elif instruction == "PUSH":
            summary = self.push(operands)
            datapath += ["REG", "STACK", "MEM"]
        elif instruction == "POP":
            summary = self.pop(operands)
            datapath += ["REG", "STACK", "MEM"]
        elif instruction == "PUSHF":
            self.cpu.push_word(self.cpu.get_flags_word())
            summary = "PUSHF"
            datapath += ["FLAGS", "STACK", "MEM"]
        elif instruction == "POPF":
            self.cpu.set_flags_word(self.cpu.pop_word())
            summary = "POPF"
            datapath += ["FLAGS", "STACK", "MEM"]
        elif instruction == "PUSHA":
            summary = self.pusha()
            datapath += ["REG", "STACK", "MEM"]
        elif instruction == "POPA":
            summary = self.popa()
            datapath += ["REG", "STACK", "MEM"]
        elif instruction == "LAHF":
            self.cpu.set_register("AH", self.cpu.get_flags_word() & 0xFF)
            summary = "LAHF"
            datapath += ["FLAGS", "REG"]
        elif instruction == "SAHF":
            word = (self.cpu.get_flags_word() & 0xFF00) | self.cpu.get_register("AH")
            self.cpu.set_flags_word(word)
            summary = "SAHF"
            datapath += ["REG", "FLAGS"]
        elif instruction in ("XLAT", "XLATB"):
            summary = self.xlat()
            datapath += ["REG", "MEM"]
        elif instruction == "IN":
            summary = self.in_instr(operands)
            datapath += ["IO", "REG"]
        elif instruction == "OUT":
            summary = self.out_instr(operands)
            datapath += ["REG", "IO"]

        # Arithmetic
        elif instruction == "ADD":
            summary = self._add_like("ADD", operands, with_carry=False)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "ADC":
            summary = self._add_like("ADC", operands, with_carry=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "SUB":
            summary = self._sub_like("SUB", operands, with_borrow=False, store=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "SBB":
            summary = self._sub_like("SBB", operands, with_borrow=True, store=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "CMP":
            summary = self._sub_like("CMP", operands, with_borrow=False, store=False)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "INC":
            summary = self.inc(operands)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "DEC":
            summary = self.dec(operands)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "NEG":
            summary = self.neg(operands)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "MUL":
            summary = self.mul(operands, signed=False)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "IMUL":
            summary = self.mul(operands, signed=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "DIV":
            summary = self.div(operands, signed=False)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "IDIV":
            summary = self.div(operands, signed=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "CBW":
            summary = self.cbw()
            datapath += ["REG", "ALU"]
        elif instruction == "CWD":
            summary = self.cwd()
            datapath += ["REG", "ALU"]
        elif instruction == "DAA":
            summary = self.daa()
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "DAS":
            summary = self.das()
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "AAA":
            summary = self.aaa()
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "AAS":
            summary = self.aas()
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "AAM":
            summary = self.aam(operands)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "AAD":
            summary = self.aad(operands)
            datapath += ["REG", "ALU", "FLAGS"]

        # Logic / Shifts
        elif instruction == "AND":
            summary = self._logic_binary("AND", operands, lambda a, b: a & b, store=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "OR":
            summary = self._logic_binary("OR", operands, lambda a, b: a | b, store=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "XOR":
            summary = self._logic_binary("XOR", operands, lambda a, b: a ^ b, store=True)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "TEST":
            summary = self._logic_binary("TEST", operands, lambda a, b: a & b, store=False)
            datapath += ["REG", "ALU", "FLAGS"]
        elif instruction == "NOT":
            summary = self.not_instr(operands)
            datapath += ["REG", "ALU"]
        elif instruction in ("SHL", "SAL", "SHR", "SAR", "ROL", "ROR", "RCL", "RCR"):
            summary = self._shift_rotate(instruction, operands)
            datapath += ["REG", "ALU", "FLAGS"]

        # Branches & Loops & Subroutines
        elif instruction in (
            "JMP", "JE", "JZ", "JNE", "JNZ", "JG", "JNLE", "JGE", "JNL",
            "JL", "JNGE", "JLE", "JNG", "JA", "JNBE", "JAE", "JNB", "JNC",
            "JB", "JNAE", "JC", "JBE", "JNA", "JS", "JNS", "JO", "JNO",
            "JP", "JPE", "JNP", "JPO", "JCXZ",
        ):
            if len(operands) != 1:
                raise ValueError(f"{instruction} requires 1 operand")
            taken = self._condition_met(instruction)
            if taken:
                next_ip = self._resolve_branch_target(operands[0])
                jumped = True
            summary = f"{instruction} {operands[0]} ({'taken' if taken else 'not taken'})"
            datapath += ["FLAGS", "BUS"]

        elif instruction in ("LOOP", "LOOPE", "LOOPZ", "LOOPNE", "LOOPNZ"):
            if len(operands) != 1:
                raise ValueError(f"{instruction} requires 1 operand")
            cx = (self.cpu.get_register("CX") - 1) & 0xFFFF
            self.cpu.set_register("CX", cx)
            taken = cx != 0
            if instruction in ("LOOPE", "LOOPZ"):
                taken = taken and (self.cpu.flags["ZF"] == 1)
            elif instruction in ("LOOPNE", "LOOPNZ"):
                taken = taken and (self.cpu.flags["ZF"] == 0)
            if taken:
                next_ip = self._resolve_branch_target(operands[0])
                jumped = True
            summary = f"{instruction} {operands[0]} (CX={cx}, {'loop' if taken else 'exit'})"
            datapath += ["REG", "ALU", "BUS"]

        elif instruction == "CALL":
            if len(operands) != 1:
                raise ValueError("CALL requires 1 operand")
            target = self._resolve_branch_target(operands[0])
            self.cpu.push_word(current_index + 1)
            next_ip = target
            jumped = True
            summary = f"CALL {operands[0]}"
            datapath += ["STACK", "MEM", "BUS"]

        elif instruction == "RET":
            ret_ip = self.cpu.pop_word()
            if len(operands) == 1:
                adj = self.get_value(operands[0], 16)
                self.cpu.set_register("SP", (self.cpu.get_register("SP") + adj) & 0xFFFF)
            elif len(operands) > 1:
                raise ValueError("RET accepts 0 or 1 operand")
            next_ip = ret_ip
            jumped = True
            summary = "RET" if not operands else f"RET {operands[0]}"
            datapath += ["STACK", "MEM", "BUS"]

        # String ops
        elif instruction in ("MOVSB", "MOVSW", "STOSB", "STOSW", "LODSB", "LODSW", "CMPSB", "CMPSW", "SCASB", "SCASW"):
            summary = self._string_step(instruction, prefix=prefix)
            datapath += ["REG", "MEM", "FLAGS", "BUS"]

        # Flags & Control
        elif instruction == "CLC":
            self.cpu.set_flag("CF", 0)
            summary = "CLC"
            datapath += ["FLAGS"]
        elif instruction == "STC":
            self.cpu.set_flag("CF", 1)
            summary = "STC"
            datapath += ["FLAGS"]
        elif instruction == "CMC":
            self.cpu.set_flag("CF", 0 if self.cpu.flags["CF"] else 1)
            summary = "CMC"
            datapath += ["FLAGS"]
        elif instruction == "CLD":
            self.cpu.set_flag("DF", 0)
            summary = "CLD"
            datapath += ["FLAGS"]
        elif instruction == "STD":
            self.cpu.set_flag("DF", 1)
            summary = "STD"
            datapath += ["FLAGS"]
        elif instruction == "CLI":
            self.cpu.set_flag("IF", 0)
            summary = "CLI"
            datapath += ["FLAGS"]
        elif instruction == "STI":
            self.cpu.set_flag("IF", 1)
            summary = "STI"
            datapath += ["FLAGS"]
        elif instruction == "NOP":
            summary = "NOP"
        elif instruction == "HLT":
            self.cpu.halted = True
            summary = "HLT"
            status = "HALT"
        elif instruction == "INT":
            summary, status = self._interrupt(operands)
            datapath += ["REG", "IO", "MEM"]
            if status == "WAIT_INPUT":
                next_ip = current_index
        else:
            raise ValueError(f"Unknown instruction: {instruction}")

        if self.cpu.last_mem_writes and "MEM" not in datapath:
            datapath.append("MEM")

        return {
            "summary": summary,
            "next_ip": next_ip,
            "jumped": jumped,
            "status": status,
            "datapath": list(dict.fromkeys(datapath)),
            "cycles": item.get("cycles", 4),
        }

    def execute(self, instruction, operands):
        """Backwards-compatible single-instruction execution returning summary text."""
        res = self.execute_step(
            self.cpu.registers["IP"],
            {"instruction": instruction, "operands": operands, "cycles": 4},
        )
        return res["summary"]