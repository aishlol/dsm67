"""8086 CPU state, registers, flags, segmented 1MB memory, and virtual I/O ports."""


class CPU8086:
    """Simulates Intel 8086 registers, flags, 1MB physical memory, and I/O ports."""

    REGISTERS_16 = (
        "AX", "BX", "CX", "DX",
        "SI", "DI", "SP", "BP", "IP",
        "CS", "DS", "SS", "ES",
    )

    REGISTERS_8 = {
        "AL": ("AX", 0),
        "AH": ("AX", 8),
        "BL": ("BX", 0),
        "BH": ("BX", 8),
        "CL": ("CX", 0),
        "CH": ("CX", 8),
        "DL": ("DX", 0),
        "DH": ("DX", 8),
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

    MEMORY_SIZE = 0x100000  # 1 MB 8086 address space

    def __init__(self):
        self.memory = bytearray(self.MEMORY_SIZE)
        self.reset()

    def reset(self):
        """Reset all registers, flags, memory, ports, and execution tracking."""
        self.registers = {
            "AX": 0,
            "BX": 0,
            "CX": 0,
            "DX": 0,
            "SI": 0,
            "DI": 0,
            "SP": 0xFFFE,
            "BP": 0,
            "IP": 0,
            "CS": 0,
            "DS": 0,
            "SS": 0,
            "ES": 0,
        }

        self.flags = {
            "CF": 0,
            "PF": 0,
            "AF": 0,
            "ZF": 0,
            "SF": 0,
            "TF": 0,
            "IF": 1,
            "DF": 0,
            "OF": 0,
        }

        self.memory[:] = b"\x00" * self.MEMORY_SIZE
        # Preserve DIP switch input port (0x00) on soft reset? Reset all ports cleanly.
        self.ports = [0] * 256

        self.halted = False
        self.exit_code = None
        self.waiting_for_input = None  # None or {"mode": "char"|"char_noecho"|"line", ...}
        self.input_buffer = []
        self.console_output = ""

        self.cycle_count = 0
        self.instruction_count = 0
        self.last_changed_registers = []
        self.last_changed_flags = []
        self.last_mem_writes = []
        self.last_alu_detail = None
        self._step_mem_undo = []

    # ------------------------------------------------------------------
    # Register access (16-bit and 8-bit)
    # ------------------------------------------------------------------
    def is_valid_register(self, name):
        upper = name.upper()
        return upper in self.registers or upper in self.REGISTERS_8

    def get_register_width(self, name):
        upper = name.upper()
        if upper in self.REGISTERS_8:
            return 8
        if upper in self.registers:
            return 16
        raise ValueError(f"Invalid register: {name}")

    def get_register(self, name):
        upper = name.upper()
        if upper in self.registers:
            return self.registers[upper]
        if upper in self.REGISTERS_8:
            parent, shift = self.REGISTERS_8[upper]
            return (self.registers[parent] >> shift) & 0xFF
        raise ValueError(f"Invalid register: {name}")

    def set_register(self, name, value):
        upper = name.upper()
        if upper in self.registers:
            self.registers[upper] = int(value) & 0xFFFF
            if upper not in self.last_changed_registers:
                self.last_changed_registers.append(upper)
            return
        if upper in self.REGISTERS_8:
            parent, shift = self.REGISTERS_8[upper]
            byte_val = int(value) & 0xFF
            if shift == 0:
                self.registers[parent] = (self.registers[parent] & 0xFF00) | byte_val
            else:
                self.registers[parent] = (self.registers[parent] & 0x00FF) | (byte_val << 8)
            for tag in (parent, upper):
                if tag not in self.last_changed_registers:
                    self.last_changed_registers.append(tag)
            return
        raise ValueError(f"Invalid register: {name}")

    # ------------------------------------------------------------------
    # Memory access (physical & segmented)
    # ------------------------------------------------------------------
    def physical_address(self, segment_name, offset):
        seg_val = self.registers[segment_name.upper()]
        return ((seg_val << 4) + (offset & 0xFFFF)) & 0xFFFFF

    def begin_step_tracking(self):
        self.last_changed_registers = []
        self.last_changed_flags = []
        self.last_mem_writes = []
        self._step_mem_undo = []

    def read_byte(self, phys_addr):
        return self.memory[phys_addr & 0xFFFFF]

    def write_byte(self, phys_addr, value, record_undo=True):
        addr = phys_addr & 0xFFFFF
        new_val = int(value) & 0xFF
        old_val = self.memory[addr]
        if record_undo:
            self._step_mem_undo.append((addr, old_val))
            self.last_mem_writes.append(addr)
        self.memory[addr] = new_val

    def read_word(self, phys_addr):
        addr = phys_addr & 0xFFFFF
        lo = self.memory[addr]
        hi = self.memory[(addr + 1) & 0xFFFFF]
        return lo | (hi << 8)

    def write_word(self, phys_addr, value, record_undo=True):
        val = int(value) & 0xFFFF
        self.write_byte(phys_addr, val & 0xFF, record_undo=record_undo)
        self.write_byte((phys_addr + 1) & 0xFFFFF, (val >> 8) & 0xFF, record_undo=record_undo)

    def load_bytes(self, phys_addr, data):
        """Load initial data into memory without recording step undo."""
        for idx, b in enumerate(data):
            self.memory[(phys_addr + idx) & 0xFFFFF] = b & 0xFF

    # ------------------------------------------------------------------
    # Stack operations
    # ------------------------------------------------------------------
    def push_word(self, value):
        sp = (self.registers["SP"] - 2) & 0xFFFF
        self.set_register("SP", sp)
        phys = self.physical_address("SS", sp)
        self.write_word(phys, value)

    def pop_word(self):
        sp = self.registers["SP"]
        phys = self.physical_address("SS", sp)
        value = self.read_word(phys)
        self.set_register("SP", (sp + 2) & 0xFFFF)
        return value

    # ------------------------------------------------------------------
    # Flags helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _parity(value):
        low = value & 0xFF
        return 1 if bin(low).count("1") % 2 == 0 else 0

    def set_flag(self, name, value):
        upper = name.upper()
        bit = 1 if value else 0
        if self.flags[upper] != bit:
            self.flags[upper] = bit
            if upper not in self.last_changed_flags:
                self.last_changed_flags.append(upper)

    def get_flags_word(self):
        word = 0x0002  # Bit 1 is always 1 on 8086
        for name, bit_pos in self.FLAG_BITS.items():
            if self.flags[name]:
                word |= (1 << bit_pos)
        return word

    def set_flags_word(self, word):
        for name, bit_pos in self.FLAG_BITS.items():
            self.set_flag(name, (word >> bit_pos) & 1)

    def update_flags(self, result, width=16):
        """Update ZF, SF, and PF from a masked result."""
        mask = 0xFF if width == 8 else 0xFFFF
        sign_bit = 0x80 if width == 8 else 0x8000
        masked = result & mask
        self.set_flag("ZF", 1 if masked == 0 else 0)
        self.set_flag("SF", 1 if (masked & sign_bit) else 0)
        self.set_flag("PF", self._parity(masked))

    def update_add_flags(self, op1, op2, carry_in, raw_result, width=16, update_cf=True):
        mask = 0xFF if width == 8 else 0xFFFF
        sign_bit = 0x80 if width == 8 else 0x8000
        res = raw_result & mask
        a = op1 & mask
        b = op2 & mask

        if update_cf:
            self.set_flag("CF", 1 if raw_result > mask else 0)
        self.set_flag("AF", 1 if ((a & 0x0F) + (b & 0x0F) + carry_in) > 0x0F else 0)
        self.update_flags(res, width=width)
        of = ((~(a ^ b)) & (a ^ res) & sign_bit) != 0
        self.set_flag("OF", 1 if of else 0)

    def update_sub_flags(self, op1, op2, borrow_in, raw_result, width=16, update_cf=True):
        mask = 0xFF if width == 8 else 0xFFFF
        sign_bit = 0x80 if width == 8 else 0x8000
        res = raw_result & mask
        a = op1 & mask
        b = op2 & mask

        if update_cf:
            self.set_flag("CF", 1 if a < (b + borrow_in) else 0)
        self.set_flag("AF", 1 if (a & 0x0F) < ((b & 0x0F) + borrow_in) else 0)
        self.update_flags(res, width=width)
        of = ((a ^ b) & (a ^ res) & sign_bit) != 0
        self.set_flag("OF", 1 if of else 0)

    def update_logic_flags(self, result, width=16):
        self.update_flags(result, width=width)
        self.set_flag("CF", 0)
        self.set_flag("OF", 0)
        self.set_flag("AF", 0)

    # ------------------------------------------------------------------
    # Formatting helpers
    # ------------------------------------------------------------------
    def get_hex(self, value):
        return f"{value & 0xFFFF:04X}"

    def get_binary(self, value):
        return f"{value & 0xFFFF:016b}"