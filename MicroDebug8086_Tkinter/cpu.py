class CPU8086:
    """Educational 8086-style CPU core with 1 MB memory and common flags."""

    MASK8 = 0xFF
    MASK16 = 0xFFFF
    MEMORY_SIZE = 1 << 20

    def __init__(self):
        self.reset()

    def reset(self):
        self.registers = {
            "AX": 0, "BX": 0, "CX": 0, "DX": 0,
            "SI": 0, "DI": 0, "BP": 0, "SP": 0xFFFE,
            "IP": 0, "CS": 0, "DS": 0, "ES": 0, "SS": 0
        }
        self.flags = {
            "CF": 0, "PF": 0, "AF": 0, "ZF": 0,
            "SF": 0, "TF": 0, "IF": 0, "DF": 0, "OF": 0
        }
        self.memory = bytearray(self.MEMORY_SIZE)
        self.call_stack = []

    def get_register(self, name):
        name = name.upper()
        if name in self.registers:
            return self.registers[name]
        if name in ("AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH"):
            parent = name[0] + "X"
            value = self.registers[parent]
            return (value & 0xFF) if name[1] == "L" else ((value >> 8) & 0xFF)
        raise ValueError(f"Invalid register: {name}")

    def set_register(self, name, value):
        name = name.upper()
        if name in self.registers:
            self.registers[name] = value & self.MASK16
            return
        if name in ("AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH"):
            parent = name[0] + "X"
            value &= self.MASK8
            old = self.registers[parent]
            if name[1] == "L":
                self.registers[parent] = (old & 0xFF00) | value
            else:
                self.registers[parent] = (old & 0x00FF) | (value << 8)
            return
        raise ValueError(f"Invalid register: {name}")

    def register_width(self, name):
        name = name.upper()
        if name in ("AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH"):
            return 8
        if name in self.registers:
            return 16
        raise ValueError(f"Invalid register: {name}")

    def physical_address(self, segment, offset):
        return ((segment & self.MASK16) * 16 + (offset & self.MASK16)) & 0xFFFFF

    def read_memory8(self, segment, offset):
        return self.memory[self.physical_address(segment, offset)]

    def write_memory8(self, segment, offset, value):
        self.memory[self.physical_address(segment, offset)] = value & self.MASK8

    def read_memory16(self, segment, offset):
        lo = self.read_memory8(segment, offset)
        hi = self.read_memory8(segment, (offset + 1) & self.MASK16)
        return lo | (hi << 8)

    def write_memory16(self, segment, offset, value):
        self.write_memory8(segment, offset, value)
        self.write_memory8(segment, (offset + 1) & self.MASK16, value >> 8)

    def push(self, value):
        sp = (self.registers["SP"] - 2) & self.MASK16
        self.registers["SP"] = sp
        self.write_memory16(self.registers["SS"], sp, value)

    def pop(self):
        sp = self.registers["SP"]
        value = self.read_memory16(self.registers["SS"], sp)
        self.registers["SP"] = (sp + 2) & self.MASK16
        return value

    def set_szp(self, result, width=16):
        mask = (1 << width) - 1
        result &= mask
        self.flags["ZF"] = int(result == 0)
        self.flags["SF"] = int(bool(result & (1 << (width - 1))))
        self.flags["PF"] = int((result & 0xFF).bit_count() % 2 == 0)

    def update_add_flags(self, a, b, result, width=16):
        mask = (1 << width) - 1
        sign = 1 << (width - 1)
        full = a + b
        result &= mask
        self.flags["CF"] = int(full > mask)
        self.flags["AF"] = int(((a ^ b ^ result) & 0x10) != 0)
        self.flags["OF"] = int((~(a ^ b) & (a ^ result) & sign) != 0)
        self.set_szp(result, width)

    def update_sub_flags(self, a, b, result, width=16):
        mask = (1 << width) - 1
        sign = 1 << (width - 1)
        result &= mask
        self.flags["CF"] = int(a < b)
        self.flags["AF"] = int(((a ^ b ^ result) & 0x10) != 0)
        self.flags["OF"] = int(((a ^ b) & (a ^ result) & sign) != 0)
        self.set_szp(result, width)

    def update_logic_flags(self, result, width=16):
        self.flags["CF"] = 0
        self.flags["OF"] = 0
        self.flags["AF"] = 0  # Undefined on real 8086; deterministic simulator value.
        self.set_szp(result, width)

    def update_flags(self, result, width=16):
        """Compatibility helper: updates result flags only."""
        self.set_szp(result, width)

    def get_hex(self, value):
        return f"{value & self.MASK16:04X}"

    def get_binary(self, value):
        return f"{value & self.MASK16:016b}"
