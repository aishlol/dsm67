import tkinter as tk
from tkinter import ttk, messagebox

from cpu import CPU8086
from parser import AssemblyParser
from instructions import InstructionExecutor


class MicroDebug8086:
    def __init__(self, root):
        self.root = root
        self.root.title("MicroDebug 8086 - Assembly Debugger")
        self.root.geometry("1450x900")
        self.root.minsize(1050, 700)
        self.root.configure(bg="#101827")

        self.cpu = CPU8086()
        self.parser = AssemblyParser()
        self.executor = InstructionExecutor(self.cpu)
        self.program = []
        self.current_instruction = 0
        self.halted = False

        self.create_styles()
        self.create_gui()
        self.update_display()

    def create_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#1e293b", foreground="white",
                        fieldbackground="#1e293b", rowheight=28,
                        font=("Consolas", 10))
        style.configure("Treeview.Heading", background="#334155",
                        foreground="white", font=("Arial", 10, "bold"))
        style.map("Treeview", background=[("selected", "#2563eb")],
                  foreground=[("selected", "white")])

    def create_gui(self):
        header = tk.Frame(self.root, bg="#172554", height=65)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="MICRODEBUG 8086", font=("Arial", 22, "bold"),
                 bg="#172554", fg="white").pack(side="left", padx=25)
        tk.Label(header, text="ASSEMBLY DEBUGGER", font=("Arial", 11, "bold"),
                 bg="#172554", fg="#93c5fd").pack(side="right", padx=25)

        self.main_pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL,
                                        bg="#334155", sashwidth=8, bd=0,
                                        sashrelief=tk.RAISED)
        self.main_pane.pack(fill="both", expand=True, padx=10, pady=10)

        self.left_pane = tk.PanedWindow(self.main_pane, orient=tk.VERTICAL,
                                        bg="#334155", sashwidth=8, bd=0)
        self.right_pane = tk.PanedWindow(self.main_pane, orient=tk.VERTICAL,
                                         bg="#334155", sashwidth=8, bd=0)
        self.main_pane.add(self.left_pane, minsize=430, width=850)
        self.main_pane.add(self.right_pane, minsize=330, width=520)

        editor_panel = tk.Frame(self.left_pane, bg="#101827")
        output_panel = tk.Frame(self.left_pane, bg="#101827")
        self.left_pane.add(editor_panel, minsize=300)
        self.left_pane.add(output_panel, minsize=140)
        self.create_editor(editor_panel)
        self.create_buttons(editor_panel)
        self.create_output(output_panel)

        status_panel = tk.Frame(self.right_pane, bg="#101827")
        history_panel = tk.Frame(self.right_pane, bg="#101827")
        self.right_pane.add(status_panel, minsize=330)
        self.right_pane.add(history_panel, minsize=170)
        self.create_register_panel(status_panel)
        self.create_flag_panel(status_panel)
        self.create_memory_panel(status_panel)
        self.create_history_panel(history_panel)

    def create_editor(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        tk.Label(parent, text="ASSEMBLY CODE EDITOR", font=("Arial", 13, "bold"),
                 bg="#101827", fg="#60a5fa").grid(row=0, column=0, sticky="w",
                                                  padx=5, pady=8)
        frame = tk.Frame(parent, bg="#1e293b")
        frame.grid(row=1, column=0, sticky="nsew", padx=3)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        self.code_editor = tk.Text(frame, font=("Consolas", 12), bg="#1e293b",
                                   fg="#e2e8f0", insertbackground="white",
                                   selectbackground="#2563eb", relief="flat",
                                   padx=12, pady=12, wrap="none", undo=True)
        self.code_editor.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.code_editor.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.code_editor.configure(yscrollcommand=scroll.set)
        self.code_editor.tag_configure("current", background="#854d0e", foreground="white")
        self.code_editor.insert("1.0", """; Try labels, jumps, memory and stack
MOV AX, 5
MOV BX, 3
ADD AX, BX
PUSH AX
MOV AX, 0
POP AX
MOV [0200H], AX
MOV CX, [0200H]
CMP CX, 8
JE DONE
MOV DX, 999
DONE:
HLT
""")

    def create_buttons(self, parent):
        frame = tk.Frame(parent, bg="#101827")
        frame.grid(row=2, column=0, sticky="ew", padx=3, pady=10)
        buttons = [
            ("▶ RUN", self.run_program, "#16a34a"),
            ("STEP", self.step_program, "#2563eb"),
            ("RESET", self.reset_program, "#dc2626"),
            ("LOAD", self.load_program, "#7c3aed"),
            ("CLEAR OUTPUT", self.clear_output, "#475569")
        ]
        for name, command, color in buttons:
            tk.Button(frame, text=name, command=command, bg=color, fg="white",
                      font=("Arial", 10, "bold"), relief="flat", padx=12,
                      pady=10, cursor="hand2", activebackground=color,
                      activeforeground="white").pack(side="left", padx=4)

    def create_output(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        tk.Label(parent, text="EXECUTION OUTPUT", font=("Arial", 13, "bold"),
                 bg="#101827", fg="#60a5fa").grid(row=0, column=0, sticky="w",
                                                  padx=5, pady=5)
        frame = tk.Frame(parent, bg="#020617")
        frame.grid(row=1, column=0, sticky="nsew", padx=3)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        self.output_box = tk.Text(frame, bg="#020617", fg="#4ade80",
                                  font=("Consolas", 10), relief="flat",
                                  padx=10, pady=8, state="disabled", wrap="word")
        self.output_box.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.output_box.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.output_box.configure(yscrollcommand=scroll.set)

    def write_output(self, message):
        self.output_box.config(state="normal")
        self.output_box.insert("end", str(message) + "\n")
        self.output_box.see("end")
        self.output_box.config(state="disabled")

    def clear_output(self):
        self.output_box.config(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.config(state="disabled")

    def create_register_panel(self, parent):
        frame = tk.LabelFrame(parent, text=" CPU REGISTERS ", bg="#1e293b",
                              fg="#60a5fa", font=("Arial", 12, "bold"),
                              padx=10, pady=5)
        frame.pack(fill="x", padx=3, pady=4)
        self.register_labels = {}
        for register in self.cpu.registers:
            row = tk.Frame(frame, bg="#1e293b")
            row.pack(fill="x", pady=1)
            tk.Label(row, text=register, bg="#1e293b", fg="#93c5fd",
                     font=("Arial", 9, "bold"), width=5, anchor="w").pack(side="left")
            label = tk.Label(row, text="0000 (0)", bg="#1e293b", fg="white",
                             font=("Consolas", 9, "bold"))
            label.pack(side="right")
            self.register_labels[register] = label

    def create_flag_panel(self, parent):
        frame = tk.LabelFrame(parent, text=" STATUS FLAGS ", bg="#1e293b",
                              fg="#fbbf24", font=("Arial", 11, "bold"),
                              padx=5, pady=6)
        frame.pack(fill="x", padx=3, pady=4)
        self.flag_labels = {}
        for index, flag in enumerate(self.cpu.flags):
            label = tk.Label(frame, text=f"{flag}: 0", bg="#1e293b",
                             fg="#fbbf24", font=("Consolas", 9, "bold"))
            label.grid(row=index // 5, column=index % 5, padx=5, pady=3, sticky="w")
            self.flag_labels[flag] = label

    def create_memory_panel(self, parent):
        frame = tk.LabelFrame(parent, text=" MEMORY VIEW (DS:OFFSET 0200H) ",
                              bg="#1e293b", fg="#c4b5fd",
                              font=("Arial", 10, "bold"), padx=8, pady=5)
        frame.pack(fill="x", padx=3, pady=4)
        self.memory_label = tk.Label(frame, text="0000H", bg="#1e293b",
                                     fg="white", font=("Consolas", 11, "bold"))
        self.memory_label.pack(anchor="w")

    def create_history_panel(self, parent):
        frame = tk.LabelFrame(parent, text=" EXECUTION HISTORY ", bg="#1e293b",
                              fg="#4ade80", font=("Arial", 11, "bold"),
                              padx=5, pady=5)
        frame.pack(fill="both", expand=True, padx=3, pady=4)
        columns = ("step", "instruction", "AX", "BX", "IP")
        self.history = ttk.Treeview(frame, columns=columns, show="headings")
        headings = {"step": "STEP", "instruction": "INSTRUCTION",
                    "AX": "AX", "BX": "BX", "IP": "IP"}
        for col in columns:
            self.history.heading(col, text=headings[col])
            self.history.column(col, width=75 if col != "instruction" else 180,
                                anchor="center")
        self.history.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.history.yview)
        scroll.pack(side="right", fill="y")
        self.history.configure(yscrollcommand=scroll.set)

    def highlight_instruction(self):
        self.code_editor.tag_remove("current", "1.0", "end")
        if 0 <= self.current_instruction < len(self.program):
            line = self.program[self.current_instruction]["line_number"]
            start = f"{line}.0"
            self.code_editor.tag_add("current", start, f"{line}.end")
            self.code_editor.see(start)

    def load_program(self):
        try:
            code = self.code_editor.get("1.0", "end")
            parsed = self.parser.parse_program(code)
            if not parsed:
                messagebox.showwarning("Warning", "No instructions found!")
                return False
            self.program = parsed
            self.executor.set_labels(self.parser.labels)
            self.cpu.reset()
            self.current_instruction = 0
            self.halted = False
            for item in self.history.get_children():
                self.history.delete(item)
            self.clear_output()
            self.write_output("Program loaded successfully!")
            self.write_output(f"Instructions: {len(self.program)} | Labels: {len(self.parser.labels)}")
            self.update_display()
            self.highlight_instruction()
            return True
        except Exception as error:
            messagebox.showerror("Loading Error", str(error))
            return False

    def step_program(self):
        if not self.program and not self.load_program():
            return
        if self.halted:
            self.write_output("CPU is halted. Press RESET or LOAD to restart.")
            return
        if self.current_instruction >= len(self.program):
            self.write_output("Program execution completed!")
            return
        data = self.program[self.current_instruction]
        old_ip = self.current_instruction
        try:
            result = self.executor.execute(data["instruction"], data["operands"])
            if result == "HALT":
                self.halted = True
                self.write_output("HLT: CPU halted.")
            elif isinstance(result, int):
                self.current_instruction = result
            else:
                self.current_instruction += 1
            self.cpu.registers["IP"] = self.current_instruction & 0xFFFF
            self.update_display()
            self.history.insert("", "end", values=(
                len(self.history.get_children()) + 1,
                data["original"], self.cpu.registers["AX"],
                self.cpu.registers["BX"], self.cpu.registers["IP"]
            ))
            self.history.yview_moveto(1)
            self.write_output(f"Executed: {data['original']}")
            self.highlight_instruction()
            if self.current_instruction >= len(self.program) and not self.halted:
                self.write_output("Execution completed successfully!")
        except Exception as error:
            self.write_output(f"Execution Error at line {data['line_number']}: {error}")
            messagebox.showerror("Execution Error", f"Line {data['line_number']}:\n{error}")
            self.current_instruction = old_ip
        self.update_display()

    def run_program(self):
        if not self.program and not self.load_program():
            return
        count = 0
        while self.current_instruction < len(self.program) and not self.halted:
            previous = self.current_instruction
            self.step_program()
            self.root.update_idletasks()
            count += 1
            if self.current_instruction == previous or count > 10000:
                if count > 10000:
                    self.write_output("Safety stop: instruction limit reached (possible infinite loop).")
                break

    def reset_program(self):
        self.cpu.reset()
        self.current_instruction = 0
        self.halted = False
        self.program = []
        self.executor.set_labels({})
        for item in self.history.get_children():
            self.history.delete(item)
        self.clear_output()
        self.code_editor.tag_remove("current", "1.0", "end")
        self.update_display()
        self.write_output("CPU, registers, flags, memory and stack reset.")

    def update_display(self):
        for register, label in self.register_labels.items():
            value = self.cpu.get_register(register)
            label.config(text=f"{value:04X}H ({value})")
        for flag, label in self.flag_labels.items():
            value = self.cpu.flags[flag]
            label.config(text=f"{flag}: {value}",
                         fg="#4ade80" if value else "#fbbf24")
        mem = self.cpu.read_memory16(self.cpu.registers["DS"], 0x0200)
        self.memory_label.config(text=f"{mem:04X}H at DS:0200H")


if __name__ == "__main__":
    root = tk.Tk()
    app = MicroDebug8086(root)
    root.mainloop()
