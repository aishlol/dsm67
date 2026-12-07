"""x86-64 (NASM) and 8086 (MASM) Assembly Parser, Macro Preprocessor, and Diagnostics Analyzer."""

import re


class AssemblyParser:
    """Parses x86-64 NASM and 8086 MASM assembly into executable instructions,
    data/bss memory images, symbol tables, macros, opcodes, and diagnostics."""

    REGISTERS_64 = {
        "RAX", "RBX", "RCX", "RDX", "RSI", "RDI", "RBP", "RSP",
        "R8", "R9", "R10", "R11", "R12", "R13", "R14", "R15", "RIP",
    }
    REGISTERS_32 = {
        "EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP", "ESP",
        "R8D", "R9D", "R10D", "R11D", "R12D", "R13D", "R14D", "R15D", "EIP",
    }
    REGISTERS_16 = {
        "AX", "BX", "CX", "DX", "SI", "DI", "SP", "BP", "IP",
        "CS", "DS", "SS", "ES",
        "R8W", "R9W", "R10W", "R11W", "R12W", "R13W", "R14W", "R15W",
    }
    REGISTERS_8 = {
        "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH",
        "SIL", "DIL", "BPL", "SPL",
        "R8B", "R9B", "R10B", "R11B", "R12B", "R13B", "R14B", "R15B",
    }
    REGISTERS = REGISTERS_64 | REGISTERS_32 | REGISTERS_16 | REGISTERS_8

    REP_PREFIXES = {"REP", "REPE", "REPZ", "REPNE", "REPNZ"}

    # Instruction metadata: (min_ops, max_ops, category, base_cycles, base_opcode)
    INSTRUCTION_SPECS = {
        "MOV": (2, 2, "Data Transfer", 1, 0x89),
        "MOVZX": (2, 2, "Data Transfer", 1, 0xB6),
        "MOVSX": (2, 2, "Data Transfer", 1, 0xBE),
        "MOVSXD": (2, 2, "Data Transfer", 1, 0x63),
        "XCHG": (2, 2, "Data Transfer", 2, 0x87),
        "BSWAP": (1, 1, "Data Transfer", 1, 0xC8),
        "LEA": (2, 2, "Data Transfer", 1, 0x8D),
        "LDS": (2, 2, "Data Transfer", 16, 0xC5),
        "LES": (2, 2, "Data Transfer", 16, 0xC4),
        "PUSH": (1, 1, "Stack", 2, 0x50),
        "POP": (1, 1, "Stack", 2, 0x58),
        "PUSHF": (0, 0, "Stack", 4, 0x9C),
        "PUSHFQ": (0, 0, "Stack", 4, 0x9C),
        "POPF": (0, 0, "Stack", 4, 0x9D),
        "POPFQ": (0, 0, "Stack", 4, 0x9D),
        "PUSHA": (0, 0, "Stack", 16, 0x60),
        "POPA": (0, 0, "Stack", 16, 0x61),
        "ENTER": (2, 2, "Stack", 4, 0xC8),
        "LEAVE": (0, 0, "Stack", 2, 0xC9),
        "LAHF": (0, 0, "Flags", 2, 0x9F),
        "SAHF": (0, 0, "Flags", 2, 0x9E),
        "XLAT": (0, 0, "Data Transfer", 4, 0xD7),
        "XLATB": (0, 0, "Data Transfer", 4, 0xD7),
        "IN": (2, 2, "I/O", 8, 0xE4),
        "OUT": (2, 2, "I/O", 8, 0xE6),

        "ADD": (2, 2, "Arithmetic", 1, 0x01),
        "ADC": (2, 2, "Arithmetic", 1, 0x11),
        "SUB": (2, 2, "Arithmetic", 1, 0x29),
        "SBB": (2, 2, "Arithmetic", 1, 0x19),
        "INC": (1, 1, "Arithmetic", 1, 0xFF),
        "DEC": (1, 1, "Arithmetic", 1, 0xFF),
        "NEG": (1, 1, "Arithmetic", 1, 0xF7),
        "CMP": (2, 2, "Arithmetic", 1, 0x39),
        "MUL": (1, 1, "Arithmetic", 4, 0xF7),
        "IMUL": (1, 3, "Arithmetic", 4, 0xF7),
        "DIV": (1, 1, "Arithmetic", 12, 0xF7),
        "IDIV": (1, 1, "Arithmetic", 14, 0xF7),
        "CBW": (0, 0, "Arithmetic", 1, 0x98),
        "CWDE": (0, 0, "Arithmetic", 1, 0x98),
        "CDQE": (0, 0, "Arithmetic", 1, 0x98),
        "CWD": (0, 0, "Arithmetic", 1, 0x99),
        "CDQ": (0, 0, "Arithmetic", 1, 0x99),
        "CQO": (0, 0, "Arithmetic", 1, 0x99),
        "DAA": (0, 0, "Arithmetic", 4, 0x27),
        "DAS": (0, 0, "Arithmetic", 4, 0x2F),
        "AAA": (0, 0, "Arithmetic", 4, 0x37),
        "AAS": (0, 0, "Arithmetic", 4, 0x3F),
        "AAM": (0, 1, "Arithmetic", 16, 0xD4),
        "AAD": (0, 1, "Arithmetic", 16, 0xD5),

        "AND": (2, 2, "Logic", 1, 0x21),
        "OR": (2, 2, "Logic", 1, 0x09),
        "XOR": (2, 2, "Logic", 1, 0x31),
        "NOT": (1, 1, "Logic", 1, 0xF7),
        "TEST": (2, 2, "Logic", 1, 0x85),
        "SHL": (2, 2, "Shift/Rotate", 1, 0xD3),
        "SAL": (2, 2, "Shift/Rotate", 1, 0xD3),
        "SHR": (2, 2, "Shift/Rotate", 1, 0xD3),
        "SAR": (2, 2, "Shift/Rotate", 1, 0xD3),
        "ROL": (2, 2, "Shift/Rotate", 1, 0xD3),
        "ROR": (2, 2, "Shift/Rotate", 1, 0xD3),
        "RCL": (2, 2, "Shift/Rotate", 1, 0xD3),
        "RCR": (2, 2, "Shift/Rotate", 1, 0xD3),
        "BT": (2, 2, "Bit", 1, 0xA3),
        "BTS": (2, 2, "Bit", 1, 0xAB),
        "BTR": (2, 2, "Bit", 1, 0xB3),
        "BTC": (2, 2, "Bit", 1, 0xBB),
        "BSF": (2, 2, "Bit", 2, 0xBC),
        "BSR": (2, 2, "Bit", 2, 0xBD),

        "JMP": (1, 1, "Branch", 2, 0xE9),
        "JE": (1, 1, "Branch", 2, 0x74), "JZ": (1, 1, "Branch", 2, 0x74),
        "JNE": (1, 1, "Branch", 2, 0x75), "JNZ": (1, 1, "Branch", 2, 0x75),
        "JG": (1, 1, "Branch", 2, 0x7F), "JNLE": (1, 1, "Branch", 2, 0x7F),
        "JGE": (1, 1, "Branch", 2, 0x7D), "JNL": (1, 1, "Branch", 2, 0x7D),
        "JL": (1, 1, "Branch", 2, 0x7C), "JNGE": (1, 1, "Branch", 2, 0x7C),
        "JLE": (1, 1, "Branch", 2, 0x7E), "JNG": (1, 1, "Branch", 2, 0x7E),
        "JA": (1, 1, "Branch", 2, 0x77), "JNBE": (1, 1, "Branch", 2, 0x77),
        "JAE": (1, 1, "Branch", 2, 0x73), "JNB": (1, 1, "Branch", 2, 0x73), "JNC": (1, 1, "Branch", 2, 0x73),
        "JB": (1, 1, "Branch", 2, 0x72), "JNAE": (1, 1, "Branch", 2, 0x72), "JC": (1, 1, "Branch", 2, 0x72),
        "JBE": (1, 1, "Branch", 2, 0x76), "JNA": (1, 1, "Branch", 2, 0x76),
        "JS": (1, 1, "Branch", 2, 0x78), "JNS": (1, 1, "Branch", 2, 0x79),
        "JO": (1, 1, "Branch", 2, 0x70), "JNO": (1, 1, "Branch", 2, 0x71),
        "JP": (1, 1, "Branch", 2, 0x7A), "JPE": (1, 1, "Branch", 2, 0x7A),
        "JNP": (1, 1, "Branch", 2, 0x7B), "JPO": (1, 1, "Branch", 2, 0x7B),
        "JCXZ": (1, 1, "Branch", 3, 0xE3),
        "JECXZ": (1, 1, "Branch", 3, 0xE3),
        "JRCXZ": (1, 1, "Branch", 3, 0xE3),
        "LOOP": (1, 1, "Branch", 3, 0xE2),
        "LOOPE": (1, 1, "Branch", 3, 0xE1), "LOOPZ": (1, 1, "Branch", 3, 0xE1),
        "LOOPNE": (1, 1, "Branch", 3, 0xE0), "LOOPNZ": (1, 1, "Branch", 3, 0xE0),
        "CALL": (1, 1, "Branch", 3, 0xE8),
        "RET": (0, 1, "Branch", 3, 0xC3),

        "MOVSB": (0, 0, "String", 2, 0xA4), "MOVSW": (0, 0, "String", 2, 0xA5),
        "MOVSD": (0, 0, "String", 2, 0xA5), "MOVSQ": (0, 0, "String", 2, 0xA5),
        "STOSB": (0, 0, "String", 2, 0xAA), "STOSW": (0, 0, "String", 2, 0xAB),
        "STOSD": (0, 0, "String", 2, 0xAB), "STOSQ": (0, 0, "String", 2, 0xAB),
        "LODSB": (0, 0, "String", 2, 0xAC), "LODSW": (0, 0, "String", 2, 0xAD),
        "LODSD": (0, 0, "String", 2, 0xAD), "LODSQ": (0, 0, "String", 2, 0xAD),
        "CMPSB": (0, 0, "String", 3, 0xA6), "CMPSW": (0, 0, "String", 3, 0xA7),
        "CMPSD": (0, 0, "String", 3, 0xA7), "CMPSQ": (0, 0, "String", 3, 0xA7),
        "SCASB": (0, 0, "String", 2, 0xAE), "SCASW": (0, 0, "String", 2, 0xAF),
        "SCASD": (0, 0, "String", 2, 0xAF), "SCASQ": (0, 0, "String", 2, 0xAF),

        "CLC": (0, 0, "Flags", 1, 0xF8), "STC": (0, 0, "Flags", 1, 0xF9), "CMC": (0, 0, "Flags", 1, 0xF5),
        "CLD": (0, 0, "Flags", 1, 0xFC), "STD": (0, 0, "Flags", 1, 0xFD),
        "CLI": (0, 0, "Flags", 1, 0xFA), "STI": (0, 0, "Flags", 1, 0xFB),
        "NOP": (0, 0, "Control", 1, 0x90),
        "HLT": (0, 0, "Control", 1, 0xF4),
        "INT": (1, 1, "Interrupt", 20, 0xCD),
        "SYSCALL": (0, 0, "Syscall", 20, 0x05),
    }

    # Add CMOVcc and SETcc variants
    _COND_SUFFIXES = (
        "E", "Z", "NE", "NZ", "G", "NLE", "GE", "NL", "L", "NGE", "LE", "NG",
        "A", "NBE", "AE", "NB", "NC", "B", "NAE", "C", "BE", "NA", "S", "NS",
        "O", "NO", "P", "PE", "NP", "PO",
    )
    for _suf in _COND_SUFFIXES:
        INSTRUCTION_SPECS["CMOV" + _suf] = (2, 2, "Data Transfer", 1, 0x40)
        INSTRUCTION_SPECS["SET" + _suf] = (1, 1, "Logic", 1, 0x90)

    BRANCH_INSTRUCTIONS = {
        "JMP", "JE", "JZ", "JNE", "JNZ", "JG", "JNLE", "JGE", "JNL",
        "JL", "JNGE", "JLE", "JNG", "JA", "JNBE", "JAE", "JNB", "JNC",
        "JB", "JNAE", "JC", "JBE", "JNA", "JS", "JNS", "JO", "JNO",
        "JP", "JPE", "JNP", "JPO", "JCXZ", "JECXZ", "JRCXZ",
        "LOOP", "LOOPE", "LOOPZ", "LOOPNE", "LOOPNZ", "CALL",
    }

    # ------------------------------------------------------------------
    # Architecture Detection
    # ------------------------------------------------------------------
    @classmethod
    def detect_arch(cls, code, requested="auto"):
        if requested in ("x64", "8086"):
            return requested
        upper = code.upper()
        # Explicit x86-64 / NASM markers
        if (
            re.search(r"\b(SYSCALL|GLOBAL\s+_?START|RESB|RESW|RESD|RESQ|DQ|%MACRO|%DEFINE|BITS\s+64)\b", upper)
            or re.search(r"^\s*(SECTION|SEGMENT)\s+\.", upper, re.MULTILINE)
            or re.search(r"\bINT\s+(?:0X)?80H?\b", upper)
            or re.search(r"\b(RAX|RBX|RCX|RDX|RSI|RDI|RBP|RSP|RIP|R[89]|R1[0-5]|R[89][DWB]|R1[0-5][DWB]|EAX|EBX|ECX|EDX|ESI|EDI|EBP|ESP|SIL|DIL|BPL|SPL)\b", upper)
            or re.search(r"\bQWORD\b|\bDWORD\b", upper)
        ):
            return "x64"
        # Explicit 8086 DOS/MASM markers
        if (
            re.search(r"^\s*\.(MODEL|STACK|DATA|CODE)\b", upper, re.MULTILINE)
            or "@DATA" in upper
            or re.search(r"\bINT\s+(?:0X)?2[01]H?\b", upper)
            or re.search(r"\b(OFFSET|PROC|ENDP|AX|BX|CX|DX|SI|DI|SP|BP|CS|DS|SS|ES|AL|AH|BL|BH|CL|CH|DL|DH)\b", upper)
        ):
            return "8086"
        return "x64"

    # ------------------------------------------------------------------
    # Lexical helpers
    # ------------------------------------------------------------------
    @staticmethod
    def strip_comment(line):
        """Remove `;` comments outside single/double/backtick quoted string literals."""
        in_quote = None
        escaped = False
        for idx, ch in enumerate(line):
            if in_quote:
                if in_quote == "`" and ch == "\\" and not escaped:
                    escaped = True
                    continue
                if ch == in_quote and not escaped:
                    in_quote = None
                escaped = False
            else:
                if ch in ("'", '"', "`"):
                    in_quote = ch
                elif ch == ";":
                    return line[:idx].strip()
        return line.strip()

    @staticmethod
    def _decode_string_literal(token):
        """Decode `'...'`, `"..."`, or `` `...` `` string literal to list of byte ints."""
        q = token[0]
        inner = token[1:-1]
        if q != "`":
            return [ord(c) & 0xFF for c in inner]
        out = []
        i = 0
        escapes = {"n": 10, "r": 13, "t": 9, "0": 0, "\\": 92, "`": 96, "'": 39, '"': 34}
        while i < len(inner):
            ch = inner[i]
            if ch == "\\" and i + 1 < len(inner):
                nxt = inner[i + 1]
                if nxt in escapes:
                    out.append(escapes[nxt])
                    i += 2
                    continue
                if nxt == "x" and i + 3 < len(inner):
                    try:
                        out.append(int(inner[i + 2:i + 4], 16))
                        i += 4
                        continue
                    except ValueError:
                        pass
            out.append(ord(ch) & 0xFF)
            i += 1
        return out

    @staticmethod
    def split_operands(text):
        """Split comma-separated operands while preserving strings and `[...]` / `(...)`."""
        if not text or not text.strip():
            return []
        operands = []
        current = []
        in_quote = None
        escaped = False
        bracket_depth = 0
        paren_depth = 0
        for ch in text:
            if in_quote:
                current.append(ch)
                if in_quote == "`" and ch == "\\" and not escaped:
                    escaped = True
                    continue
                if ch == in_quote and not escaped:
                    in_quote = None
                escaped = False
            else:
                if ch in ("'", '"', "`"):
                    in_quote = ch
                    current.append(ch)
                elif ch == "[":
                    bracket_depth += 1
                    current.append(ch)
                elif ch == "]":
                    bracket_depth = max(0, bracket_depth - 1)
                    current.append(ch)
                elif ch == "(":
                    paren_depth += 1
                    current.append(ch)
                elif ch == ")":
                    paren_depth = max(0, paren_depth - 1)
                    current.append(ch)
                elif ch == "," and bracket_depth == 0 and paren_depth == 0:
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
        """Uppercase operand tokens outside quoted literals."""
        out = []
        in_quote = None
        escaped = False
        for ch in op:
            if in_quote:
                out.append(ch)
                if in_quote == "`" and ch == "\\" and not escaped:
                    escaped = True
                    continue
                if ch == in_quote and not escaped:
                    in_quote = None
                escaped = False
            else:
                if ch in ("'", '"', "`"):
                    in_quote = ch
                    out.append(ch)
                else:
                    out.append(ch.upper())
        return "".join(out).strip()

    # ------------------------------------------------------------------
    # Constant expression parser (+ - * / % << >> & | ^ ~)
    # ------------------------------------------------------------------
    def _parse_single_atom(self, s, equ_table=None, variables=None, current_offset=0, section_start=0):
        if len(s) >= 3 and s[0] == s[-1] and s[0] in ("'", '"', "`"):
            bts = self._decode_string_literal(s)
            val = 0
            for b in bts[:8]:
                val = (val << 8) | b
            return val

        upper = s.upper()
        if upper == "$":
            return current_offset
        if upper == "$$":
            return section_start
        if equ_table and upper in equ_table:
            return equ_table[upper]
        if variables and upper in variables:
            return variables[upper]["offset"]

        if upper.startswith("0X"):
            return int(upper[2:], 16)
        if upper.startswith("0B") and len(upper) > 2 and all(c in "01" for c in upper[2:]):
            return int(upper[2:], 2)
        if upper.endswith("H") and upper not in self.REGISTERS and re.fullmatch(r"[0-9][0-9A-F]*H", upper):
            return int(upper[:-1], 16)
        if upper.endswith("B") and len(upper) > 1 and all(c in "01" for c in upper[:-1]):
            return int(upper[:-1], 2)
        if upper.endswith(("O", "Q")) and len(upper) > 1 and all(c in "01234567" for c in upper[:-1]):
            return int(upper[:-1], 8)
        if upper.endswith("D") and upper[:-1].isdigit():
            return int(upper[:-1], 10)
        return int(upper, 10)

    def parse_number(self, token, equ_table=None, variables=None, current_offset=0, section_start=0):
        """Parse integer constants, char literals, EQU constants, `$`, `$$`, and expressions."""
        s = token.strip()
        if not s:
            raise ValueError("Empty numeric expression")

        # Fast path for single quoted literal
        if len(s) >= 3 and s[0] == s[-1] and s[0] in ("'", '"', "`"):
            return self._parse_single_atom(s, equ_table, variables, current_offset, section_start)

        # Tokenize expression into atoms & operators
        toks = []
        i = 0
        n = len(s)
        while i < n:
            ch = s[i]
            if ch.isspace():
                i += 1
                continue
            if ch in ("'", '"', "`"):
                j = i + 1
                esc = False
                while j < n:
                    if ch == "`" and s[j] == "\\" and not esc:
                        esc = True
                        j += 1
                        continue
                    if s[j] == ch and not esc:
                        j += 1
                        break
                    esc = False
                    j += 1
                toks.append(("NUM", self._parse_single_atom(s[i:j], equ_table, variables, current_offset, section_start)))
                i = j
                continue
            if s[i:i + 2] in ("<<", ">>", "//", "$$"):
                op = s[i:i + 2]
                if op == "$$":
                    toks.append(("NUM", section_start))
                else:
                    toks.append(("OP", op))
                i += 2
                continue
            if ch in "+-*/%&|^~()":
                toks.append(("OP", ch))
                i += 1
                continue
            if ch == "$":
                toks.append(("NUM", current_offset))
                i += 1
                continue
            j = i
            while j < n and (s[j].isalnum() or s[j] in "_.$?@"):
                j += 1
            if j == i:
                raise ValueError(f"Unexpected token in expression: {s[i:]}")
            word = s[i:j]
            toks.append(("NUM", self._parse_single_atom(word, equ_table, variables, current_offset, section_start)))
            i = j

        pos = [0]

        def peek():
            return toks[pos[0]] if pos[0] < len(toks) else None

        def consume():
            t = toks[pos[0]]
            pos[0] += 1
            return t

        def parse_bitor():
            val = parse_bitxor()
            while peek() == ("OP", "|"):
                consume()
                val |= parse_bitxor()
            return val

        def parse_bitxor():
            val = parse_bitand()
            while peek() == ("OP", "^"):
                consume()
                val ^= parse_bitand()
            return val

        def parse_bitand():
            val = parse_shift()
            while peek() == ("OP", "&"):
                consume()
                val &= parse_shift()
            return val

        def parse_shift():
            val = parse_add()
            while peek() in (("OP", "<<"), ("OP", ">>")):
                op = consume()[1]
                rhs = parse_add()
                val = (val << rhs) if op == "<<" else (val >> rhs)
            return val

        def parse_add():
            val = parse_mul()
            while peek() in (("OP", "+"), ("OP", "-")):
                op = consume()[1]
                rhs = parse_mul()
                val = (val + rhs) if op == "+" else (val - rhs)
            return val

        def parse_mul():
            val = parse_unary()
            while peek() in (("OP", "*"), ("OP", "/"), ("OP", "//"), ("OP", "%")):
                op = consume()[1]
                rhs = parse_unary()
                if op == "*":
                    val *= rhs
                elif op in ("/", "//"):
                    if rhs == 0:
                        raise ValueError("Division by zero in constant expression")
                    val //= rhs
                else:
                    if rhs == 0:
                        raise ValueError("Modulo by zero in constant expression")
                    val %= rhs
            return val

        def parse_unary():
            t = peek()
            if t == ("OP", "+"):
                consume()
                return parse_unary()
            if t == ("OP", "-"):
                consume()
                return -parse_unary()
            if t == ("OP", "~"):
                consume()
                return ~parse_unary()
            if t == ("OP", "("):
                consume()
                val = parse_bitor()
                if peek() != ("OP", ")"):
                    raise ValueError("Missing closing ')' in expression")
                consume()
                return val
            if t and t[0] == "NUM":
                consume()
                return t[1]
            raise ValueError(f"Invalid expression: {token}")

        result = parse_bitor()
        if pos[0] != len(toks):
            raise ValueError(f"Unexpected trailing tokens in expression: {token}")
        return result

    # ------------------------------------------------------------------
    # NASM Macro & Define Preprocessor
    # ------------------------------------------------------------------
    def _preprocess(self, raw_lines):
        """Expand %define, %assign, and %macro/%endmacro while tracking source line numbers."""
        macros = {}   # name -> {"min_args": int, "max_args": int|None, "body": [str]}
        defines = {}  # name -> str
        output = []   # [(source_line_num, text)]
        diagnostics = []
        macro_uid = [0]

        def apply_defines(text):
            if not defines or text.lstrip().startswith("%"):
                return text
            # Replace whole word tokens outside string literals
            out = []
            i = 0
            n = len(text)
            in_q = None
            while i < n:
                ch = text[i]
                if in_q:
                    out.append(ch)
                    if ch == in_q:
                        in_q = None
                    i += 1
                    continue
                if ch in ("'", '"', "`"):
                    in_q = ch
                    out.append(ch)
                    i += 1
                    continue
                if ch.isalpha() or ch in ("_", "."):
                    j = i
                    while j < n and (text[j].isalnum() or text[j] in ("_", ".")):
                        j += 1
                    word = text[i:j]
                    out.append(defines.get(word, defines.get(word.upper(), word)))
                    i = j
                    continue
                out.append(ch)
                i += 1
            return "".join(out)

        def parse_macro_header(arg_spec):
            s = arg_spec.strip()
            if not s:
                return 0, 0
            if s.endswith("+"):
                base = int(s[:-1])
                return base, None
            if "-" in s:
                lo, hi = s.split("-", 1)
                return int(lo), (None if hi == "*" else int(hi))
            val = int(s)
            return val, val

        def expand_lines(lines_with_nums, depth=0):
            if depth > 24:
                diagnostics.append({
                    "line": lines_with_nums[0][0] if lines_with_nums else 1,
                    "severity": "error",
                    "message": "Macro recursion depth limit exceeded",
                })
                return

            idx = 0
            while idx < len(lines_with_nums):
                line_num, raw_line = lines_with_nums[idx]
                cleaned = self.strip_comment(raw_line)
                if not cleaned:
                    idx += 1
                    continue

                # %macro name arg_spec
                m_start = re.match(r"^%macro\s+([A-Za-z_.$?@][A-Za-z0-9_.$?@]*)(?:\s+(.*))?$", cleaned, re.IGNORECASE)
                if m_start:
                    m_name = m_start.group(1).upper()
                    arg_spec = (m_start.group(2) or "0").strip().split()[0]
                    try:
                        min_a, max_a = parse_macro_header(arg_spec)
                    except ValueError:
                        diagnostics.append({"line": line_num, "severity": "error", "message": f"Invalid %macro arg count '{arg_spec}'"})
                        min_a, max_a = 0, None
                    body = []
                    idx += 1
                    closed = False
                    while idx < len(lines_with_nums):
                        b_ln, b_raw = lines_with_nums[idx]
                        b_clean = self.strip_comment(b_raw)
                        if re.match(r"^%endmacro\b", b_clean, re.IGNORECASE):
                            closed = True
                            break
                        body.append((b_ln, b_raw))
                        idx += 1
                    if not closed:
                        diagnostics.append({"line": line_num, "severity": "error", "message": f"Unclosed %macro '{m_name}' (missing %endmacro)"})
                    macros[m_name] = {"min": min_a, "max": max_a, "body": body}
                    idx += 1
                    continue

                # %define / %idefine
                d_match = re.match(r"^%i?define\s+([A-Za-z_][A-Za-z0-9_]*)\s*(.*)$", cleaned, re.IGNORECASE)
                if d_match:
                    defines[d_match.group(1)] = d_match.group(2).strip()
                    idx += 1
                    continue

                # %assign
                a_match = re.match(r"^%assign\s+([A-Za-z_][A-Za-z0-9_]*)\s+(.+)$", cleaned, re.IGNORECASE)
                if a_match:
                    try:
                        val = self.parse_number(a_match.group(2).strip(), {k: int(v) for k, v in defines.items() if v.lstrip("+-").isdigit()})
                        defines[a_match.group(1)] = str(val)
                    except Exception:
                        defines[a_match.group(1)] = a_match.group(2).strip()
                    idx += 1
                    continue

                if cleaned.startswith("%"):
                    idx += 1
                    continue

                # Check macro invocation: optional label + macro_name + args
                text_sub = apply_defines(cleaned)
                leading_labels = ""
                rem = text_sub
                while True:
                    lbl_m = re.match(r"^([A-Za-z_.$?@][A-Za-z0-9_.$?@]*:)(.*)$", rem)
                    if not lbl_m:
                        break
                    leading_labels += lbl_m.group(1) + " "
                    rem = lbl_m.group(2).strip()

                parts = rem.split(None, 1)
                first_tok = parts[0].upper() if parts else ""
                if first_tok in macros:
                    if leading_labels.strip():
                        output.append((line_num, leading_labels.strip()))
                    macro = macros[first_tok]
                    arg_str = parts[1] if len(parts) > 1 else ""
                    args = self.split_operands(arg_str)
                    if len(args) < macro["min"] or (macro["max"] is not None and len(args) > macro["max"]):
                        diagnostics.append({
                            "line": line_num,
                            "severity": "error",
                            "message": f"Macro '{first_tok}' expects {macro['min']}" + (f"-{macro['max']}" if macro['max'] != macro['min'] else "") + f" arg(s), got {len(args)}",
                        })
                    macro_uid[0] += 1
                    uid = macro_uid[0]
                    expanded_body = []
                    for _, b_raw in macro["body"]:
                        b_clean = self.strip_comment(b_raw)
                        if not b_clean:
                            continue
                        # Substitute %%local_label -> ..@uid.local_label
                        sub = re.sub(r"%%([A-Za-z_][A-Za-z0-9_]*)", lambda m: f"..@{uid}.{m.group(1)}", b_clean)
                        # Substitute %1..%9 and %0
                        sub = sub.replace("%0", str(len(args)))
                        sub = re.sub(
                            r"%([1-9][0-9]*)",
                            lambda m: args[int(m.group(1)) - 1] if int(m.group(1)) - 1 < len(args) else "",
                            sub,
                        )
                        expanded_body.append((line_num, sub))
                    expand_lines(expanded_body, depth + 1)
                    idx += 1
                    continue

                output.append((line_num, text_sub))
                idx += 1

        numbered = [(i + 1, line) for i, line in enumerate(raw_lines)]
        expand_lines(numbered, 0)
        return output, diagnostics, list(macros.keys())

    # ------------------------------------------------------------------
    # Data encoding (DB, DW, DD, DQ)
    # ------------------------------------------------------------------
    def _encode_data_items(self, raw_expr, unit_size, equ_table, variables, data_offset, section_start=0):
        """Encode DB/DW/DD/DQ item list including strings and `N DUP(...)`."""
        items = self.split_operands(raw_expr)
        output = bytearray()

        def emit_unit(val):
            for shift in range(0, unit_size * 8, 8):
                output.append((val >> shift) & 0xFF)

        for item in items:
            stripped = item.strip()
            if not stripped:
                continue

            dup_match = re.match(r"^(.+?)\s+DUP\s*\((.*)\)$", stripped, re.IGNORECASE)
            if dup_match:
                count_expr = dup_match.group(1).strip()
                inner_expr = dup_match.group(2).strip()
                count = max(0, self.parse_number(count_expr, equ_table, variables, data_offset + len(output), section_start))
                inner_bytes = self._encode_data_items(inner_expr, unit_size, equ_table, variables, data_offset, section_start)
                if len(inner_bytes) == 0:
                    inner_bytes = bytearray(unit_size)
                for _ in range(count):
                    output.extend(inner_bytes)
                continue

            if stripped == "?":
                emit_unit(0)
                continue

            if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in ("'", '"', "`"):
                bts = self._decode_string_literal(stripped)
                if unit_size == 1:
                    output.extend(bts)
                else:
                    for b in bts:
                        emit_unit(b)
                continue

            val = self.parse_number(stripped, equ_table, variables, data_offset + len(output), section_start)
            emit_unit(val)

        return output

    # ------------------------------------------------------------------
    # Single-line instruction parser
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
    def parse_program(self, code, mode="auto"):
        """Parse full x86-64 NASM or 8086 MASM assembly source."""
        arch = self.detect_arch(code, mode)
        raw_lines = code.splitlines()
        expanded_lines, pre_diags, macro_names = self._preprocess(raw_lines)

        program = []
        labels = {}
        variables = {}
        equ_table = {}
        data_writes = []
        diagnostics = list(pre_diags)

        if arch == "x64":
            data_base = 0x00401000
            bss_base = 0x00410000
            code_base = 0x00400000
            stack_size = 0x007FFFF0
        else:
            data_base = 0x0200
            bss_base = 0x2000
            code_base = 0x0000
            stack_size = 0xFFFE

        data_cursor = data_base
        bss_cursor = bss_base
        code_cursor = code_base
        current_section = "text" if arch == "x64" else "code"
        entry_label = None
        current_global_label = ""
        pending_data_label = None

        def active_cursor():
            if current_section == "bss":
                return bss_cursor
            if current_section == "data":
                return data_cursor
            return code_cursor

        def active_section_start():
            if current_section == "bss":
                return bss_base
            if current_section == "data":
                return data_base
            return code_base

        def scope_label(lbl):
            u = lbl.upper()
            if u.startswith(".") and not u.startswith("..@") and current_global_label:
                return f"{current_global_label}{u}"
            return u

        for line_number, cleaned in expanded_lines:
            if not cleaned:
                continue
            upper = cleaned.upper()

            # MASM/NASM header & section directives
            if (
                upper.startswith(".MODEL") or upper.startswith("ASSUME")
                or upper.startswith("TITLE") or upper.startswith("NAME")
                or upper.startswith("PAGE") or upper.startswith("BITS ")
                or upper.startswith("USE64") or upper.startswith("USE32")
                or upper.startswith("DEFAULT ") or upper.startswith("EXTERN ")
                or upper.startswith("EXTRN ")
            ):
                continue

            if upper.startswith("GLOBAL "):
                arg = upper[7:].strip().split(",")[0].strip()
                if arg:
                    entry_label = arg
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

            sec_match = re.match(r"^(?:SECTION|SEGMENT)\s+(\.?[A-Z0-9_]+)", upper)
            if sec_match:
                sec = sec_match.group(1)
                if "BSS" in sec:
                    current_section = "bss"
                elif "DATA" in sec or "RODATA" in sec:
                    current_section = "data"
                else:
                    current_section = "text"
                pending_data_label = None
                continue

            if upper in (".DATA", ".DATA?", ".RODATA"):
                current_section = "bss" if upper == ".DATA?" else "data"
                pending_data_label = None
                continue

            if upper in (".BSS",):
                current_section = "bss"
                pending_data_label = None
                continue

            if upper in (".CODE", ".TEXT"):
                current_section = "text"
                pending_data_label = None
                continue

            if re.match(r"^[A-Z_.$?@][A-Z0-9_.$?@]*\s+SEGMENT\b", upper):
                current_section = "text" if "CODE" in upper else "data"
                pending_data_label = None
                continue

            if upper == "ENDS" or re.match(r"^[A-Z_.$?@][A-Z0-9_.$?@]*\s+ENDS$", upper):
                current_section = "text"
                pending_data_label = None
                continue

            if upper == "END" or upper.startswith("END "):
                parts = upper.split(None, 1)
                if len(parts) == 2 and parts[1].strip():
                    entry_label = parts[1].strip()
                continue

            if upper.startswith("ORG "):
                arg = upper[4:].strip()
                try:
                    val = self.parse_number(arg, equ_table)
                    if current_section == "data":
                        data_cursor = val
                    elif current_section == "bss":
                        bss_cursor = val
                    else:
                        code_cursor = val
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"Invalid ORG value: {err}"})
                continue

            # EQU constant: `NAME[:] EQU expr`
            equ_match = re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*):?\s+EQU\s+(.+)$", cleaned, re.IGNORECASE)
            if equ_match:
                name = equ_match.group(1).upper()
                expr = equ_match.group(2).strip()
                try:
                    equ_table[name] = self.parse_number(expr, equ_table, variables, active_cursor(), active_section_start())
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"EQU error for {name}: {err}"})
                continue

            # PROC / ENDP
            proc_match = re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*)\s+PROC\b", upper)
            if proc_match:
                proc_name = proc_match.group(1)
                current_global_label = proc_name
                labels[proc_name] = len(program)
                continue

            if re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*\s+)?ENDP\b", upper):
                continue

            # TIMES N <statement> (with optional leading label `arr[:] times N ...`)
            times_repeat = 1
            stmt_line = cleaned
            times_match = re.match(
                r"^(?:([A-Z_.$?@][A-Z0-9_.$?@]*):?\s+)?TIMES\s+(.+?)\s+((?:DB|DW|DD|DQ|RESB|RESW|RESD|RESQ|[A-Z_][A-Z0-9_]*)\b.*)$",
                cleaned,
                re.IGNORECASE,
            )
            if times_match:
                if times_match.group(1):
                    pending_data_label = times_match.group(1).upper()
                try:
                    times_repeat = max(0, self.parse_number(times_match.group(2), equ_table, variables, active_cursor(), active_section_start()))
                    stmt_line = times_match.group(3).strip()
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"Invalid TIMES count: {err}"})
                    continue

            # BSS reservation: `[VAR[:]] RESB|RESW|RESD|RESQ count`
            res_match = re.match(
                r"^(?:([A-Z_.$?@][A-Z0-9_.$?@]*):?\s+)?(RESB|RESW|RESD|RESQ)\s+(.+)$",
                stmt_line,
                re.IGNORECASE,
            )
            if res_match:
                var_name = (res_match.group(1).upper() if res_match.group(1) else pending_data_label)
                pending_data_label = None
                directive = res_match.group(2).upper()
                count_expr = res_match.group(3).strip()
                unit_size = {"RESB": 1, "RESW": 2, "RESD": 4, "RESQ": 8}[directive]
                try:
                    cnt = max(0, self.parse_number(count_expr, equ_table, variables, bss_cursor, bss_base)) * times_repeat
                    total_bytes = cnt * unit_size
                    cur = bss_cursor if current_section == "bss" else data_cursor
                    if var_name:
                        variables[var_name] = {
                            "offset": cur,
                            "size": unit_size,
                            "count": total_bytes,
                            "line": line_number,
                            "section": current_section,
                        }
                    if total_bytes > 0:
                        data_writes.append((cur, bytes(total_bytes)))
                    if current_section == "bss":
                        bss_cursor += total_bytes
                    else:
                        data_cursor += total_bytes
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"BSS reservation error: {err}"})
                continue

            # Data definitions: `[VAR[:]] DB|DW|DD|DQ expr` (with optional TIMES)
            data_match = re.match(
                r"^(?:([A-Z_.$?@][A-Z0-9_.$?@]*):?\s+)?(DB|DW|DD|DQ)\s+(.+)$",
                stmt_line,
                re.IGNORECASE,
            )
            if data_match:
                var_name = (data_match.group(1).upper() if data_match.group(1) else pending_data_label)
                pending_data_label = None
                directive = data_match.group(2).upper()
                expr = data_match.group(3).strip()
                unit_size = {"DB": 1, "DW": 2, "DD": 4, "DQ": 8}[directive]
                try:
                    encoded = self._encode_data_items(expr, unit_size, equ_table, variables, data_cursor, data_base)
                    if times_repeat != 1:
                        encoded = bytearray(bytes(encoded) * times_repeat)
                    if var_name:
                        variables[var_name] = {
                            "offset": data_cursor,
                            "size": unit_size,
                            "count": len(encoded),
                            "line": line_number,
                            "section": "data",
                        }
                    data_writes.append((data_cursor, bytes(encoded)))
                    data_cursor += len(encoded)
                except ValueError as err:
                    diagnostics.append({"line": line_number, "severity": "error", "message": f"Data definition error: {err}"})
                continue

            # Leading label(s): `LABEL: ...`
            remainder = stmt_line
            while True:
                lbl_match = re.match(r"^([A-Z_.$?@][A-Z0-9_.$?@]*):(.*)$", remainder, re.IGNORECASE)
                if not lbl_match:
                    break
                raw_lbl = lbl_match.group(1).upper()
                if current_section in ("data", "bss"):
                    pending_data_label = raw_lbl
                    if current_section == "data":
                        variables[raw_lbl] = {"offset": data_cursor, "size": 1, "count": 0, "line": line_number, "section": "data"}
                    else:
                        variables[raw_lbl] = {"offset": bss_cursor, "size": 1, "count": 0, "line": line_number, "section": "bss"}
                else:
                    if not raw_lbl.startswith("."):
                        current_global_label = raw_lbl
                    full_lbl = scope_label(raw_lbl)
                    labels[full_lbl] = len(program)
                remainder = lbl_match.group(2).strip()
                if not remainder:
                    break

            if not remainder:
                continue

            pending_data_label = None

            # Re-check data/res after stripped label on same line (`lbl: db ...`)
            sub_res = re.match(r"^(RESB|RESW|RESD|RESQ)\s+(.+)$", remainder, re.IGNORECASE)
            if sub_res:
                continue

            # Parse instruction (repeating if TIMES N > 1)
            parsed_template = self.parse_line(remainder)
            if not parsed_template:
                continue

            for _rep_i in range(max(1, times_repeat)):
                parsed = {
                    "prefix": parsed_template["prefix"],
                    "instruction": parsed_template["instruction"],
                    "operands": list(parsed_template["operands"]),
                    "line_number": line_number,
                    "original": remainder if times_repeat == 1 else f"times {times_repeat} {remainder}",
                    "address": code_cursor,
                    "index": len(program),
                    "scope_label": current_global_label,
                }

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
                    cycles = 1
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

                code_cursor += byte_len
                program.append(parsed)

        # Second pass: resolve/validate branch labels (including NASM .local labels)
        for instr in program:
            name = instr["instruction"]
            ops = instr["operands"]
            if name in self.BRANCH_INSTRUCTIONS and len(ops) == 1:
                target = ops[0]
                for qual in ("SHORT ", "NEAR PTR ", "FAR PTR ", "NEAR ", "FAR "):
                    if target.startswith(qual):
                        target = target[len(qual):].strip()
                        break
                if target == "$":
                    continue
                if target in self.REGISTERS or target.startswith("[") or "PTR" in target:
                    continue
                resolved_target = target
                if target.startswith(".") and not target.startswith("..@") and instr.get("scope_label"):
                    scoped = f"{instr['scope_label']}{target}"
                    if scoped in labels:
                        resolved_target = scoped
                        ops[0] = scoped
                if resolved_target not in labels and resolved_target not in equ_table:
                    try:
                        self.parse_number(resolved_target, equ_table, variables, instr["address"])
                    except ValueError:
                        diagnostics.append({
                            "line": instr["line_number"],
                            "severity": "error",
                            "message": f"Unresolved jump/call label '{target}'",
                        })

        start_index = 0
        if entry_label and entry_label in labels:
            start_index = labels[entry_label]
        elif "_START" in labels:
            start_index = labels["_START"]
        elif "MAIN" in labels:
            start_index = labels["MAIN"]

        self.last_assembly = {
            "arch": arch,
            "program": program,
            "labels": labels,
            "variables": variables,
            "equ_table": equ_table,
            "macros": macro_names,
            "data_writes": data_writes,
            "data_base": data_base,
            "bss_base": bss_base,
            "stack_size": stack_size,
            "start_index": start_index,
            "diagnostics": diagnostics,
        }
        return program
