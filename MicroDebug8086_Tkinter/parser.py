class AssemblyParser:
    """Parser for one-instruction-per-line assembly and labels."""

    def __init__(self):
        self.labels = {}

    def parse_line(self, line):
        line = line.split(";")[0].strip()
        if not line:
            return None
        # Keep commas out of operands; memory expressions such as [BX+04H] stay intact.
        parts = line.replace(",", " ").split()
        if not parts:
            return None
        return {
            "instruction": parts[0].upper(),
            "operands": [item.upper() for item in parts[1:]]
        }

    def parse_program(self, code):
        self.labels = {}
        program = []
        pending = []

        for line_number, raw_line in enumerate(code.splitlines(), start=1):
            line = raw_line.split(";")[0].strip()
            if not line:
                continue

            # Support LABEL: and LABEL: INSTRUCTION ...
            if ":" in line:
                possible_label, remainder = line.split(":", 1)
                if possible_label.strip() and " " not in possible_label.strip():
                    label = possible_label.strip().upper()
                    if label in self.labels:
                        raise ValueError(f"Duplicate label: {label}")
                    self.labels[label] = len(program)
                    line = remainder.strip()
                    if not line:
                        continue

            parsed = self.parse_line(line)
            if parsed:
                parsed["line_number"] = line_number
                parsed["original"] = raw_line.strip()
                program.append(parsed)

        return program
