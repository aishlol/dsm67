"""Core 8086 Debugging Session, Time-Travel Snapshots, and Workspace File Manager."""

import os
from copy import deepcopy

from cpu import CPU8086
from instructions import InstructionExecutor
from parser import AssemblyParser


class SimulatorSession:
    """Manages an interactive 8086 debugging session, time-travel history, and workspace."""

    def __init__(self, workspace_dir):
        self.workspace_dir = workspace_dir
        self.cpu = CPU8086()
        self.parser = AssemblyParser()
        self.executor = InstructionExecutor(self.cpu)

        self.program = []
        self.assembly = {}
        self.current_instruction = 0
        self.source_code = ""
        self.breakpoints = set()
        self.watch_expressions = ["AX", "BX", "CX", "DX", "SP"]

        self.history = []
        self.redo_stack = []
        self.last_datapath = ["CU"]
        self.paused_reason = None
        self.last_error = None
        self.memory_view_base = 0x0200

        os.makedirs(self.workspace_dir, exist_ok=True)

    # ------------------------------------------------------------------
    # Workspace File Management
    # ------------------------------------------------------------------
    def _safe_path(self, filename):
        clean = os.path.basename(filename.strip())
        if not clean:
            raise ValueError("Filename cannot be empty")
        if not clean.lower().endswith(".asm"):
            clean += ".asm"
        return os.path.join(self.workspace_dir, clean), clean

    def list_files(self):
        os.makedirs(self.workspace_dir, exist_ok=True)
        files = []
        for name in sorted(os.listdir(self.workspace_dir)):
            full = os.path.join(self.workspace_dir, name)
            if os.path.isfile(full) and name.lower().endswith(".asm"):
                files.append({
                    "name": name,
                    "size": os.path.getsize(full),
                })
        return files

    def read_file(self, filename):
        path, clean = self._safe_path(filename)
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {clean}")
        with open(path, "r", encoding="utf-8") as fh:
            return {"name": clean, "content": fh.read()}

    def save_file(self, filename, content):
        path, clean = self._safe_path(filename)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return {"name": clean, "saved": True}

    def delete_file(self, filename):
        path, clean = self._safe_path(filename)
        if os.path.exists(path):
            os.remove(path)
        return {"name": clean, "deleted": True}

    def rename_file(self, old_name, new_name):
        old_path, old_clean = self._safe_path(old_name)
        new_path, new_clean = self._safe_path(new_name)
        if not os.path.exists(old_path):
            raise FileNotFoundError(f"File not found: {old_clean}")
        if os.path.exists(new_path):
            raise FileExistsError(f"Target file already exists: {new_clean}")
        os.rename(old_path, new_path)
        return {"old_name": old_clean, "new_name": new_clean}

    # ------------------------------------------------------------------
    # Assemble & Load
    # ------------------------------------------------------------------
    def analyze_only(self, code):
        """Parse code for live diagnostics, symbols, and opcodes without resetting CPU."""
        parser = AssemblyParser()
        program = parser.parse_program(code)
        asm = parser.last_assembly
        return {
            "diagnostics": asm["diagnostics"],
            "labels": asm["labels"],
            "variables": asm["variables"],
            "equ_table": asm["equ_table"],
            "instruction_count": len(program),
            "program_preview": [
                {
                    "index": p["index"],
                    "line_number": p["line_number"],
                    "address": f"{p['address']:04X}",
                    "opcode_hex": p["opcode_hex"],
                    "instruction": p["instruction"],
                    "operands": p["operands"],
                    "category": p["category"],
                    "cycles": p["cycles"],
                    "original": p["original"],
                }
                for p in program
            ],
        }

    def load_program(self, code, preserve_ports=True):
        self.source_code = code
        saved_port0 = self.cpu.ports[0] if preserve_ports else 0
        self.cpu.reset()
        self.cpu.ports[0] = saved_port0

        self.program = self.parser.parse_program(code)
        self.assembly = self.parser.last_assembly

        stack_size = self.assembly.get("stack_size", 0xFFFE)
        self.cpu.registers["SP"] = stack_size if stack_size else 0xFFFE
        for offset, blob in self.assembly.get("data_writes", []):
            phys = self.cpu.physical_address("DS", offset)
            self.cpu.load_bytes(phys, blob)

        self.executor.load_context(
            program=self.program,
            labels=self.assembly.get("labels", {}),
            variables=self.assembly.get("variables", {}),
            equ_table=self.assembly.get("equ_table", {}),
        )

        start_idx = self.assembly.get("start_index", 0)
        self.current_instruction = start_idx
        self.cpu.registers["IP"] = start_idx
        self.history = []
        self.redo_stack = []
        self.last_datapath = ["CU", "MEM"]
        self.paused_reason = None
        self.last_error = None

        vars_dict = self.assembly.get("variables", {})
        if vars_dict:
            first_var = next(iter(vars_dict.values()))
            self.memory_view_base = first_var["offset"] & 0xFFF0
        else:
            self.memory_view_base = 0x0200

        return self.get_state()

    # ------------------------------------------------------------------
    # Execution: Step, Step Back, Time-Travel, Run
    # ------------------------------------------------------------------
    def _record_snapshot_and_execute(self):
        if self.cpu.halted or self.current_instruction >= len(self.program):
            self.cpu.halted = True
            self.paused_reason = "HALTED"
            return {"status": "HALT"}

        item = self.program[self.current_instruction]

        prev_regs = dict(self.cpu.registers)
        prev_flags = dict(self.cpu.flags)
        prev_ports = list(self.cpu.ports)
        prev_console = self.cpu.console_output
        prev_halted = self.cpu.halted
        prev_exit_code = self.cpu.exit_code
        prev_cycles = self.cpu.cycle_count
        prev_alu = deepcopy(self.cpu.last_alu_detail)
        prev_ip = self.current_instruction

        self.cpu.begin_step_tracking()
        self.cpu.waiting_for_input = None
        self.last_error = None

        try:
            res = self.executor.execute_step(self.current_instruction, item)
        except Exception as err:
            for addr, old_b in reversed(self.cpu._step_mem_undo):
                self.cpu.memory[addr] = old_b
            self.cpu.registers = prev_regs
            self.cpu.flags = prev_flags
            self.cpu.ports = prev_ports
            self.last_error = f"Line {item['line_number']}: {err}"
            self.paused_reason = "ERROR"
            return {"status": "ERROR", "error": self.last_error}

        if res["status"] == "WAIT_INPUT":
            self.paused_reason = "WAIT_INPUT"
            self.last_datapath = res["datapath"]
            return {"status": "WAIT_INPUT"}

        next_ip = res["next_ip"]
        self.current_instruction = next_ip
        self.cpu.registers["IP"] = next_ip
        self.cpu.cycle_count += res["cycles"]
        self.cpu.instruction_count += 1
        self.last_datapath = res["datapath"]

        if next_ip >= len(self.program) or self.cpu.halted:
            self.cpu.halted = True
            self.paused_reason = "HALTED"
        elif res["status"] == "BREAKPOINT":
            self.paused_reason = "BREAKPOINT"
        else:
            self.paused_reason = "STEP"

        frame = {
            "step": len(self.history) + 1,
            "ip": prev_ip,
            "next_ip": next_ip,
            "line_number": item["line_number"],
            "instruction": item["original"],
            "summary": res["summary"],
            "opcode_hex": item["opcode_hex"],
            "category": item["category"],
            "cycles": res["cycles"],
            "datapath": res["datapath"],
            "changed_registers": list(self.cpu.last_changed_registers),
            "changed_flags": list(self.cpu.last_changed_flags),
            "registers_after": dict(self.cpu.registers),
            "flags_after": dict(self.cpu.flags),
            "registers_before": prev_regs,
            "flags_before": prev_flags,
            "ports_before": prev_ports,
            "console_before": prev_console,
            "halted_before": prev_halted,
            "exit_code_before": prev_exit_code,
            "cycle_before": prev_cycles,
            "alu_before": prev_alu,
            "mem_undo": list(self.cpu._step_mem_undo),
            "mem_redo": [(addr, self.cpu.memory[addr]) for addr, _ in self.cpu._step_mem_undo],
            "ports_after": list(self.cpu.ports),
            "console_after": self.cpu.console_output,
            "halted_after": self.cpu.halted,
            "exit_code_after": self.cpu.exit_code,
            "cycle_after": self.cpu.cycle_count,
            "alu_after": deepcopy(self.cpu.last_alu_detail),
        }
        self.history.append(frame)
        self.redo_stack.clear()
        return {"status": res["status"]}

    def step(self):
        if self.redo_stack:
            return self._redo_one()
        return self._record_snapshot_and_execute()

    def _redo_one(self):
        frame = self.redo_stack.pop()
        self.cpu.registers = dict(frame["registers_after"])
        self.cpu.flags = dict(frame["flags_after"])
        self.cpu.ports = list(frame["ports_after"])
        self.cpu.console_output = frame["console_after"]
        self.cpu.halted = frame["halted_after"]
        self.cpu.exit_code = frame["exit_code_after"]
        self.cpu.cycle_count = frame["cycle_after"]
        self.cpu.last_alu_detail = deepcopy(frame["alu_after"])
        self.cpu.last_changed_registers = list(frame["changed_registers"])
        self.cpu.last_changed_flags = list(frame["changed_flags"])
        self.cpu.last_mem_writes = [addr for addr, _ in frame["mem_redo"]]
        for addr, new_b in frame["mem_redo"]:
            self.cpu.memory[addr] = new_b
        self.current_instruction = frame["next_ip"]
        self.cpu.instruction_count = len(self.history) + 1
        self.last_datapath = frame["datapath"]
        self.paused_reason = "HALTED" if self.cpu.halted else "STEP"
        self.history.append(frame)
        return {"status": "OK"}

    def step_back(self):
        if not self.history:
            return {"status": "AT_START"}
        frame = self.history.pop()
        for addr, old_b in reversed(frame["mem_undo"]):
            self.cpu.memory[addr] = old_b
        self.cpu.registers = dict(frame["registers_before"])
        self.cpu.flags = dict(frame["flags_before"])
        self.cpu.ports = list(frame["ports_before"])
        self.cpu.console_output = frame["console_before"]
        self.cpu.halted = frame["halted_before"]
        self.cpu.exit_code = frame["exit_code_before"]
        self.cpu.cycle_count = frame["cycle_before"]
        self.cpu.last_alu_detail = deepcopy(frame["alu_before"])
        self.cpu.last_changed_registers = []
        self.cpu.last_changed_flags = []
        self.cpu.last_mem_writes = []
        self.cpu.waiting_for_input = None
        self.current_instruction = frame["ip"]
        self.cpu.instruction_count = len(self.history)
        self.last_datapath = ["CU"]
        self.paused_reason = "STEP_BACK"
        self.last_error = None
        self.redo_stack.append(frame)
        return {"status": "OK"}

    def goto_step(self, target_step):
        target = max(0, int(target_step))
        while len(self.history) > target:
            self.step_back()
        while len(self.history) < target and self.redo_stack:
            self._redo_one()
        return self.get_state()

    def run(self, max_steps=10000, ignore_initial_bp=True):
        steps = 0
        while steps < max_steps:
            if self.cpu.halted or self.current_instruction >= len(self.program):
                self.cpu.halted = True
                self.paused_reason = "HALTED"
                break

            item = self.program[self.current_instruction]
            if item["line_number"] in self.breakpoints and not (ignore_initial_bp and steps == 0):
                self.paused_reason = "BREAKPOINT"
                break

            res = self.step()
            steps += 1
            if res["status"] in ("ERROR", "WAIT_INPUT", "BREAKPOINT", "HALT"):
                break
        else:
            self.paused_reason = "MAX_STEPS_GUARD"

        return self.get_state()

    def provide_input(self, text):
        if not text:
            return self.get_state()
        for ch in text:
            self.cpu.input_buffer.append(ch)
        self.cpu.waiting_for_input = None
        self.step()
        return self.get_state()

    # ------------------------------------------------------------------
    # Live Interactive Edits & Watch
    # ------------------------------------------------------------------
    def edit_register(self, name, value_str):
        val = self.parser.parse_number(value_str, self.assembly.get("equ_table"))
        self.cpu.begin_step_tracking()
        self.cpu.set_register(name, val)
        if name.upper() == "IP":
            self.current_instruction = self.cpu.registers["IP"]
        return self.get_state()

    def edit_memory(self, phys_addr, byte_val):
        addr = int(phys_addr) & 0xFFFFF
        val = int(byte_val) & 0xFF
        self.cpu.memory[addr] = val
        self.cpu.last_mem_writes = [addr]
        return self.get_state()

    def set_dip_switches(self, value):
        self.cpu.ports[0] = int(value) & 0xFF
        return self.get_state()

    def toggle_flag(self, flag_name):
        upper = flag_name.upper()
        if upper in self.cpu.flags:
            self.cpu.flags[upper] = 0 if self.cpu.flags[upper] else 1
        return self.get_state()

    def _eval_watches(self):
        out = []
        for expr in self.watch_expressions:
            s = expr.strip()
            if not s:
                continue
            try:
                val = self.executor.get_value(s)
                out.append({
                    "expr": s,
                    "hex": f"{val:04X}H",
                    "dec": val,
                    "bin": f"{val & 0xFFFF:016b}",
                    "error": None,
                })
            except Exception as err:
                out.append({"expr": s, "hex": "ERR", "dec": None, "bin": "", "error": str(err)})
        return out

    # ------------------------------------------------------------------
    # Terminal Command Runner
    # ------------------------------------------------------------------
    def run_terminal_command(self, cmd_line):
        cmd = cmd_line.strip()
        if not cmd:
            return {"output": "", "state": self.get_state()}
        parts = cmd.split()
        verb = parts[0].lower()

        if verb in ("help", "?"):
            text = (
                "8086 Debugger Commands:\n"
                "  r [reg=val]     Show all registers or set register (e.g. r ax=10h)\n"
                "  d [hex_addr]    Dump 64 bytes of memory at DS:offset (e.g. d 0200)\n"
                "  e addr b1 b2    Write bytes into memory (e.g. e 0200 41 42)\n"
                "  s | step        Step forward 1 instruction\n"
                "  b | back        Time-travel step back 1 instruction\n"
                "  run             Run program until HLT / breakpoint\n"
                "  reset           Reset CPU & reload program\n"
                "  flags           Display 8086 FLAGS register"
            )
            return {"output": text, "state": self.get_state()}

        if verb == "r":
            if len(parts) == 1:
                lines = [
                    f"AX={self.cpu.registers['AX']:04X}  BX={self.cpu.registers['BX']:04X}  "
                    f"CX={self.cpu.registers['CX']:04X}  DX={self.cpu.registers['DX']:04X}",
                    f"SI={self.cpu.registers['SI']:04X}  DI={self.cpu.registers['DI']:04X}  "
                    f"SP={self.cpu.registers['SP']:04X}  BP={self.cpu.registers['BP']:04X}  "
                    f"IP={self.cpu.registers['IP']:04X}",
                    f"CS={self.cpu.registers['CS']:04X}  DS={self.cpu.registers['DS']:04X}  "
                    f"SS={self.cpu.registers['SS']:04X}  ES={self.cpu.registers['ES']:04X}",
                ]
                return {"output": "\n".join(lines), "state": self.get_state()}
            assign = " ".join(parts[1:])
            if "=" in assign:
                reg, val = assign.split("=", 1)
                self.edit_register(reg.strip(), val.strip())
                return {"output": f"Set {reg.strip().upper()} = {self.cpu.get_register(reg.strip()):04X}H", "state": self.get_state()}

        if verb == "d":
            off = int(parts[1], 16) if len(parts) > 1 else self.memory_view_base
            self.memory_view_base = off & 0xFFFF
            phys = self.cpu.physical_address("DS", self.memory_view_base)
            rows = []
            for r in range(4):
                row_addr = (phys + r * 16) & 0xFFFFF
                bs = [self.cpu.memory[(row_addr + i) & 0xFFFFF] for i in range(16)]
                hex_str = " ".join(f"{b:02X}" for b in bs)
                asc_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in bs)
                rows.append(f"{row_addr:05X}: {hex_str}  |{asc_str}|")
            return {"output": "\n".join(rows), "state": self.get_state()}

        if verb == "e" and len(parts) >= 3:
            off = int(parts[1], 16)
            phys = self.cpu.physical_address("DS", off)
            for idx, b_tok in enumerate(parts[2:]):
                self.cpu.write_byte(phys + idx, int(b_tok, 16), record_undo=False)
            return {"output": f"Wrote {len(parts) - 2} byte(s) at {phys:05X}H", "state": self.get_state()}

        if verb in ("s", "step"):
            self.step()
            last = self.history[-1]["summary"] if self.history else "No step"
            return {"output": f"Step -> {last}", "state": self.get_state()}

        if verb in ("b", "back"):
            self.step_back()
            return {"output": f"Rewound to IP={self.current_instruction:04X}H", "state": self.get_state()}

        if verb == "run":
            self.run()
            return {"output": f"Run finished ({self.paused_reason})", "state": self.get_state()}

        if verb == "reset":
            self.load_program(self.source_code)
            return {"output": "CPU reset & program reloaded.", "state": self.get_state()}

        if verb == "flags":
            f_str = " ".join(f"{k}={v}" for k, v in self.cpu.flags.items())
            return {"output": f"FLAGS ({self.cpu.get_flags_word():04X}H): {f_str}", "state": self.get_state()}

        return {"output": f"Unknown command '{cmd}'. Type 'help' for commands.", "state": self.get_state()}

    # ------------------------------------------------------------------
    # Full Serializable State for UI
    # ------------------------------------------------------------------
    def get_state(self, mem_base=None):
        if mem_base is not None:
            self.memory_view_base = int(mem_base) & 0xFFFFF

        active_line = None
        if not self.cpu.halted and 0 <= self.current_instruction < len(self.program):
            active_line = self.program[self.current_instruction]["line_number"]

        base = self.memory_view_base
        mem_bytes = [self.cpu.memory[(base + i) & 0xFFFFF] for i in range(256)]

        sp = self.cpu.registers["SP"]
        stack_items = []
        for i in range(12):
            off = (sp + i * 2) & 0xFFFF
            phys = self.cpu.physical_address("SS", off)
            val = self.cpu.read_word(phys)
            stack_items.append({
                "offset": f"{off:04X}",
                "value_hex": f"{val:04X}",
                "value_dec": val,
                "is_sp": i == 0,
                "is_bp": off == self.cpu.registers["BP"],
            })

        vga_base = 0xB8000
        vga_cells = []
        for idx in range(400):
            ch_b = self.cpu.memory[vga_base + idx * 2]
            attr_b = self.cpu.memory[vga_base + idx * 2 + 1]
            vga_cells.append([ch_b, attr_b])

        cat_counts = {}
        for frame in self.history:
            cat = frame["category"]
            cat_counts[cat] = cat_counts.get(cat, 0) + 1

        call_stack = ["<ENTRY>"]
        for frame in self.history:
            instr_text = frame["summary"]
            if instr_text.startswith("CALL "):
                call_stack.append(instr_text[5:])
            elif instr_text.startswith("RET") and len(call_stack) > 1:
                call_stack.pop()

        return {
            "registers": dict(self.cpu.registers),
            "registers_8": {k: self.cpu.get_register(k) for k in self.cpu.REGISTERS_8},
            "changed_registers": list(self.cpu.last_changed_registers),
            "flags": dict(self.cpu.flags),
            "flags_word": self.cpu.get_flags_word(),
            "changed_flags": list(self.cpu.last_changed_flags),
            "halted": self.cpu.halted,
            "exit_code": self.cpu.exit_code,
            "waiting_for_input": self.cpu.waiting_for_input,
            "paused_reason": self.paused_reason,
            "last_error": self.last_error,
            "active_line": active_line,
            "current_ip": self.current_instruction,
            "total_instructions": len(self.program),
            "executed_count": self.cpu.instruction_count,
            "cycle_count": self.cpu.cycle_count,
            "console_output": self.cpu.console_output,
            "ports": {
                "switches": self.cpu.ports[0],
                "leds": self.cpu.ports[1],
                "seven_seg": self.cpu.ports[2],
            },
            "last_alu": self.cpu.last_alu_detail,
            "last_datapath": self.last_datapath,
            "diagnostics": self.assembly.get("diagnostics", []),
            "labels": self.assembly.get("labels", {}),
            "variables": self.assembly.get("variables", {}),
            "breakpoints": sorted(self.breakpoints),
            "watches": self._eval_watches(),
            "memory_base": base,
            "memory_bytes": mem_bytes,
            "recent_mem_writes": [a for a in self.cpu.last_mem_writes],
            "stack": stack_items,
            "vga_cells": vga_cells,
            "call_stack": call_stack,
            "profiler": cat_counts,
            "history_len": len(self.history),
            "redo_len": len(self.redo_stack),
            "trace": [
                {
                    "step": f["step"],
                    "ip": f["ip"],
                    "line_number": f["line_number"],
                    "summary": f["summary"],
                    "opcode_hex": f["opcode_hex"],
                    "cycles": f["cycles"],
                    "changed_registers": f["changed_registers"],
                    "changed_flags": f["changed_flags"],
                }
                for f in self.history[-200:]
            ],
            "program_table": [
                {
                    "index": p["index"],
                    "line_number": p["line_number"],
                    "address": f"{p['address']:04X}",
                    "opcode_hex": p["opcode_hex"],
                    "original": p["original"],
                    "category": p["category"],
                    "cycles": p["cycles"],
                }
                for p in self.program
            ],
        }
