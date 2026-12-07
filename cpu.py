"""CPU state for x86-64 (flat 64-bit) and 8086 (16-bit segmented) modes."""


class SparseMemory:
    """Page-backed 64-bit sparse virtual memory (4 KB pages)."""

    PAGE_SHIFT = 12
    PAGE_SIZE = 1 << PAGE_SHIFT
    PAGE_MASK = PAGE_SIZE - 1

    def __init__(self):
        self._pages = {}

    def clear(self):
        self._pages.clear()

    def __getitem__(self, addr):
        a = addr & 0xFFFFFFFFFFFFFFFF
        page = self._pages.get(a >> self.PAGE_SHIFT)
        if page is None:
            return 0
        return page[a & self.PAGE_MASK]

    def __setitem__(self, addr, value):
        a = addr & 0xFFFFFFFFFFFFFFFF
        v = int(value) & 0xFF
        pidx = a >> self.PAGE_SHIFT
        page = self._pages.get(pidx)
        if page is None:
            if v == 0:
                return
            page = bytearray(self.PAGE_SIZE)
            self._pages[pidx] = page
        page[a & self.PAGE_MASK] = v


class CPU8086:
    """Simulates Intel x86-64 and 8086 registers, flags, sparse 64-bit/1MB memory, and I/O."""

    REGISTERS_64 = (
        "RAX", "RBX", "RCX", "RDX",
        "RSI", "RDI", "RBP", "RSP",
        "R8", "R9", "R10", "R11",
        "R12", "R13", "R14", "R15",
        "RIP",
    )

    REGISTERS_32 = {
        "EAX": "RAX", "EBX": "RBX", "ECX": "RCX", "EDX": "RDX",
        "ESI": "RSI", "EDI": "RDI", "EBP": "RBP", "ESP": "RSP",
        "R8D": "R8", "R9D": "R9", "R10D": "R10", "R11D": "R11",
        "R12D": "R12", "R13D": "R13", "R14D": "R14", "R15D": "R15",
        "EIP": "RIP",
    }

    REGISTERS_16 = (
        "AX", "BX", "CX", "DX",
        "SI", "DI", "SP", "BP", "IP",
        "CS", "DS", "SS", "ES",
    )

    REGISTERS_16_TO_64 = {
        "AX": "RAX", "BX": "RBX", "CX": "RCX", "DX": "RDX",
        "SI": "RSI", "DI": "RDI", "BP": "RBP", "SP": "RSP", "IP": "RIP",
        "R8W": "R8", "R9W": "R9", "R10W": "R10", "R11W": "R11",
        "R12W": "R12", "R13W": "R13", "R14W": "R14", "R15W": "R15",
    }

    REGISTERS_8 = {
        "AL": ("RAX", 0), "AH": ("RAX", 8),
        "BL": ("RBX", 0), "BH": ("RBX", 8),
        "CL": ("RCX", 0), "CH": ("RCX", 8),
        "DL": ("RDX", 0), "DH": ("RDX", 8),
        "SIL": ("RSI", 0), "DIL": ("RDI", 0),
        "BPL": ("RBP", 0), "SPL": ("RSP", 0),
        "R8B": ("R8", 0), "R9B": ("R9", 0), "R10B": ("R10", 0), "R11B": ("R11", 0),
        "R12B": ("R12", 0), "R13B": ("R13", 0), "R14B": ("R14", 0), "R15B": ("R15", 0),
    }

    SEGMENT_REGISTERS = ("CS", "DS", "SS", "ES")

    FLAG_BITS = {
        "CF": 0,
        "PF": 2,
        "AF": 4,
        "ZF": 6,
        "SF": 7,
        "TF": 8,
        "IF": 9,
        "DF": 10,
        "OF": 11,
    }

    MEMORY_SIZE = 0x100000  # 1 MB for 8086 segmented compatibility
    DEFAULT_X64_RSP = 0x007FFFF0

    def __init__(self):
        self.memory = SparseMemory()
        self.arch = "x64"
        self.reset("x64")

    def reset(self, arch=None):
        """Reset all registers, flags, memory, ports, and execution tracking."""
        if arch is not None:
            self.arch = arch

        self.registers_64 = {r: 0 for r in self.REGISTERS_64}
        self.segment_registers = {"CS": 0, "DS": 0, "SS": 0, "ES": 0}

        if self.arch == "x64":
            self.registers_64["RSP"] = self.DEFAULT_X64_RSP
        else:
            self.registers_64["RSP"] = 0xFFFE

        self.flags = {
            "CF": 0, "PF": 0, "AF": 0, "ZF": 0, "SF": 0,
            "TF": 0, "IF": 1, "DF": 0, "OF": 0,
        }

        self.memory.clear()
        self.ports = [0] * 256

        self.halted = False
        self.exit_code = None
        self.waiting_for_input = None
        self.input_buffer = []
        self.console_output = ""

        self.cycle_count = 0
        self.instruction_count = 0
        self.last_changed_registers = []
        self.last_changed_flags = []
        self.last_mem_writes = []
        self.last_alu_detail = None
        self._step_mem_undo = []

    @property
    def registers(self):
        """Backwards-compatible 16-bit view of core + segment registers."""
        view = {
            "AX": self.registers_64["RAX"] & 0xFFFF,
            "BX": self.registers_64["RBX"] & 0xFFFF,
            "CX": self.registers_64["RCX"] & 0xFFFF,
            "DX": self.registers_64["RDX"] & 0xFFFF,
            "SI": self.registers_64["RSI"] & 0xFFFF,
            "DI": self.registers_64["RDI"] & 0xFFFF,
            "SP": self.registers_64["RSP"] & 0xFFFF,
            "BP": self.registers_64["RBP"] & 0xFFFF,
            "IP": self.registers_64["RIP"] & 0xFFFF,
        }
        view.update(self.segment_registers)
        return view

    @registers.setter
    def registers(self, mapping):
        for k, v in mapping.items():
            upper = k.upper()
            if upper in self.segment_registers:
                self.segment_registers[upper] = int(v) & 0xFFFF
            elif upper in self.REGISTERS_16_TO_64:
                parent = self.REGISTERS_16_TO_64[upper]
                self.registers_64[parent] = (self.registers_64[parent] & ~0xFFFF) | (int(v) & 0xFFFF)
            elif upper in self.registers_64:
                self.registers_64[upper] = int(v) & 0xFFFFFFFFFFFFFFFF

    # ------------------------------------------------------------------
    # Register access (64-bit, 32-bit, 16-bit, 8-bit)
    # ------------------------------------------------------------------
    def is_valid_register(self, name):
        upper = name.upper()
        return (
            upper in self.registers_64
            or upper in self.REGISTERS_32
            or upper in self.REGISTERS_16_TO_64
            or upper in self.segment_registers
            or upper in self.REGISTERS_8
        )

    def get_register_width(self, name):
        upper = name.upper()
        if upper in self.REGISTERS_8:
            return 8
        if upper in self.REGISTERS_16_TO_64 or upper in self.segment_registers:
            return 16
        if upper in self.REGISTERS_32:
            return 32
        if upper in self.registers_64:
            return 64
        raise ValueError(f"Invalid register: {name}")

    def get_register(self, name):
        upper = name.upper()
        if upper in self.registers_64:
            return self.registers_64[upper]
        if upper in self.REGISTERS_32:
            return self.registers_64[self.REGISTERS_32[upper]] & 0xFFFFFFFF
        if upper in self.REGISTERS_16_TO_64:
            return self.registers_64[self.REGISTERS_16_TO_64[upper]] & 0xFFFF
        if upper in self.segment_registers:
            return self.segment_registers[upper]
        if upper in self.REGISTERS_8:
            parent, shift = self.REGISTERS_8[upper]
            return (self.registers_64[parent] >> shift) & 0xFF
        raise ValueError(f"Invalid register: {name}")

    def _mark_changed(self, *names):
        for tag in names:
            if tag not in self.last_changed_registers:
                self.last_changed_registers.append(tag)

    def set_register(self, name, value):
        upper = name.upper()
        val = int(value)
        if upper in self.registers_64:
            self.registers_64[upper] = val & 0xFFFFFFFFFFFFFFFF
            self._mark_changed(upper)
            return
        if upper in self.REGISTERS_32:
            parent = self.REGISTERS_32[upper]
            # x86-64 architectural rule: writing a 32-bit GPR zero-extends into 64 bits
            self.registers_64[parent] = val & 0xFFFFFFFF
            self._mark_changed(parent, upper)
            return
        if upper in self.REGISTERS_16_TO_64:
            parent = self.REGISTERS_16_TO_64[upper]
            self.registers_64[parent] = (self.registers_64[parent] & ~0xFFFF) | (val & 0xFFFF)
            self._mark_changed(parent, upper)
            return
        if upper in self.segment_registers:
            self.segment_registers[upper] = val & 0xFFFF
            self._mark_changed(upper)
            return
        if upper in self.REGISTERS_8:
            parent, shift = self.REGISTERS_8[upper]
            byte_val = val & 0xFF
            mask = ~(0xFF << shift) & 0xFFFFFFFFFFFFFFFF
            self.registers_64[parent] = (self.registers_64[parent] & mask) | (byte_val << shift)
            self._mark_changed(parent, upper)
            return
        raise ValueError(f"Invalid register: {name}")

    # ------------------------------------------------------------------
    # Memory access (flat 64-bit and segmented 8086)
    # ------------------------------------------------------------------
    def _mask_addr(self, addr):
        if self.arch == "8086":
            return addr & 0xFFFFF
        return addr & 0xFFFFFFFFFFFFFFFF

    def physical_address(self, segment_name, offset):
        if self.arch == "8086":
            seg_val = self.segment_registers[segment_name.upper()]
            return ((seg_val << 4) + (offset & 0xFFFF)) & 0xFFFFF
        return offset & 0xFFFFFFFFFFFFFFFF

    def begin_step_tracking(self):
        self.last_changed_registers = []
        self.last_changed_flags = []
        self.last_mem_writes = []
        self._step_mem_undo = []

    def read_byte(self, phys_addr):
        return self.memory[self._mask_addr(phys_addr)]

    def write_byte(self, phys_addr, value, record_undo=True):
        addr = self._mask_addr(phys_addr)
        new_val = int(value) & 0xFF
        old_val = self.memory[addr]
        if record_undo:
            self._step_mem_undo.append((addr, old_val))
            self.last_mem_writes.append(addr)
        self.memory[addr] = new_val

    def read_int(self, phys_addr, width):
        num_bytes = width // 8
        val = 0
        for i in range(num_bytes):
            val |= self.read_byte(phys_addr + i) << (8 * i)
        return val

    def write_int(self, phys_addr, value, width, record_undo=True):
        num_bytes = width // 8
        val = int(value)
        for i in range(num_bytes):
            self.write_byte(phys_addr + i, (val >> (8 * i)) & 0xFF, record_undo=record_undo)

    def read_word(self, phys_addr):
        return self.read_int(phys_addr, 16)

    def write_word(self, phys_addr, value, record_undo=True):
        self.write_int(phys_addr, value, 16, record_undo=record_undo)

    def read_dword(self, phys_addr):
        return self.read_int(phys_addr, 32)

    def write_dword(self, phys_addr, value, record_undo=True):
        self.write_int(phys_addr, value, 32, record_undo=record_undo)

    def read_qword(self, phys_addr):
        return self.read_int(phys_addr, 64)

    def write_qword(self, phys_addr, value, record_undo=True):
        self.write_int(phys_addr, value, 64, record_undo=record_undo)

    def load_bytes(self, phys_addr, data):
        """Load initial data into memory without recording step undo."""
        for idx, b in enumerate(data):
            self.memory[self._mask_addr(phys_addr + idx)] = b & 0xFF

    # ------------------------------------------------------------------
    # Stack operations
    # ------------------------------------------------------------------
    def push_word(self, value):
        sp = (self.get_register("SP") - 2) & 0xFFFF
        self.set_register("SP", sp)
        phys = self.physical_address("SS", sp)
        self.write_word(phys, value)

    def pop_word(self):
        sp = self.get_register("SP")
        phys = self.physical_address("SS", sp)
        value = self.read_word(phys)
        self.set_register("SP", (sp + 2) & 0xFFFF)
        return value

    def push_qword(self, value):
        rsp = (self.registers_64["RSP"] - 8) & 0xFFFFFFFFFFFFFFFF
        self.set_register("RSP", rsp)
        self.write_qword(rsp, value)

    def pop_qword(self):
        rsp = self.registers_64["RSP"]
        value = self.read_qword(rsp)
        self.set_register("RSP", (rsp + 8) & 0xFFFFFFFFFFFFFFFF)
        return value

    def push_stack(self, value, width=None):
        w = width or (64 if self.arch == "x64" else 16)
        if self.arch == "x64":
            step = 8 if w == 64 else (2 if w == 16 else 4)
            rsp = (self.registers_64["RSP"] - step) & 0xFFFFFFFFFFFFFFFF
            self.set_register("RSP", rsp)
            self.write_int(rsp, value, step * 8)
        else:
            self.push_word(value)

    def pop_stack(self, width=None):
        w = width or (64 if self.arch == "x64" else 16)
        if self.arch == "x64":
            step = 8 if w == 64 else (2 if w == 16 else 4)
            rsp = self.registers_64["RSP"]
            val = self.read_int(rsp, step * 8)
            self.set_register("RSP", (rsp + step) & 0xFFFFFFFFFFFFFFFF)
            return val
        return self.pop_word()

    # ------------------------------------------------------------------
    # Flags helpers (8, 16, 32, 64-bit)
    # ------------------------------------------------------------------
    @staticmethod
    def _parity(value):
        low = value & 0xFF
        return 1 if bin(low).count("1") % 2 == 0 else 0

    @staticmethod
    def _width_mask(width):
        return (1 << width) - 1

    def set_flag(self, name, value):
        upper = name.upper()
        bit = 1 if value else 0
        if self.flags[upper] != bit:
            self.flags[upper] = bit
            if upper not in self.last_changed_flags:
                self.last_changed_flags.append(upper)

    def get_flags_word(self):
        word = 0x0002
        for name, bit_pos in self.FLAG_BITS.items():
            if self.flags[name]:
                word |= (1 << bit_pos)
        return word

    def set_flags_word(self, word):
        for name, bit_pos in self.FLAG_BITS.items():
            self.set_flag(name, (word >> bit_pos) & 1)

    def update_flags(self, result, width=64):
        """Update ZF, SF, and PF from a masked result."""
        mask = self._width_mask(width)
        sign_bit = 1 << (width - 1)
        masked = result & mask
        self.set_flag("ZF", 1 if masked == 0 else 0)
        self.set_flag("SF", 1 if (masked & sign_bit) else 0)
        self.set_flag("PF", self._parity(masked))

    def update_add_flags(self, op1, op2, carry_in, raw_result, width=64, update_cf=True):
        mask = self._width_mask(width)
        sign_bit = 1 << (width - 1)
        res = raw_result & mask
        a = op1 & mask
        b = op2 & mask

        if update_cf:
            self.set_flag("CF", 1 if raw_result > mask else 0)
        self.set_flag("AF", 1 if ((a & 0x0F) + (b & 0x0F) + carry_in) > 0x0F else 0)
        self.update_flags(res, width=width)
        of = ((~(a ^ b)) & (a ^ res) & sign_bit) != 0
        self.set_flag("OF", 1 if of else 0)

    def update_sub_flags(self, op1, op2, borrow_in, raw_result, width=64, update_cf=True):
        mask = self._width_mask(width)
        sign_bit = 1 << (width - 1)
        res = raw_result & mask
        a = op1 & mask
        b = op2 & mask

        if update_cf:
            self.set_flag("CF", 1 if a < (b + borrow_in) else 0)
        self.set_flag("AF", 1 if (a & 0x0F) < ((b & 0x0F) + borrow_in) else 0)
        self.update_flags(res, width=width)
        of = ((a ^ b) & (a ^ res) & sign_bit) != 0
        self.set_flag("OF", 1 if of else 0)

    def update_logic_flags(self, result, width=64):
        self.update_flags(result, width=width)
        self.set_flag("CF", 0)
        self.set_flag("OF", 0)
        self.set_flag("AF", 0)

    def get_hex(self, value, width=16):
        digits = width // 4
        return f"{value & self._width_mask(width):0{digits}X}"

    def get_binary(self, value, width=16):
        return f"{value & self._width_mask(width):0{width}b}"
