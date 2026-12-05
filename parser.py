"""8086 Assembly Parser, Data/Directive Assembler, and Static Diagnostics Analyzer."""

import re


class AssemblyParser:
    """Parses 8086 assembly (MASM/TASM/EMU8086 style) into executable instructions,
    data memory images, symbol tables, opcodes, and static diagnostics."""

    REGISTERS = {
        "AX", "BX", "CX", "DX", "SI", "DI", "SP", "BP", "IP",
        "CS", "DS", "SS", "ES",
        "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH",
    }

    REP_PREFIXES = {"REP", "REPE", "REPZ", "REPNE", "REPNZ"}

    # Instruction metadata: (min_ops, max_ops, category, base_cycles, base_opcode)
    INSTRUCTION_SPECS = {
        "MOV": (2, 2, "Data Transfer", 4, 0x8B),
        "XCHG": (2, 2, "Data Transfer", 4, 0x87),
        "LEA": (2, 2, "Data Transfer", 2, 0x8D),
        "LDS": (2, 2, "Data Transfer", 16, 0xC5),
        "LES": (2, 2, "Data Transfer", 16, 0xC4),
        "PUSH": (1, 1, "Stack", 11, 0x50),
        "POP": (1, 1, "Stack", 8, 0x58),
        "PUSHF": (0, 0, "Stack", 10, 0x9C),
        "POPF": (0, 0, "Stack", 8, 0x9D),
        "PUSHA": (0, 0, "Stack", 36, 0x60),
        "POPA": (0, 0, "Stack", 51, 0x61),
        "LAHF": (0, 0, "Flags", 4, 0x9F),
        "SAHF": (0, 0, "Flags", 4, 0x9E),
        "XLAT": (0, 0, "Data Transfer", 11, 0xD7),
        "XLATB": (0, 0, "Data Transfer", 11, 0xD7),
        "IN": (2, 2, "I/O", 10, 0xE4),
        "OUT": (2, 2, "I/O", 10, 0xE6),

        "ADD": (2, 2, "Arithmetic", 3, 0x03),
        "ADC": (2, 2, "Arithmetic", 3, 0x13),
        "SUB": (2, 2, "Arithmetic", 3, 0x2B),
        "SBB": (2, 2, "Arithmetic", 3, 0x1B),
        "INC": (1, 1, "Arithmetic", 2, 0x40),
        "DEC": (1, 1, "Arithmetic", 2, 0x48),
        "NEG": (1, 1, "Arithmetic", 3, 0xF7),
        "CMP": (2, 2, "Arithmetic", 3, 0x3B),
        "MUL": (1, 1, "Arithmetic", 70, 0xF7),
        "IMUL": (1, 1, "Arithmetic", 80, 0xF7),
        "DIV": (1, 1, "Arithmetic", 80, 0xF7),
        "IDIV": (1, 1, "Arithmetic", 101, 0xF7),
        "CBW": (0, 0, "Arithmetic", 2, 0x98),
        "CWD": (0, 0, "Arithmetic", 5, 0x99),
        "DAA": (0, 0, "Arithmetic", 4, 0x27),
        "DAS": (0, 0, "Arithmetic", 4, 0x2F),
        "AAA": (0, 0, "Arithmetic", 4, 0x37),
        "AAS": (0, 0, "Arithmetic", 4, 0x3F),
        "AAM": (0, 1, "Arithmetic", 83, 0xD4),
        "AAD": (0, 1, "Arithmetic", 60, 0xD5),

        "AND": (2, 2, "Logic", 3, 0x23),
        "OR": (2, 2, "Logic", 3, 0x0B),
        "XOR": (2, 2, "Logic", 3, 0x33),
        "NOT": (1, 1, "Logic", 3, 0xF7),
        "TEST": (2, 2, "Logic", 3, 0x85),
        "SHL": (2, 2, "Shift/Rotate", 2, 0xD1),
        "SAL": (2, 2, "Shift/Rotate", 2, 0xD1),
        "SHR": (2, 2, "Shift/Rotate", 2, 0xD1),
        "SAR": (2, 2, "Shift/Rotate", 2, 0xD1),
        "ROL": (2, 2, "Shift/Rotate", 2, 0xD1),
        "ROR": (2, 2, "Shift/Rotate", 2, 0xD1),
        "RCL": (2, 2, "Shift/Rotate", 2, 0xD1),
        "RCR": (2, 2, "Shift/Rotate", 2, 0xD1),

        "JMP": (1, 1, "Branch", 15, 0xE9),
        "JE": (1, 1, "Branch", 16, 0x74),
        "JZ": (1, 1, "Branch", 16, 0x74),
        "JNE": (1, 1, "Branch", 16, 0x75),
        "JNZ": (1, 1, "Branch", 16, 0x75),
        "JG": (1, 1, "Branch", 16, 0x7F),
        "JNLE": (1, 1, "Branch", 16, 0x7F),
        "JGE": (1, 1, "Branch", 16, 0x7D),
        "JNL": (1, 1, "Branch", 16, 0x7D),
        "JL": (1, 1, "Branch", 16, 0x7C),
        "JNGE": (1, 1, "Branch", 16, 0x7C),
        "JLE": (1, 1, "Branch", 16, 0x7E),
        "JNG": (1, 1, "Branch", 16, 0x7E),
        "JA": (1, 1, "Branch", 16, 0x77),
        "JNBE": (1, 1, "Branch", 16, 0x77),
        "JAE": (1, 1, "Branch", 16, 0x73),
        "JNB": (1, 1, "Branch", 16, 0x73),
        "JNC": (1, 1, "Branch", 16, 0x73),
        "JB": (1, 1, "Branch", 16, 0x72),
        "JNAE": (1, 1, "Branch", 16, 0x72),
        "JC": (1, 1, "Branch", 16, 0x72),
        "JBE": (1, 1, "Branch", 16, 0x76),
        "JNA": (1, 1, "Branch", 16, 0x76),
        "JS": (1, 1, "Branch", 16, 0x78),
        "JNS": (1, 1, "Branch", 16, 0x79),
        "JO": (1, 1, "Branch", 16, 0x70),
        "JNO": (1, 1, "Branch", 16, 0x71),
        "JP": (1, 1, "Branch", 16, 0x7A),
        "JPE": (1, 1, "Branch", 16, 0x7A),
        "JNP": (1, 1, "Branch", 16, 0x7B),
        "JPO": (1, 1, "Branch", 16, 0x7B),
        "JCXZ": (1, 1, "Branch", 18, 0xE3),
        "LOOP": (1, 1, "Branch", 17, 0xE2),
        "LOOPE": (1, 1, "Branch", 18, 0xE1),
        "LOOPZ": (1, 1, "Branch", 18, 0xE1),
        "LOOPNE": (1, 1, "Branch", 18, 0xE0),
        "LOOPNZ": (1, 1, "Branch", 18, 0xE0),
        "CALL": (1, 1, "Branch", 19, 0xE8),
        "RET": (0, 1, "Branch", 16, 0xC3),

        "MOVSB": (0, 0, "String", 18, 0xA4),
        "MOVSW": (0, 0, "String", 18, 0xA5),
        "STOSB": (0, 0, "String", 11, 0xAA),
        "STOSW": (0, 0, "String", 11, 0xAB),
        "LODSB": (0, 0, "String", 12, 0xAC),
        "LODSW": (0, 0, "String", 12, 0xAD),
        "CMPSB": (0, 0, "String", 22, 0xA6),
        "CMPSW": (0, 0, "String", 22, 0xA7),
        "SCASB": (0, 0, "String", 15, 0xAE),
        "SCASW": (0, 0, "String", 15, 0xAF),

        "CLC": (0, 0, "Flags", 2, 0xF8),
        "STC": (0, 0, "Flags", 2, 0xF9),
        "CMC": (0, 0, "Flags", 2, 0xF5),
        "CLD": (0, 0, "Flags", 2, 0xFC),
        "STD": (0, 0, "Flags", 2, 0xFD),
        "CLI": (0, 0, "Flags", 2, 0xFA),
        "STI": (0, 0, "Flags", 2, 0xFB),
        "NOP": (0, 0, "Control", 3, 0x90),
        "HLT": (0, 0, "Control", 2, 0xF4),
        "INT": (1, 1, "Interrupt", 51, 0xCD),
    }

    BRANCH_INSTRUCTIONS = {
        "JMP", "JE", "JZ", "JNE", "JNZ", "JG", "JNLE", "JGE", "JNL",
        "JL", "JNGE", "JLE", "JNG", "JA", "JNBE", "JAE", "JNB", "JNC",
        "JB", "JNAE", "JC", "JBE", "JNA", "JS", "JNS", "JO", "JNO",
        "JP", "JPE", "JNP", "JPO", "JCXZ", "LOOP", "LOOPE", "LOOPZ",
        "LOOPNE", "LOOPNZ", "CALL",
    }

    # ------------------------------------------------------------------
    # Lexical helpers
    # ------------------------------------------------------------------
    @staticmethod
    def strip_comment(line):
        """Remove `;` comments outside single/double quoted string literals."""
        in_quote = None
        for idx, ch in enumerate(line):
            if in_quote:
                if ch == in_quote:
                    in_quote = None
            else:
                if ch in ("'", '"'):
                    in_quote = ch
                elif ch == ";":
                    return line[:idx].strip()
        return line.strip()

    @staticmethod
    def split_operands(text):
        """Split comma-separated operands while preserving strings and `[...]`."""
        if not text or not text.strip():
            return []
        operands = []
        current = []
        in_quote = None
        bracket_depth = 0
        for ch in text:
            if in_quote:
                current.append(ch)
                if ch == in_quote:
                    in_quote = None
            else:
                if ch in ("'", '"'):
                    in_quote = ch
                    current.append(ch)
                elif ch == "[":
                    bracket_depth += 1
                    current.append(ch)
                elif ch == "]":
                    bracket_depth = max(0, bracket_depth - 1)
                    current.append(ch)
                elif ch == "," and bracket_depth == 0:
                    token = "".join(current).strip()
                    if token:
                        operands.append(token)
                    current = []
                else:
                    current.append(ch)
        tail = "".join(current).strip()
        if tail:
            operands.append(tail)
        return operands

    @staticmethod
    def normalize_operand(op):
        """Uppercase operand tokens outside single/double quoted literals."""
        out = []
        in_quote = None
        for ch in op:
            if in_quote:
                out.append(ch)
                if ch == in_quote:
                    in_quote = None
            else:
                if ch in ("'", '"'):
                    in_quote = ch
                    out.append(ch)
                else:
                    out.append(ch.upper())
        return "".join(out).strip()

    def parse_number(self, token, equ_table=None, variables=None, current_offset=0):
        """Parse integer constants, char literals, EQU constants, and `$`."""
        s = token.strip()
        if not s:
            raise ValueError("Empty numeric expression")

        # Character literal `'A'` or `"AB"`
        if len(s) >= 3 and s[0] == s[-1] and s[0] in ("'", '"'):
            inner = s[1:-1]
            if len(inner) == 1:
                return ord(inner)
            if len(inner) == 2:
                return (ord(inner[0]) << 8) | ord(inner[1])
            raise ValueError(f"Character literal too long for immediate: {s}")

        upper = s.upper()
        if upper == "$":
            return current_offset
        if equ_table and upper in equ_table:
            return equ_table[upper]
        if variables and upper in variables:
            return variables[upper]["offset"]

        # Handle simple constant expressions like `$ - MSG` or `10 + 2`
        if any(op in upper for op in ("+", "-")) and not (upper[0] in "+-" and "+" not in upper[1:] and "-" not in upper[1:]):
            # Only split binary + / - outside quotes
            parts = re.split(r"\s*([+-])\s*", upper)
            if len(parts) >= 3 and parts[0]:
                acc = self.parse_number(parts[0], equ_table, variables, current_offset)
                idx = 1
                while idx + 1 < len(parts):
                    sign = parts[idx]
                    rhs = self.parse_number(parts[idx + 1], equ_table, variables, current_offset)
                    acc = acc + rhs if sign == "+" else acc - rhs
                    idx += 2
                return acc

        sign = 1
        if upper[0] in ("+", "-"):
            if upper[0] == "-":
                sign = -1
            upper = upper[1:].strip()

        if upper.startswith("0X"):
            return sign * int(upper[2:], 16)
        if upper.startswith("0B") and upper not in ("0B",):
            return sign * int(upper[2:], 2)
        if upper.endswith("H") and upper not in self.REGISTERS:
            return sign * int(upper[:-1], 16)
        if upper.endswith("B") and all(c in "01" for c in upper[:-1]) and len(upper) > 1:
            return sign * int(upper[:-1], 2)
        if upper.endswith(("O", "Q")) and len(upper) > 1:
            return sign * int(upper[:-1], 8)
        if upper.endswith("D") and upper[:-1].isdigit():
            return sign * int(upper[:-1], 10)
        return sign * int(upper, 10)

    def _encode_data_items(self, raw_expr, unit_size, equ_table, variables, data_offset):
        """Encode DB/DW/DD item list including strings and `N DUP(...)`."""
        items = self.split_operands(raw_expr)
        output = bytearray()

        def emit_unit(val):
            if unit_size == 1:
                output.append(val & 0xFF)
            elif unit_size == 2:
                output.append(val & 0xFF)
                output.append((val >> 8) & 0xFF)
            else:
                for shift in (0, 8, 16, 24):
                    output.append((val >> shift) & 0xFF)

        for item in items:
            stripped = item.strip()
            if not stripped:
                continue

            # N DUP(...)
            dup_match = re.match(r"^(.+?)\s+DUP\s*\((.*)\)$", stripped, re.IGNORECASE)
            if dup_match:
                count_expr = dup_match.group(1).strip()
                inner_expr = dup_match.group(2).strip()
                count = max(0, self.parse_number(count_expr, equ_table, variables, data_offset + len(output)))
                inner_bytes = self._encode_data_items(inner_expr, unit_size, equ_table, variables, data_offset)
                if len(inner_bytes) == 0:
                    inner_bytes = bytearray(unit_size)
                for _ in range(count):
                    output.extend(inner_bytes)
                continue

            # Uninitialized `?`
            if stripped == "?":
                emit_unit(0)
                continue

            # String literal `'Hello'` -> emit ASCII bytes (padded for DW if needed)
            if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in ("'", '"'):
                text = stripped[1:-1]
                if unit_size == 1:
                    for ch in text:
                        output.append(ord(ch) & 0xFF)
                else:
                    for ch in text:
                        emit_unit(ord(ch))
                continue

            # Numeric / constant expression
            val = self.parse_number(stripped, equ_table, variables, data_offset + len(output))
            emit_unit(val)

        return output

    # ------------------------------------------------------------------
    # Single-line instruction parser (kept backwards-compatible)
    # ------------------------------------------------------------------
    def parse_line(self, line):
        cleaned = self.strip_comment(line)
        if not cleaned:
            return None

        parts = cleaned.split(None, 1)
        first = parts[0].upper()
        rest = parts[1].strip() if len(parts) > 1 else ""

        prefix = None
        if first in self.REP_PREFIXES and rest:
            prefix = first
            sub_parts = rest.split(None, 1)
            first = sub_parts[0].upper()
            rest = sub_parts[1].strip() if len(sub_parts) > 1 else ""

        operands = [self.normalize_operand(op) for op in self.split_operands(rest)]
        return {
            "prefix": prefix,
            "instruction": first,
            "operands": operands,
        }

    # ------------------------------------------------------------------
    # Full program assembler
    # ------------------------------------------------------------------
    def parse_program(self, code):
        """Parse full 8086 assembly source.

        Returns a list of instruction dicts (for backwards compatibility), while
        storing rich assembly metadata in `self.last_assembly`.
        """
        lines = code.splitlines()
        program = []
        labels = {}
        variables = {}
        equ_table = {}
        data_writes = []  # list of (offset, bytes)
        diagnostics = []

        data_cursor = 0x0200
        code_cursor = 0x0000
        in_data_segment = False
        stack_size = 0xFFFE
        entry_label = None

        for line_number, raw_line in enumerate(lines, start=1):
            cleaned = self.strip_comment(raw_line)
            if not cleaned:
                continue

            upper = cleaned.upper()

            # Section / Model / Header directives
            if upper.startswith(".MODEL") or upper.startswith("ASSUME") or upper.startswith("TITLE") or upper.startswith("NAME") or upper.startswith("PAGE"):
                continue

            if upper.startswith(".STACK"):
                arg = upper[6:].strip()
                if arg:
                    try:
                        stack_size = self.parse_number(arg, equ_table) & 0xFFFF
                        if stack_size == 0:
                            stack_size = 0xFFFE
                    except ValueError as err:
                        diagnostics.append({"line": line_number, "severity": "warning", "message": str(err)})
                continue

            if upper == ".DATA" or re.match(r"^[A-Z_.$?@][A-Z0-9_.$?@]*\s+SEGMENT\b", upper) and "CODE" not in upper:
                in_data_segment = True
                continue

            if upper == ".CODE" or re.match(r"^[A-Z_.$?@][A-Z0-9_.$?@]*\s+SEGMENT\b", upper) and "CODE" in upper:
                in_data_segment = False
                continue

            if upper == "ENDS" or re.match(r"^[A-Z_.$?@][A-Z0-9_.$?@]*\s+ENDS$", upper):
                in_data_segment = False
                continue

            if upper == "END" or upper.startswith("END "):
                parts = upper.split(None, 1)
                if len(parts) == 2 and parts[1].strip():
                    entry_label = parts[1].strip()
                continue

            if upper.startswith("ORG "):
                arg = upper[4:].strip()
                try:
                    val = self.parse_number(arg, equ_table) & 0xFFFF
                    if in_data_segment:
                        data_cursor = val
                    else:
                        code_cursor = val
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"Invalid ORG value: {err}"})
                continue

            # EQU constant: `NAME EQU expr`
            equ_match = re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*)\s+EQU\s+(.+)$", cleaned, re.IGNORECASE)
            if equ_match:
                name = equ_match.group(1).upper()
                expr = equ_match.group(2).strip()
                try:
                    cur = data_cursor if in_data_segment else code_cursor
                    equ_table[name] = self.parse_number(expr, equ_table, variables, cur)
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"EQU error for {name}: {err}"})
                continue

            # PROC / ENDP
            proc_match = re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*)\s+PROC\b", upper)
            if proc_match:
                proc_name = proc_match.group(1)
                labels[proc_name] = len(program)
                continue

            if re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*\s+)?ENDP\b", upper):
                continue

            # Data definitions: `[VAR[:]] DB|DW|DD expr`
            data_match = re.match(
                r"^(?:([A-Z_.$?@][A-Z0-9_.$?@]*):?\s+)?(DB|DW|DD)\s+(.+)$",
                cleaned,
                re.IGNORECASE,
            )
            if data_match:
                var_name = data_match.group(1).upper() if data_match.group(1) else None
                directive = data_match.group(2).upper()
                expr = data_match.group(3).strip()
                unit_size = 1 if directive == "DB" else (2 if directive == "DW" else 4)
                try:
                    encoded = self._encode_data_items(expr, unit_size, equ_table, variables, data_cursor)
                    if var_name:
                        variables[var_name] = {
                            "offset": data_cursor,
                            "size": unit_size,
                            "count": len(encoded),
                            "line": line_number,
                        }
                    data_writes.append((data_cursor, bytes(encoded)))
                    data_cursor = (data_cursor + len(encoded)) & 0xFFFF
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"Data definition error: {err}"})
                continue

            # Leading label(s): `LABEL: ...`
            remainder = cleaned
            while True:
                lbl_match = re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*):(.*)$", remainder, re.IGNORECASE)
                if not lbl_match:
                    break
                lbl = lbl_match.group(1).upper()
                labels[lbl] = len(program)
                remainder = lbl_match.group(2).strip()
                if not remainder:
                    break

            if not remainder:
                continue

            # Parse instruction
            parsed = self.parse_line(remainder)
            if not parsed:
                continue

            parsed["line_number"] = line_number
            parsed["original"] = raw_line.strip()
            parsed["address"] = code_cursor
            parsed["index"] = len(program)

            # Estimate instruction byte length & simulated opcode bytes
            instr_name = parsed["instruction"]
            ops = parsed["operands"]
            spec = self.INSTRUCTION_SPECS.get(instr_name)
            if spec is None:
                diagnostics.append({
                    "line": line_number,
                    "severity": "error",
                    "message": f"Unknown instruction '{instr_name}'",
                })
                byte_len = 2
                opcode_bytes = [0x90]
                cycles = 2
                category = "Unknown"
            else:
                min_op, max_op, category, cycles, base_op = spec
                if not (min_op <= len(ops) <= max_op):
                    diagnostics.append({
                        "line": line_number,
                        "severity": "error",
                        "message": f"'{instr_name}' expects {min_op}" + (f"-{max_op}" if max_op != min_op else "") + f" operand(s), got {len(ops)}",
                    })
                byte_len = 1 + len(ops)
                opcode_bytes = [base_op] + [((sum(ord(c) for c in op) + idx) & 0xFF) for idx, op in enumerate(ops)]
                if parsed.get("prefix"):
                    opcode_bytes.insert(0, 0xF3 if parsed["prefix"] in ("REP", "REPE", "REPZ") else 0xF2)
                    byte_len += 1

            parsed["byte_length"] = byte_len
            parsed["opcode_hex"] = " ".join(f"{b:02X}" for b in opcode_bytes)
            parsed["cycles"] = cycles
            parsed["category"] = category

            code_cursor = (code_cursor + byte_len) & 0xFFFF
            program.append(parsed)

        # Second pass: resolve/validate branch labels
        for instr in program:
            name = instr["instruction"]
            ops = instr["operands"]
            if name in self.BRANCH_INSTRUCTIONS and len(ops) == 1:
                target = ops[0]
                for qual in ("SHORT ", "NEAR PTR ", "FAR PTR "):
                    if target.startswith(qual):
                        target = target[len(qual):].strip()
                        break
                if target == "$":
                    continue
                if target in self.REGISTERS or target.startswith("[") or "PTR" in target:
                    continue
                if target not in labels and target not in equ_table:
                    # Could be numeric address
                    try:
                        self.parse_number(target, equ_table, variables, instr["address"])
                    except ValueError:
                        diagnostics.append({
                            "line": instr["line_number"],
                            "severity": "error",
                            "message": f"Unresolved jump/call label '{target}'",
                        })

        start_index = 0
        if entry_label and entry_label in labels:
            start_index = labels[entry_label]

        self.last_assembly = {
            "program": program,
            "labels": labels,
            "variables": variables,
            "equ_table": equ_table,
            "data_writes": data_writes,
            "stack_size": stack_size,
            "start_index": start_index,
            "diagnostics": diagnostics,
        }
        return program