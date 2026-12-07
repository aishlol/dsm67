/* =====================================================================
   MicroDebug 8086 — Frontend IDE, Syllabus Practicals & PDF Export
   ===================================================================== */

const SYLLABUS_HEADER = {
  institute: "Vishwakarma Institute of Technology",
  department: "Computer Science & Engineering (Artificial Intelligence) - AY 2026-27",
  docRef: "Issue 01: Rev No. 00: Dt. 01/08/22 | Page 32",
};

const SYLLABUS_PRACTICALS = [
  {
    id: "8",
    shortTitle: "Accept & Display 5x 64-bit Hex Numbers",
    ps: "Write an X86/64 ALP to accept five 64 bit Hexadecimal numbers from user and store them in an array and display the accepted numbers.",
  },
  {
    id: "9",
    shortTitle: "Accept String & Display Length",
    ps: "Write an X86/64 ALP to accept a string and to display its length.",
  },
  {
    id: "10",
    shortTitle: "Largest of Byte / Word / Dword / 64-bit Numbers",
    ps: "Write an X86/64 ALP to find the largest of given Byte/Word/Dword/64-bit numbers.",
  },
  {
    id: "11",
    shortTitle: "Switch-Case 64-bit Hex Arithmetic (+, -, *, /)",
    ps: "Write a switch case driven X86/64 ALP to perform 64-bit hexadecimal arithmetic operations (+,-,*, /) using suitable macros. Define procedure for each operation.",
  },
  {
    id: "12",
    shortTitle: "Count Positive & Negative Numbers in Array",
    ps: "Write an X86/64 ALP to count number of positive and negative numbers from the array.",
  },
  {
    id: "13",
    shortTitle: "4-Digit Hex <-> 5-Digit BCD Menu Converter",
    ps: "Write X86/64 ALP to convert 4-digit Hex number into its equivalent BCD number and 5-digit BCD number into its equivalent HEX number. Make your program user friendly to accept the choice from user for: (a) HEX to BCD b) BCD to HEX (c) EXIT",
  },
];

const INSTRUCTION_DOCS = [
  { name: "SYSCALL", cat: "Linux x64", syntax: "SYSCALL", flags: "RCX,R11", desc: "x86-64 Linux syscall: RAX=0 read, RAX=1 write, RAX=60 exit (RDI,RSI,RDX)." },
  { name: "INT", cat: "Interrupt", syntax: "INT 80H / 21H", flags: "IF,TF", desc: "Linux 32-bit (INT 80h: EAX=1 exit, 3 read, 4 write) or DOS (INT 21h)." },
  { name: "MOV", cat: "Transfer", syntax: "MOV dst, src", flags: "None", desc: "Copy 8/16/32/64-bit value from src to dst." },
  { name: "MOVZX", cat: "Transfer", syntax: "MOVZX dst, src", flags: "None", desc: "Zero-extend 8/16-bit src into 16/32/64-bit dst." },
  { name: "MOVSX", cat: "Transfer", syntax: "MOVSX dst, src", flags: "None", desc: "Sign-extend 8/16-bit src into 16/32/64-bit dst." },
  { name: "LEA", cat: "Transfer", syntax: "LEA dst, [mem]", flags: "None", desc: "Load effective address into register." },
  { name: "XCHG", cat: "Transfer", syntax: "XCHG op1, op2", flags: "None", desc: "Exchange contents of two operands." },
  { name: "PUSH", cat: "Stack", syntax: "PUSH src", flags: "None", desc: "Push 16/64-bit value onto stack (RSP)." },
  { name: "POP", cat: "Stack", syntax: "POP dst", flags: "None", desc: "Pop top of stack into dst." },
  { name: "ADD", cat: "Arithmetic", syntax: "ADD dst, src", flags: "CF,PF,AF,ZF,SF,OF", desc: "Add src to dst." },
  { name: "SUB", cat: "Arithmetic", syntax: "SUB dst, src", flags: "CF,PF,AF,ZF,SF,OF", desc: "Subtract src from dst." },
  { name: "INC", cat: "Arithmetic", syntax: "INC dst", flags: "PF,AF,ZF,SF,OF", desc: "Increment operand by 1 (preserves CF)." },
  { name: "DEC", cat: "Arithmetic", syntax: "DEC dst", flags: "PF,AF,ZF,SF,OF", desc: "Decrement operand by 1 (preserves CF)." },
  { name: "CMP", cat: "Arithmetic", syntax: "CMP op1, op2", flags: "CF,PF,AF,ZF,SF,OF", desc: "Compare op1 - op2 and update flags." },
  { name: "MUL", cat: "Arithmetic", syntax: "MUL src", flags: "CF,OF", desc: "Unsigned multiply: RDX:RAX = RAX * src (64-bit)." },
  { name: "IMUL", cat: "Arithmetic", syntax: "IMUL src", flags: "CF,OF", desc: "Signed multiply (1, 2, or 3 operands)." },
  { name: "DIV", cat: "Arithmetic", syntax: "DIV src", flags: "Undef", desc: "Unsigned divide: RAX = RDX:RAX / src, RDX = rem." },
  { name: "IDIV", cat: "Arithmetic", syntax: "IDIV src", flags: "Undef", desc: "Signed divide: RAX = RDX:RAX / src, RDX = rem." },
  { name: "CQO", cat: "Arithmetic", syntax: "CQO", flags: "None", desc: "Sign-extend RAX into RDX:RAX." },
  { name: "AND", cat: "Logic", syntax: "AND dst, src", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise AND dst and src." },
  { name: "OR", cat: "Logic", syntax: "OR dst, src", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise OR dst and src." },
  { name: "XOR", cat: "Logic", syntax: "XOR dst, src", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise XOR dst and src." },
  { name: "TEST", cat: "Logic", syntax: "TEST op1, op2", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise AND for flag testing." },
  { name: "NOT", cat: "Logic", syntax: "NOT dst", flags: "None", desc: "Bitwise one's complement." },
  { name: "BT", cat: "Bit", syntax: "BT dst, bit", flags: "CF", desc: "Copy bit at index into Carry Flag (CF)." },
  { name: "SHL", cat: "Shift", syntax: "SHL dst, count", flags: "CF,OF,PF,ZF,SF", desc: "Logical shift left." },
  { name: "SHR", cat: "Shift", syntax: "SHR dst, count", flags: "CF,OF,PF,ZF,SF", desc: "Logical shift right." },
  { name: "ROL", cat: "Shift", syntax: "ROL dst, count", flags: "CF,OF", desc: "Rotate bits left." },
  { name: "ROR", cat: "Shift", syntax: "ROR dst, count", flags: "CF,OF", desc: "Rotate bits right." },
  { name: "JMP", cat: "Branch", syntax: "JMP label", flags: "None", desc: "Unconditional jump." },
  { name: "JE", cat: "Branch", syntax: "JE / JZ label", flags: "None", desc: "Jump if Equal / Zero (ZF = 1)." },
  { name: "JNE", cat: "Branch", syntax: "JNE / JNZ label", flags: "None", desc: "Jump if Not Equal (ZF = 0)." },
  { name: "JG", cat: "Branch", syntax: "JG / JL / JGE / JLE", flags: "None", desc: "Signed conditional jumps." },
  { name: "JA", cat: "Branch", syntax: "JA / JB / JAE / JBE", flags: "None", desc: "Unsigned conditional jumps." },
  { name: "JC", cat: "Branch", syntax: "JC / JNC / JS / JNS", flags: "None", desc: "Jump on Carry or Sign flag." },
  { name: "LOOP", cat: "Branch", syntax: "LOOP label", flags: "None", desc: "Decrement RCX/CX and jump if != 0." },
  { name: "CALL", cat: "Branch", syntax: "CALL proc", flags: "None", desc: "Push return address and call procedure." },
  { name: "RET", cat: "Branch", syntax: "RET", flags: "None", desc: "Pop return address from stack." },
  { name: "%MACRO", cat: "Preprocessor", syntax: "%macro name N ... %endmacro", flags: "None", desc: "Define multi-line NASM macro (%1, %2, %%local)." },
];

const REGISTERS_64_LIST = [
  "RAX", "RBX", "RCX", "RDX",
  "RSI", "RDI", "RBP", "RSP",
  "R8", "R9", "R10", "R11",
  "R12", "R13", "R14", "R15",
  "RIP",
];

const REGISTERS_16_LIST = [
  "AX", "BX", "CX", "DX",
  "SI", "DI", "SP", "BP",
  "IP", "CS", "DS", "SS", "ES",
];

const ALL_REG_NAMES = new Set([
  "RAX", "RBX", "RCX", "RDX", "RSI", "RDI", "RBP", "RSP", "RIP",
  "R8", "R9", "R10", "R11", "R12", "R13", "R14", "R15",
  "EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP", "ESP", "EIP",
  "R8D", "R9D", "R10D", "R11D", "R12D", "R13D", "R14D", "R15D",
  "AX", "BX", "CX", "DX", "SI", "DI", "SP", "BP", "IP", "CS", "DS", "SS", "ES",
  "R8W", "R9W", "R10W", "R11W", "R12W", "R13W", "R14W", "R15W",
  "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH", "SIL", "DIL", "BPL", "SPL",
  "R8B", "R9B", "R10B", "R11B", "R12B", "R13B", "R14B", "R15B",
]);

const DIRECTIVE_NAMES = new Set([
  "SECTION", "SEGMENT", "GLOBAL", "EXTERN", "EXTRN", "BITS", "USE64", "USE32", "DEFAULT",
  "DB", "DW", "DD", "DQ", "DT", "RESB", "RESW", "RESD", "RESQ", "EQU", "TIMES", "ORG",
  "PROC", "ENDP", "END", "DUP", "OFFSET", "PTR", "BYTE", "WORD", "DWORD", "QWORD", "REL",
  "ENDS", "ASSUME", "SHORT", "NEAR", "FAR", "REP", "REPE", "REPZ", "REPNE", "REPNZ",
  ".MODEL", ".STACK", ".DATA", ".BSS", ".RODATA", ".TEXT", ".CODE", "SMALL", "TINY", "@DATA",
  "%MACRO", "%ENDMACRO", "%DEFINE", "%IDEFINE", "%ASSIGN",
]);

const INSTR_NAMES = new Set(INSTRUCTION_DOCS.map((d) => d.name).concat([
  "MOVSXD", "BSWAP", "PUSHF", "PUSHFQ", "POPF", "POPFQ", "PUSHA", "POPA", "ENTER", "LEAVE",
  "LAHF", "SAHF", "XLAT", "XLATB", "IN", "OUT", "ADC", "SBB", "NEG", "CBW", "CWDE", "CDQE",
  "CWD", "CDQ", "CQO", "DAA", "DAS", "AAA", "AAS", "AAM", "AAD", "SAL", "SAR", "RCL", "RCR",
  "BTS", "BTR", "BTC", "BSF", "BSR",
  "JZ", "JNZ", "JGE", "JNL", "JNLE", "JNGE", "JLE", "JNG", "JNBE", "JAE", "JNB", "JNC",
  "JNAE", "JBE", "JNA", "JS", "JNS", "JO", "JNO", "JP", "JPE", "JNP", "JPO",
  "JCXZ", "JECXZ", "JRCXZ", "LOOPE", "LOOPZ", "LOOPNE", "LOOPNZ",
  "MOVSB", "MOVSW", "MOVSD", "MOVSQ", "STOSB", "STOSW", "STOSD", "STOSQ",
  "LODSB", "LODSW", "LODSD", "LODSQ", "CMPSB", "CMPSW", "CMPSD", "CMPSQ",
  "SCASB", "SCASW", "SCASD", "SCASQ", "CLC", "STC", "CMC", "CLD", "STD", "CLI", "STI", "HLT", "NOP",
]));

const ASM_FILE_ICON = `<svg viewBox="0 0 18 18" width="14" height="14" style="flex-shrink:0">
  <path d="M3 2h8l4 4v10H3V2z" fill="#ffffff" stroke="#475569" stroke-width="1.2"/>
  <path d="M11 2v4h4" fill="#dbeafe" stroke="#475569" stroke-width="1"/>
  <rect x="4.5" y="9" width="8.5" height="5.5" rx="1" fill="#0066cc"/>
  <text x="8.7" y="13.2" text-anchor="middle" font-size="4.4" font-weight="700" fill="#ffffff" font-family="monospace">64</text>
</svg>`;

// Unique per-tab session ID for isolated web execution
function getSessionId() {
  let sid = sessionStorage.getItem("x64_ide_sid");
  if (!sid) {
    sid = "s_" + Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
    sessionStorage.setItem("x64_ide_sid", sid);
  }
  return sid;
}

const SESSION_ID = getSessionId();
const PRO_STORAGE_KEY = "x64_ide_pro_unlocked_49";

const appState = {
  files: [],
  openTabs: [], // [{ name, content, dirty, saved }]
  activeFile: null,
  activePracticalId: null,
  cpuState: null,
  analysis: { arch: "x64", diagnostics: [], labels: {}, variables: {}, equ_table: {}, program_preview: [] },
  radix: "hex",
  breakpoints: new Set(),
  isRunning: false,
  continueAfterInput: false,
  lastConsoleLen: 0,
  acItems: [],
  acSelected: 0,
  findMatches: [],
  findIndex: 0,
  proUnlocked: localStorage.getItem(PRO_STORAGE_KEY) === "1",
  paymentConfig: { price_inr: 49, razorpay_key_id: "", upi_id: "" },
};

const $ = (id) => document.getElementById(id);
const editorInput = $("code-input");
const editorPre = $("code-highlight-inner");
const editorGutter = $("editor-gutter");
const lineHighlights = $("line-highlights");
const editorScrollWrap = $("editor-scroll-wrap");

async function api(url, method = "GET", body = null) {
  const opts = {
    method,
    headers: { "X-Session-Id": SESSION_ID },
  };
  if (body !== null) {
    opts.headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(body);
  }
  const resp = await fetch(url, opts);
  const data = await resp.json();
  if (!resp.ok) throw new Error(data.error || "Request failed");
  return data;
}

function escHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

// =====================================================================
// Syntax Highlighter & Gutter
// =====================================================================
function highlightAsmLine(line) {
  let out = "";
  let i = 0;
  const n = line.length;

  while (i < n) {
    const ch = line[i];

    if (ch === ";") {
      out += `<span class="tok-cmt">${escHtml(line.slice(i))}</span>`;
      break;
    }

    if (ch === "'" || ch === '"' || ch === "`") {
      const q = ch;
      let j = i + 1;
      while (j < n && line[j] !== q) j++;
      if (j < n) j++;
      out += `<span class="tok-str">${escHtml(line.slice(i, j))}</span>`;
      i = j;
      continue;
    }

    if (/[A-Za-z0-9_.$?@%]/.test(ch)) {
      let j = i;
      while (j < n && /[A-Za-z0-9_.$?@%]/.test(line[j])) j++;
      const word = line.slice(i, j);
      const upper = word.toUpperCase();

      if (j < n && line[j] === ":") {
        out += `<span class="tok-lbl">${escHtml(word)}:</span>`;
        i = j + 1;
        continue;
      }

      if (INSTR_NAMES.has(upper)) {
        out += `<span class="tok-instr">${escHtml(word)}</span>`;
      } else if (ALL_REG_NAMES.has(upper)) {
        out += `<span class="tok-reg">${escHtml(word)}</span>`;
      } else if (DIRECTIVE_NAMES.has(upper)) {
        out += `<span class="tok-dir">${escHtml(word)}</span>`;
      } else if (/^([+-]?(0X[0-9A-F]+|0B[01]+|[0-9][0-9A-F]*H|[01]+B|[0-7]+[OQ]|[0-9]+D?))$/i.test(upper)) {
        out += `<span class="tok-num">${escHtml(word)}</span>`;
      } else if (appState.analysis.labels[upper] !== undefined || appState.analysis.variables[upper] !== undefined) {
        out += `<span class="tok-lbl">${escHtml(word)}</span>`;
      } else {
        out += escHtml(word);
      }
      i = j;
      continue;
    }

    out += escHtml(ch);
    i++;
  }
  return out || " ";
}

function renderEditorOverlay() {
  const code = editorInput.value;
  const lines = code.split("\n");
  const activeLine = appState.cpuState?.active_line ?? null;
  const diagLines = new Set((appState.analysis?.diagnostics || []).map((d) => d.line));

  editorPre.innerHTML = lines.map(highlightAsmLine).join("\n") + "\n";

  const gutterHtml = [];
  const bandHtml = [];
  for (let idx = 1; idx <= lines.length; idx++) {
    const hasBp = appState.breakpoints.has(idx);
    const isActive = activeLine === idx;
    const hasErr = diagLines.has(idx);

    const markers = [
      hasBp ? `<span class="bp-dot" title="Breakpoint"></span>` : "",
      isActive ? `<span class="ip-arrow" title="Instruction Pointer">&#9654;</span>` : "",
      hasErr ? `<span class="err-mark" title="Error">!</span>` : "",
    ].join("");

    gutterHtml.push(
      `<div class="gutter-line${isActive ? " active-ip" : ""}" data-line="${idx}">` +
      `<span class="gutter-markers">${markers}</span><span>${idx}</span></div>`
    );

    const cls = ["line-hl-band"];
    if (isActive) cls.push("active-ip");
    else if (hasErr) cls.push("has-error");
    else if (hasBp) cls.push("has-bp");
    bandHtml.push(`<div class="${cls.join(" ")}"></div>`);
  }
  editorGutter.innerHTML = gutterHtml.join("");
  lineHighlights.innerHTML = bandHtml.join("");

  const preEl = $("code-highlight");
  editorInput.style.width = Math.max(editorScrollWrap.clientWidth, preEl.scrollWidth + 24) + "px";
  editorInput.style.height = Math.max(editorScrollWrap.clientHeight, preEl.scrollHeight + 24) + "px";
}

function syncEditorScroll() {
  editorGutter.scrollTop = editorScrollWrap.scrollTop;
}

function scrollToLine(lineNum) {
  const lineH = parseInt(getComputedStyle(document.documentElement).getPropertyValue("--editor-line-height"), 10) || 22;
  editorScrollWrap.scrollTop = Math.max(0, (lineNum - 4) * lineH);
  syncEditorScroll();

  const lines = editorInput.value.split("\n");
  let offset = 0;
  for (let i = 0; i < Math.min(lineNum - 1, lines.length); i++) offset += lines[i].length + 1;
  editorInput.focus();
  editorInput.setSelectionRange(offset, offset);
  updateCursorInfo();
}

function updateCursorInfo() {
  const pos = editorInput.selectionStart || 0;
  const upTo = editorInput.value.slice(0, pos);
  const lines = upTo.split("\n");
  const ln = lines.length;
  const col = lines[lines.length - 1].length + 1;
  $("status-cursor").textContent = `${ln} : ${col}`;

  const fullLine = editorInput.value.split("\n")[ln - 1] || "";
  const cleaned = fullLine.split(";")[0].trim().replace(/^[A-Z0-9_.$?@]+:\s*/i, "");
  const mnemonic = (cleaned.split(/\s+/)[0] || "").toUpperCase();
  const doc = INSTRUCTION_DOCS.find((d) => d.name === mnemonic);
  $("cursor-doc").textContent = doc ? `${doc.syntax} — ${doc.desc}` : "";
}

function logTerminal(text, cls = "sys") {
  const box = $("terminal-output");
  const div = document.createElement("div");
  div.className = `term-line ${cls}`;
  div.textContent = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

// =====================================================================
// Render CPU State (64-bit & 16-bit)
// =====================================================================
function formatVal64(hexStr, radix) {
  const hex = (hexStr || "0000000000000000").toUpperCase().padStart(16, "0");
  if (radix === "hex") return hex + "H";
  const big = BigInt("0x" + hex);
  if (radix === "dec") return big.toString(10);
  const signBit = 1n << 63n;
  const mod = 1n << 64n;
  return (big >= signBit ? big - mod : big).toString(10);
}

function formatVal16(val, radix) {
  const v = val & 0xFFFF;
  if (radix === "hex") return v.toString(16).toUpperCase().padStart(4, "0") + "H";
  if (radix === "dec") return String(v);
  return String(v & 0x8000 ? v - 65536 : v);
}

function renderRegisters(state) {
  const grid = $("registers-grid");
  const changed = new Set(state.changed_registers || []);
  const arch = state.arch || "x64";
  $("insp-reg-title").textContent = arch === "x64" ? "64-BIT REGISTERS" : "16-BIT REGISTERS";

  if (arch === "x64") {
    const regs64 = state.registers_64_hex || {};
    grid.innerHTML = REGISTERS_64_LIST.map((r) => {
      const hex = regs64[r] || "0000000000000000";
      const isChanged = changed.has(r);
      const low32 = hex.slice(8);
      return `
        <div class="reg-card${isChanged ? " changed" : ""}" data-reg="${r}" title="Double-click to edit ${r}">
          <div class="reg-top">
            <span class="reg-name">${r}</span>
            <span class="reg-val">${formatVal64(hex, appState.radix)}</span>
          </div>
          <div class="reg-sub"><span>E${r.startsWith("R") && r.length === 3 ? r.slice(1) : r + "D"}: ${low32}</span></div>
        </div>
      `;
    }).join("");
  } else {
    const regs = state.registers || {};
    grid.innerHTML = REGISTERS_16_LIST.map((r) => {
      const val = regs[r] ?? 0;
      const isChanged = changed.has(r);
      const hasSplit = ["AX", "BX", "CX", "DX"].includes(r);
      const hi = (val >> 8) & 0xFF;
      const lo = val & 0xFF;
      const subLeft = hasSplit
        ? `${r[0]}H:${hi.toString(16).toUpperCase().padStart(2, "0")} ${r[0]}L:${lo.toString(16).toUpperCase().padStart(2, "0")}`
        : `DEC ${val}`;
      return `
        <div class="reg-card${isChanged ? " changed" : ""}" data-reg="${r}" title="Double-click to edit ${r}">
          <div class="reg-top">
            <span class="reg-name">${r}</span>
            <span class="reg-val">${formatVal16(val, appState.radix)}</span>
          </div>
          <div class="reg-sub"><span>${subLeft}</span></div>
        </div>
      `;
    }).join("");
  }
}

function renderFlags(state) {
  const strip = $("flags-strip");
  const changed = new Set(state.changed_flags || []);
  const order = ["CF", "PF", "AF", "ZF", "SF", "TF", "IF", "DF", "OF"];
  $("flags-word-hex").textContent = (state.flags_word || 0x0202).toString(16).toUpperCase().padStart(4, "0") + "H";

  strip.innerHTML = order.map((f) => {
    const on = state.flags[f] === 1;
    const ch = changed.has(f);
    return `
      <div class="flag-pill${on ? " on" : ""}${ch ? " changed" : ""}" data-flag="${f}" title="Click to toggle ${f}">
        <span class="fname">${f}</span>
        <span class="fval">${on ? 1 : 0}</span>
      </div>
    `;
  }).join("");
}

function renderMemoryAndStack(state) {
  const grid = $("memory-grid");
  const base = state.memory_base || 0;
  const bytes = state.memory_bytes || [];
  const written = new Set(state.recent_mem_writes || []);
  const padAddr = state.arch === "x64" ? 8 : 5;

  const rows = [];
  for (let r = 0; r < bytes.length; r += 16) {
    const addr = base + r;
    const slice = bytes.slice(r, r + 16);
    const hexHtml = slice.map((b, i) => {
      const phys = addr + i;
      const cls = ["mem-byte"];
      if (written.has(phys)) cls.push("written");
      else if (b !== 0) cls.push("nonzero");
      return `<span class="${cls.join(" ")}" data-addr="${phys}" title="Click to edit ${phys.toString(16).toUpperCase()}H">${b.toString(16).toUpperCase().padStart(2, "0")}</span>`;
    }).join("");
    const asc = slice.map((b) => (b >= 32 && b <= 126 ? escHtml(String.fromCharCode(b)) : ".")).join("");
    rows.push(`<div class="mem-row"><span class="mem-addr">${addr.toString(16).toUpperCase().padStart(padAddr, "0")}</span><span class="mem-bytes">${hexHtml}</span><span class="mem-ascii">${asc}</span></div>`);
  }
  grid.innerHTML = rows.join("");

  $("stack-tower").innerHTML = (state.stack || []).map((item) => `
    <div class="stack-row${item.is_sp ? " is-sp" : ""}">
      <span>${item.offset} ${item.is_sp ? "&larr; SP" : ""}${item.is_bp ? " [BP]" : ""}</span>
      <span>${item.value_hex}H</span>
    </div>
  `).join("");
}

function renderStatusBar(state) {
  const pill = $("status-cpu-pill");
  let label = "Ready";
  if (appState.isRunning) label = "Running";
  else if (state.waiting_for_input) label = "Waiting Input";
  else if (state.last_error) label = "Error";
  else if (state.halted) label = `Halted${state.exit_code !== null ? ` (${state.exit_code})` : ""}`;
  else if (state.paused_reason === "BREAKPOINT") label = "Breakpoint";
  else if (state.executed_count > 0) label = "Paused";
  pill.textContent = label;

  $("status-arch").textContent = `Arch: ${state.arch === "x64" ? "x86-64" : "8086"}`;
  $("status-cycles").textContent = `Cycles: ${state.cycle_count}`;
  $("status-bp").textContent = `Breakpoints: ${appState.breakpoints.size}`;

  const out = state.console_output || "";
  if (out.length > appState.lastConsoleLen) {
    logTerminal(out.slice(appState.lastConsoleLen), "dos");
    appState.lastConsoleLen = out.length;
  } else if (out.length < appState.lastConsoleLen) {
    appState.lastConsoleLen = out.length;
  }

  const wait = state.waiting_for_input;
  const banner = $("io-wait-banner");
  if (wait) {
    banner.classList.remove("hidden");
    $("io-wait-label").textContent = wait.mode === "line" ? "Stdin input (line):" : "Stdin input (char):";
    switchBottomPanel("terminal");
    $("io-stdin-input").focus();
  } else {
    banner.classList.add("hidden");
  }

  if (state.last_error) logTerminal("ERROR: " + state.last_error, "err");
}

function applyState(state) {
  appState.cpuState = state;
  renderRegisters(state);
  renderFlags(state);
  renderMemoryAndStack(state);
  renderStatusBar(state);
  renderEditorOverlay();
}

// =====================================================================
// Live Diagnostics & Symbols
// =====================================================================
let analyzeTimer = null;
function scheduleAnalyze() {
  clearTimeout(analyzeTimer);
  analyzeTimer = setTimeout(runAnalyze, 200);
}

async function runAnalyze() {
  try {
    const arch = $("arch-select").value;
    const res = await api("/api/analyze", "POST", { code: editorInput.value, arch });
    appState.analysis = res;
    renderDiagnostics(res.diagnostics || []);
    renderSymbols(res.labels || {}, res.variables || {}, res.equ_table || {}, res.macros || []);
    renderEditorOverlay();
  } catch (_) {}
}

function renderDiagnostics(diags) {
  const badge = $("problems-badge");
  badge.textContent = diags.length;
  badge.classList.toggle("has-errors", diags.length > 0);
  $("status-problems").textContent = `Errors: ${diags.length}`;

  const box = $("problems-list");
  if (!diags.length) {
    box.innerHTML = `<div style="color:var(--green);padding:6px;">No syntax or assembly errors.</div>`;
    return;
  }
  box.innerHTML = diags.map((d) => `
    <div class="problem-row" data-line="${d.line}">
      <span><strong>[${d.severity.toUpperCase()}]</strong> ${escHtml(d.message)}</span>
      <span style="color:var(--text-muted)">Line ${d.line}</span>
    </div>
  `).join("");
}

function renderSymbols(labels, variables, equs, macros) {
  const rows = [];
  (macros || []).forEach((m) => rows.push(`<li class="symbol-row"><span>%${escHtml(m)}</span><span class="sym-kind">MACRO</span></li>`));
  Object.entries(labels).forEach(([k, v]) => {
    if (!k.startsWith("..@")) {
      rows.push(`<li class="symbol-row" data-sym="${escHtml(k)}"><span>${escHtml(k)}:</span><span class="sym-kind">LBL @${v}</span></li>`);
    }
  });
  Object.entries(variables).forEach(([k, v]) => rows.push(`<li class="symbol-row" data-sym="${escHtml(k)}"><span>${escHtml(k)}</span><span class="sym-kind">${v.offset.toString(16).toUpperCase()}h</span></li>`));
  Object.entries(equs).forEach(([k, v]) => rows.push(`<li class="symbol-row" data-sym="${escHtml(k)}"><span>${escHtml(k)}</span><span class="sym-kind">EQU ${v}</span></li>`));
  $("symbol-list").innerHTML = rows.length ? rows.join("") : `<li class="symbol-row"><span style="color:var(--text-muted)">No symbols yet</span></li>`;
}

// =====================================================================
// Execution Controls
// =====================================================================
async function assembleAndLoad(quiet = false) {
  stopAnimatedRun();
  appState.continueAfterInput = false;
  appState.lastConsoleLen = 0;
  $("terminal-output").innerHTML = "";
  const arch = $("arch-select").value;
  const state = await api("/api/load", "POST", { code: editorInput.value, arch });
  await api("/api/breakpoints", "POST", { breakpoints: Array.from(appState.breakpoints) });
  applyState(state);
  if (!quiet) logTerminal(`Assembled (${state.arch === "x64" ? "x86-64" : "8086"}, ${state.total_instructions} instructions).`, "sys");
  return state;
}

async function stepForward() {
  if (!appState.cpuState || appState.cpuState.total_instructions === 0) await assembleAndLoad(true);
  applyState(await api("/api/step", "POST", {}));
}

async function stepBack() {
  stopAnimatedRun();
  applyState(await api("/api/step_back", "POST", {}));
}

async function resetCPU() {
  stopAnimatedRun();
  appState.continueAfterInput = false;
  appState.lastConsoleLen = 0;
  $("terminal-output").innerHTML = "";
  const arch = $("arch-select").value;
  applyState(await api("/api/load", "POST", { code: editorInput.value, arch }));
  logTerminal("CPU reset.", "sys");
}

function stopAnimatedRun() {
  appState.isRunning = false;
  $("btn-pause").disabled = true;
  if (appState.cpuState) renderStatusBar(appState.cpuState);
}

async function runProgram(resuming = false) {
  if (appState.isRunning) return;
  if (!resuming) {
    await assembleAndLoad(true);
    if ((appState.analysis?.diagnostics || []).some((d) => d.severity === "error")) {
      switchBottomPanel("problems");
      logTerminal("Assembly failed — check Problems tab.", "err");
      return;
    }
  }

  appState.isRunning = true;
  appState.continueAfterInput = true;
  $("btn-pause").disabled = false;
  renderStatusBar(appState.cpuState);

  try {
    const state = await api("/api/run", "POST", { max_steps: 100000 });
    appState.isRunning = false;
    $("btn-pause").disabled = true;
    applyState(state);
    if (state.halted) {
      appState.continueAfterInput = false;
      logTerminal(`\n[Program exited (${state.exit_code ?? 0}) in ${state.executed_count} instructions]`, "sys");
    } else if (state.paused_reason === "BREAKPOINT") {
      appState.continueAfterInput = false;
      logTerminal(`\n[Paused at breakpoint line ${state.active_line}]`, "sys");
    } else if (state.paused_reason === "MAX_STEPS_GUARD") {
      appState.continueAfterInput = false;
      logTerminal(`\n[Stopped at 100,000-step cycle guard]`, "err");
    }
  } catch (err) {
    appState.isRunning = false;
    appState.continueAfterInput = false;
    $("btn-pause").disabled = true;
    logTerminal("Error: " + err.message, "err");
  }
}

// =====================================================================
// Workspace Files & Tabs (ZERO default code!)
// =====================================================================
async function refreshFiles(initBlankIfEmpty = false) {
  const data = await api("/api/files");
  appState.files = data.files || [];
  renderFileList();

  if (initBlankIfEmpty && !appState.activeFile) {
    appState.openTabs = [{ name: "untitled.asm", content: "", dirty: false, saved: false }];
    switchToTab("untitled.asm");
  }
}

function renderFileList() {
  $("file-list").innerHTML = appState.files.length
    ? appState.files.map((f) => `
      <li class="file-row${appState.activeFile === f.name ? " active" : ""}" data-file="${escHtml(f.name)}">
        <span class="file-name">${ASM_FILE_ICON} ${escHtml(f.name)}</span>
        <span class="file-row-actions">
          <button data-rename="${escHtml(f.name)}" title="Rename">&#9998;</button>
          <button data-delete="${escHtml(f.name)}" title="Delete">&times;</button>
        </span>
      </li>
    `).join("")
    : `<li class="symbol-row"><span style="color:var(--text-muted)">No saved files</span></li>`;
}

function renderTabs() {
  $("editor-tabs").innerHTML = appState.openTabs.map((t) => `
    <div class="ed-tab${t.name === appState.activeFile ? " active" : ""}" data-tab="${escHtml(t.name)}">
      ${ASM_FILE_ICON}
      <span>${escHtml(t.name)}${t.dirty ? " *" : ""}</span>
      <button class="ed-tab-close" data-close="${escHtml(t.name)}">&times;</button>
    </div>
  `).join("");
  $("crumb-path").textContent = appState.activeFile || "untitled.asm";
}

async function openWorkspaceFile(name) {
  const existing = appState.openTabs.find((t) => t.name === name);
  if (!existing) {
    const fileData = await api(`/api/files?name=${encodeURIComponent(name)}`);
    appState.openTabs.push({ name: fileData.name, content: fileData.content, dirty: false, saved: true });
  }
  switchToTab(name);
  await assembleAndLoad(true);
}

function switchToTab(name) {
  const tab = appState.openTabs.find((t) => t.name === name);
  if (!tab) return;
  appState.activeFile = name;
  editorInput.value = tab.content;
  renderTabs();
  renderFileList();
  renderEditorOverlay();
  updateCursorInfo();
  runAnalyze();
}

async function saveActiveFile() {
  let targetName = appState.activeFile || "untitled.asm";
  const tab = appState.openTabs.find((t) => t.name === targetName);
  if (tab && !tab.saved) {
    const chosen = prompt("Save assembly file as:", targetName);
    if (!chosen) return;
    targetName = chosen.endsWith(".asm") ? chosen : chosen + ".asm";
    tab.name = targetName;
    appState.activeFile = targetName;
  }
  const content = editorInput.value;
  await api("/api/files/save", "POST", { name: targetName, content });
  if (tab) {
    tab.content = content;
    tab.dirty = false;
    tab.saved = true;
  }
  renderTabs();
  await refreshFiles();
  logTerminal(`Saved ${targetName}`, "sys");
}

// =====================================================================
// Explore: Syllabus Practicals (8-13) — NO default code!
// =====================================================================
function renderPracticals() {
  const box = $("practical-list");
  box.innerHTML = SYLLABUS_PRACTICALS.map((p) => {
    const isActive = appState.activePracticalId === p.id;
    return `
      <div class="practical-card${isActive ? " active expanded" : ""}" data-prac="${p.id}">
        <div class="practical-head">
          <span><span class="prac-num">P${p.id}.</span>${escHtml(p.shortTitle)}</span>
          <span>&#9662;</span>
        </div>
        <div class="practical-body">
          <p class="practical-ps">${escHtml(p.ps)}</p>
          <div class="practical-actions">
            <button class="prac-btn-practice" data-practice="${p.id}">Practice</button>
            <button class="prac-btn-pdf" data-prac-pdf="${p.id}">PDF</button>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

async function startPracticalPractice(pracId) {
  const prac = SYLLABUS_PRACTICALS.find((p) => p.id === pracId);
  if (!prac) return;
  appState.activePracticalId = pracId;
  renderPracticals();

  $("active-ps-title").textContent = `Practical ${prac.id} — ${SYLLABUS_HEADER.institute}`;
  $("active-ps-body").textContent = prac.ps;
  $("active-ps-bar").classList.remove("hidden");

  // Open a clean empty tab (ZERO default code!) unless user already has this practical file open
  const fname = `practical_${prac.id}.asm`;
  const existsInWorkspace = appState.files.some((f) => f.name === fname);
  if (existsInWorkspace) {
    await openWorkspaceFile(fname);
  } else if (!appState.openTabs.some((t) => t.name === fname)) {
    appState.openTabs.push({ name: fname, content: "", dirty: false, saved: false });
    switchToTab(fname);
  } else {
    switchToTab(fname);
  }
  editorInput.focus();
}

function renderReference(filter = "") {
  const q = filter.trim().toUpperCase();
  const items = INSTRUCTION_DOCS.filter(
    (d) => !q || d.name.includes(q) || d.desc.toUpperCase().includes(q) || d.cat.toUpperCase().includes(q)
  );
  $("ref-list").innerHTML = items.map((d) => `
    <div class="ref-card" data-insert="${escHtml(d.syntax)}" title="Click to insert at cursor">
      <div class="ref-head"><span>${escHtml(d.name)}</span><span style="font-size:10px;color:var(--text-muted)">${escHtml(d.cat)}</span></div>
      <div style="font-family:var(--font-mono);font-size:11px;color:var(--accent);margin-top:2px">${escHtml(d.syntax)}</div>
      <div class="ref-desc">${escHtml(d.desc)}</div>
    </div>
  `).join("");
}

// =====================================================================
// Pure-JS A4 PDF Builder & ₹49 Premium Submission Export
// =====================================================================
function updateProUI() {
  const pill = $("pro-status-pill");
  if (appState.proUnlocked) {
    pill.textContent = "Pro Unlocked";
    pill.classList.add("unlocked");
    $("pdf-paywall-card").classList.add("hidden");
    $("pdf-unlocked-card").classList.remove("hidden");
  } else {
    pill.textContent = "Pro \u2022 \u20B949";
    pill.classList.remove("unlocked");
    $("pdf-paywall-card").classList.remove("hidden");
    $("pdf-unlocked-card").classList.add("hidden");
  }
}

async function openPdfModal(pracId = null) {
  const sel = $("pdf-practical-select");
  sel.innerHTML = SYLLABUS_PRACTICALS.map(
    (p) => `<option value="${p.id}">Practical ${p.id}: ${escHtml(p.shortTitle)}</option>`
  ).join("") + `<option value="custom">Custom Problem Statement...</option>`;

  if (pracId) sel.value = pracId;
  else if (appState.activePracticalId) sel.value = appState.activePracticalId;

  $("pdf-custom-ps-wrap").classList.toggle("hidden", sel.value !== "custom");

  const codeLines = editorInput.value.trim() ? editorInput.value.split("\n").length : 0;
  const outputText = (appState.cpuState?.console_output || "").trim();
  const outLines = outputText ? outputText.split("\n").length : 0;
  $("pdf-content-stats").textContent = `Captured Code: ${codeLines} line(s) | Captured Output: ${outLines} line(s)`;

  try {
    appState.paymentConfig = await api("/api/payment/config");
    const upiRow = $("upi-info-row");
    if (appState.paymentConfig.upi_id) {
      upiRow.textContent = `UPI ID: ${appState.paymentConfig.upi_id} (Amount: INR ${appState.paymentConfig.price_inr})`;
      upiRow.classList.remove("hidden");
    } else {
      upiRow.classList.add("hidden");
    }
  } catch (_) {}

  updateProUI();
  $("pdf-modal").classList.remove("hidden");
}

function handleBuyPremium() {
  const cfg = appState.paymentConfig || {};
  if (cfg.razorpay_key_id) {
    const startRazorpay = () => {
      const rzp = new window.Razorpay({
        key: cfg.razorpay_key_id,
        amount: 4900,
        currency: "INR",
        name: "MicroDebug 8086",
        description: "Practical Submission PDF Export (One-time)",
        handler: () => {
          appState.proUnlocked = true;
          localStorage.setItem(PRO_STORAGE_KEY, "1");
          updateProUI();
        },
      });
      rzp.open();
    };
    if (window.Razorpay) {
      startRazorpay();
    } else {
      const s = document.createElement("script");
      s.src = "https://checkout.razorpay.com/v1/checkout.js";
      s.onload = startRazorpay;
      document.head.appendChild(s);
    }
    return;
  }

  // Standard confirmation unlock when no merchant gateway key is configured
  const ok = confirm(
    "Unlock Submission PDF Export (INR 49)?\n\nIncludes formatted A4 PDF generation with Problem Statement, Assembly Code, and Verified Console Output."
  );
  if (ok) {
    appState.proUnlocked = true;
    localStorage.setItem(PRO_STORAGE_KEY, "1");
    updateProUI();
  }
}

function pdfEscape(str) {
  return String(str)
    .replace(/[^\x20-\x7E]/g, " ")
    .replace(/\\/g, "\\\\")
    .replace(/\(/g, "\\(")
    .replace(/\)/g, "\\)");
}

function wrapTextLines(text, maxChars) {
  const out = [];
  const paragraphs = String(text || "").split(/\r?\n/);
  for (const para of paragraphs) {
    if (!para.trim()) {
      out.push("");
      continue;
    }
    const words = para.split(/\s+/);
    let line = "";
    for (const w of words) {
      if (w.length > maxChars) {
        if (line) { out.push(line); line = ""; }
        for (let k = 0; k < w.length; k += maxChars) {
          out.push(w.slice(k, k + maxChars));
        }
        continue;
      }
      const next = line ? line + " " + w : w;
      if (next.length > maxChars) {
        out.push(line);
        line = w;
      } else {
        line = next;
      }
    }
    if (line) out.push(line);
  }
  return out;
}

function wrapMonoLines(text, maxChars) {
  const out = [];
  const rawLines = String(text || "").replace(/\t/g, "    ").split(/\r?\n/);
  for (const raw of rawLines) {
    if (raw.length <= maxChars) {
      out.push(raw);
    } else {
      for (let i = 0; i < raw.length; i += maxChars) {
        out.push(raw.slice(i, i + maxChars));
      }
    }
  }
  return out;
}

function buildSubmissionPdf({ pracLabel, psText, codeText, outputText, studentName, studentRoll }) {
  // A4 page: 595 x 842 pt
  const PAGE_W = 595;
  const PAGE_H = 842;
  const MARGIN_L = 46;
  const MARGIN_R = 46;
  const TOP_Y = 790;
  const BOT_Y = 54;

  const pages = [];
  let cmds = [];
  let y = TOP_Y;

  const newPage = () => {
    if (cmds.length) pages.push(cmds.join("\n"));
    cmds = [];
    y = TOP_Y;
  };

  const ensureSpace = (needed) => {
    if (y - needed < BOT_Y) newPage();
  };

  const drawText = (font, size, x, yy, text, rgb = "0.12 0.14 0.16") => {
    cmds.push(`BT /${font} ${size} Tf ${rgb} rg 1 0 0 1 ${x} ${yy} Tm (${pdfEscape(text)}) Tj ET`);
  };

  const drawRule = (yy, color = "0.82 0.85 0.89") => {
    cmds.push(`q ${color} RG 0.8 w ${MARGIN_L} ${yy} m ${PAGE_W - MARGIN_R} ${yy} l S Q`);
  };

  // Academic Header
  drawText("F2", 14, MARGIN_L, y, SYLLABUS_HEADER.institute, "0 0.31 0.62");
  y -= 17;
  drawText("F1", 10, MARGIN_L, y, SYLLABUS_HEADER.department, "0.25 0.29 0.34");
  y -= 14;
  drawText("F1", 9, MARGIN_L, y, `${SYLLABUS_HEADER.docRef}  |  ${pracLabel}`, "0.40 0.45 0.50");
  y -= 10;

  if (studentName || studentRoll) {
    y -= 6;
    const meta = [studentName ? `Name: ${studentName}` : "", studentRoll ? `Roll / PRN: ${studentRoll}` : ""]
      .filter(Boolean)
      .join("    |    ");
    drawText("F2", 10, MARGIN_L, y, meta, "0.10 0.12 0.15");
    y -= 8;
  }

  drawRule(y, "0 0.40 0.80");
  y -= 22;

  // 1. Problem Statement (PS)
  drawText("F2", 12, MARGIN_L, y, "1. Problem Statement (PS)", "0 0.31 0.62");
  y -= 16;
  const psLines = wrapTextLines(psText || "(No problem statement specified)", 88);
  for (const ln of psLines) {
    ensureSpace(15);
    drawText("F1", 10.5, MARGIN_L, y, ln);
    y -= 14;
  }
  y -= 10;
  drawRule(y);
  y -= 20;

  // 2. Code
  ensureSpace(40);
  drawText("F2", 12, MARGIN_L, y, "2. Assembly Code (x86-64 / 8086 ALP)", "0 0.31 0.62");
  y -= 16;
  const numberedCode = (codeText.trim() ? codeText : "; (Empty editor)")
    .split(/\r?\n/)
    .map((l, idx) => `${String(idx + 1).padStart(3, " ")} | ${l}`)
    .join("\n");
  const codeLines = wrapMonoLines(numberedCode, 84);
  for (const ln of codeLines) {
    ensureSpace(14);
    drawText("F3", 9.2, MARGIN_L + 6, y, ln, "0.08 0.10 0.14");
    y -= 12.5;
  }
  y -= 12;
  drawRule(y);
  y -= 20;

  // 3. Output (O/P)
  ensureSpace(40);
  drawText("F2", 12, MARGIN_L, y, "3. Output (O/P)", "0 0.31 0.62");
  y -= 16;
  const outDisplay = outputText.trim() ? outputText : "(No console output recorded yet - run program before exporting)";
  const outLines = wrapMonoLines(outDisplay, 84);
  for (const ln of outLines) {
    ensureSpace(14);
    drawText("F3", 9.5, MARGIN_L + 6, y, ln, "0.08 0.42 0.20");
    y -= 13;
  }

  if (cmds.length) pages.push(cmds.join("\n"));

  // Assemble PDF 1.4 objects
  const objects = [];
  const addObj = (body) => {
    objects.push(body);
    return objects.length;
  };

  const catalogId = addObj("");
  const pagesId = addObj("");
  const f1Id = addObj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>");
  const f2Id = addObj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>");
  const f3Id = addObj("<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>");

  const pageIds = [];
  const totalPages = pages.length;
  pages.forEach((streamStr, idx) => {
    const footer = `\nBT /F1 8.5 Tf 0.45 0.49 0.54 rg 1 0 0 1 ${MARGIN_L} 28 Tm (MicroDebug 8086 | ${pdfEscape(pracLabel)}) Tj ET` +
      `\nBT /F1 8.5 Tf 0.45 0.49 0.54 rg 1 0 0 1 505 28 Tm (Page ${idx + 1} of ${totalPages}) Tj ET`;
    const fullStream = streamStr + footer;
    const contentId = addObj(`<< /Length ${fullStream.length} >>\nstream\n${fullStream}\nendstream`);
    const pageId = addObj(
      `<< /Type /Page /Parent ${pagesId} 0 R /MediaBox [0 0 ${PAGE_W} ${PAGE_H}] ` +
      `/Resources << /Font << /F1 ${f1Id} 0 R /F2 ${f2Id} 0 R /F3 ${f3Id} 0 R >> >> /Contents ${contentId} 0 R >>`
    );
    pageIds.push(pageId);
  });

  objects[catalogId - 1] = `<< /Type /Catalog /Pages ${pagesId} 0 R >>`;
  objects[pagesId - 1] = `<< /Type /Pages /Kids [${pageIds.map((id) => `${id} 0 R`).join(" ")}] /Count ${pageIds.length} >>`;

  let pdf = "%PDF-1.4\n";
  const offsets = [0];
  for (let i = 0; i < objects.length; i++) {
    offsets.push(pdf.length);
    pdf += `${i + 1} 0 obj\n${objects[i]}\nendobj\n`;
  }
  const xrefStart = pdf.length;
  pdf += `xref\n0 ${objects.length + 1}\n`;
  pdf += "0000000000 65535 f \n";
  for (let i = 1; i <= objects.length; i++) {
    pdf += `${String(offsets[i]).padStart(10, "0")} 00000 n \n`;
  }
  pdf += `trailer\n<< /Size ${objects.length + 1} /Root ${catalogId} 0 R >>\nstartxref\n${xrefStart}\n%%EOF`;
  return new Blob([pdf], { type: "application/pdf" });
}

function downloadSubmissionPdf() {
  if (!appState.proUnlocked) {
    handleBuyPremium();
    return;
  }
  const selVal = $("pdf-practical-select").value;
  let pracLabel = "Custom Practical";
  let psText = $("pdf-custom-ps").value.trim();
  if (selVal !== "custom") {
    const p = SYLLABUS_PRACTICALS.find((x) => x.id === selVal);
    if (p) {
      pracLabel = `Practical ${p.id}`;
      psText = p.ps;
    }
  }

  const blob = buildSubmissionPdf({
    pracLabel,
    psText,
    codeText: editorInput.value,
    outputText: appState.cpuState?.console_output || "",
    studentName: $("pdf-student-name").value.trim(),
    studentRoll: $("pdf-student-roll").value.trim(),
  });

  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${pracLabel.replace(/\s+/g, "_")}_Submission.pdf`;
  a.click();
  $("pdf-modal").classList.add("hidden");
}

// =====================================================================
// Autocomplete, Formatting & Navigation
// =====================================================================
function triggerAutocomplete(force = false) {
  const pos = editorInput.selectionStart;
  const before = editorInput.value.slice(0, pos);
  const match = before.match(/([A-Za-z_.$?@%][A-Za-z0-9_.$?@%]*)$/);
  const prefix = match ? match[1].toUpperCase() : "";
  if (!force && prefix.length < 2) {
    $("autocomplete-popup").classList.add("hidden");
    return;
  }

  const candidates = [];
  INSTRUCTION_DOCS.forEach((d) => candidates.push({ label: d.name, kind: d.cat, insert: d.name + " " }));
  ALL_REG_NAMES.forEach((r) => candidates.push({ label: r, kind: "Reg", insert: r }));
  Object.keys(appState.analysis.labels || {}).forEach((l) => {
    if (!l.startsWith("..@")) candidates.push({ label: l, kind: "Label", insert: l });
  });
  Object.keys(appState.analysis.variables || {}).forEach((v) => candidates.push({ label: v, kind: "Var", insert: v }));

  const filtered = candidates.filter((c) => !prefix || c.label.startsWith(prefix)).slice(0, 12);
  if (!filtered.length) {
    $("autocomplete-popup").classList.add("hidden");
    return;
  }

  appState.acItems = filtered;
  appState.acSelected = 0;

  const linesUpTo = before.split("\n");
  const ln = linesUpTo.length;
  const col = linesUpTo[ln - 1].length;
  const lineH = parseInt(getComputedStyle(document.documentElement).getPropertyValue("--editor-line-height"), 10) || 22;

  const pop = $("autocomplete-popup");
  pop.style.top = Math.min(editorScrollWrap.clientHeight - 40, ln * lineH - editorScrollWrap.scrollTop + 14) + "px";
  pop.style.left = Math.min(editorScrollWrap.clientWidth - 240, 68 + col * 8.4) + "px";
  pop.innerHTML = filtered.map((c, idx) => `
    <div class="ac-item${idx === 0 ? " selected" : ""}" data-ac="${idx}">
      <span>${c.label}</span><span class="ac-kind">${c.kind}</span>
    </div>
  `).join("");
  pop.classList.remove("hidden");
}

function applyAutocomplete(idx) {
  const item = appState.acItems[idx];
  if (!item) return;
  const pos = editorInput.selectionStart;
  const before = editorInput.value.slice(0, pos);
  const after = editorInput.value.slice(pos);
  const match = before.match(/([A-Za-z_.$?@%][A-Za-z0-9_.$?@%]*)$/);
  const start = match ? pos - match[1].length : pos;
  editorInput.value = editorInput.value.slice(0, start) + item.insert + after;
  const newPos = start + item.insert.length;
  editorInput.setSelectionRange(newPos, newPos);
  $("autocomplete-popup").classList.add("hidden");
  onEditorTextChanged();
}

function formatAssembly() {
  const lines = editorInput.value.split("\n");
  const formatted = lines.map((raw) => {
    const trimmed = raw.trim();
    if (!trimmed) return "";
    if (
      trimmed.startsWith(";") || trimmed.startsWith(".") || trimmed.startsWith("%")
      || /^(SECTION|SEGMENT|GLOBAL|EXTERN)\b/i.test(trimmed)
      || /^[A-Z0-9_.$?@]+:\s*$/i.test(trimmed)
      || /\b(PROC|ENDP|END|ENDS)\b/i.test(trimmed)
    ) {
      return trimmed;
    }
    if (/^[A-Z0-9_.$?@]+:/i.test(trimmed)) return trimmed;
    return "    " + trimmed;
  });
  editorInput.value = formatted.join("\n");
  onEditorTextChanged();
}

function toggleLineComment() {
  const pos = editorInput.selectionStart;
  const lines = editorInput.value.split("\n");
  const ln = editorInput.value.slice(0, pos).split("\n").length - 1;
  const cur = lines[ln];
  lines[ln] = cur.trimStart().startsWith(";") ? cur.replace(/^(\s*);\s?/, "$1") : "; " + cur;
  editorInput.value = lines.join("\n");
  onEditorTextChanged();
}

function switchBottomPanel(panelName) {
  document.querySelectorAll(".panel-tab").forEach((b) => b.classList.toggle("active", b.dataset.panel === panelName));
  document.querySelectorAll(".panel-pane").forEach((p) => p.classList.toggle("active", p.id === "panel-" + panelName));
  $("bottom-panel").classList.remove("collapsed");
}

function switchSidebarView(viewName) {
  const sidebar = $("sidebar");
  const activeBtn = document.querySelector(`.act-btn[data-view="${viewName}"]`);
  const wasActive = activeBtn?.classList.contains("active") && !sidebar.classList.contains("collapsed");
  if (wasActive) {
    sidebar.classList.add("collapsed");
    return;
  }
  sidebar.classList.remove("collapsed");
  document.querySelectorAll(".act-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === viewName));
  document.querySelectorAll(".sidebar-pane").forEach((p) => p.classList.toggle("active", p.id === "pane-" + viewName));
}

function onEditorTextChanged() {
  const tab = appState.openTabs.find((t) => t.name === appState.activeFile);
  if (tab) {
    tab.content = editorInput.value;
    tab.dirty = true;
    renderTabs();
  }
  renderEditorOverlay();
  updateCursorInfo();
  scheduleAnalyze();
}

// =====================================================================
// Resizers & Event Bindings
// =====================================================================
function initResizers() {
  const hookV = (resizerId, targetId, invert = false) => {
    const res = $(resizerId);
    const target = $(targetId);
    let dragging = false;
    res.addEventListener("mousedown", (e) => { dragging = true; e.preventDefault(); });
    window.addEventListener("mousemove", (e) => {
      if (!dragging) return;
      const rect = target.getBoundingClientRect();
      const w = invert ? rect.right - e.clientX : e.clientX - rect.left;
      target.style.width = Math.max(190, Math.min(540, w)) + "px";
      renderEditorOverlay();
    });
    window.addEventListener("mouseup", () => { dragging = false; });
  };
  hookV("resizer-left", "sidebar", false);
  hookV("resizer-right", "inspector-panel", true);

  const resB = $("resizer-bottom");
  const bottom = $("bottom-panel");
  let dragH = false;
  resB.addEventListener("mousedown", (e) => { dragH = true; e.preventDefault(); });
  window.addEventListener("mousemove", (e) => {
    if (!dragH) return;
    const rect = bottom.getBoundingClientRect();
    bottom.style.height = Math.max(110, Math.min(520, rect.bottom - e.clientY)) + "px";
    renderEditorOverlay();
  });
  window.addEventListener("mouseup", () => { dragH = false; });
}

function bindEvents() {
  // Top Toolbar
  $("tb-new").addEventListener("click", async () => {
    const name = prompt("New assembly file name (e.g. exp8.asm):");
    if (!name) return;
    const saved = await api("/api/files/save", "POST", { name, content: "" });
    await refreshFiles();
    await openWorkspaceFile(saved.name);
  });
  $("tb-open").addEventListener("click", () => $("hidden-file-input").click());
  $("btn-save").addEventListener("click", () => saveActiveFile());
  $("btn-export-asm").addEventListener("click", () => {
    const blob = new Blob([editorInput.value], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = appState.activeFile || "program.asm";
    a.click();
  });
  $("btn-assemble").addEventListener("click", () => assembleAndLoad());
  $("btn-run").addEventListener("click", () => runProgram(false));
  $("btn-step").addEventListener("click", () => stepForward());
  $("btn-back").addEventListener("click", () => stepBack());
  $("btn-pause").addEventListener("click", () => stopAnimatedRun());
  $("btn-reset").addEventListener("click", () => resetCPU());
  $("tb-find").addEventListener("click", () => {
    $("find-widget").classList.remove("hidden");
    $("find-input").focus();
  });
  $("btn-format").addEventListener("click", () => formatAssembly());
  $("btn-toggle-inspector").addEventListener("click", (e) => {
    const panel = $("inspector-panel");
    panel.classList.toggle("collapsed");
    e.currentTarget.classList.toggle("active", !panel.classList.contains("collapsed"));
  });
  $("arch-select").addEventListener("change", () => runAnalyze());

  document.querySelectorAll(".act-btn").forEach((b) => {
    b.addEventListener("click", () => switchSidebarView(b.dataset.view));
  });
  $("btn-new-file").addEventListener("click", () => $("tb-new").click());
  $("btn-refresh-files").addEventListener("click", () => refreshFiles());

  // Explore Practicals
  $("practical-list").addEventListener("click", (e) => {
    const pracBtn = e.target.closest("[data-practice]");
    if (pracBtn) {
      e.stopPropagation();
      startPracticalPractice(pracBtn.dataset.practice);
      return;
    }
    const pdfBtn = e.target.closest("[data-prac-pdf]");
    if (pdfBtn) {
      e.stopPropagation();
      openPdfModal(pdfBtn.dataset.pracPdf);
      return;
    }
    const head = e.target.closest(".practical-head");
    if (head) {
      head.parentElement.classList.toggle("expanded");
    }
  });

  $("btn-open-pdf-modal").addEventListener("click", () => openPdfModal());
  $("btn-ps-pdf").addEventListener("click", () => openPdfModal(appState.activePracticalId));
  $("btn-ps-close").addEventListener("click", () => $("active-ps-bar").classList.add("hidden"));

  $("pdf-modal-close").addEventListener("click", () => $("pdf-modal").classList.add("hidden"));
  $("pdf-modal").addEventListener("click", (e) => {
    if (e.target === $("pdf-modal")) $("pdf-modal").classList.add("hidden");
  });
  $("pdf-practical-select").addEventListener("change", (e) => {
    $("pdf-custom-ps-wrap").classList.toggle("hidden", e.target.value !== "custom");
  });
  $("btn-buy-premium").addEventListener("click", handleBuyPremium);
  $("btn-download-pdf").addEventListener("click", downloadSubmissionPdf);

  // Files list
  $("file-list").addEventListener("click", async (e) => {
    const del = e.target.closest("[data-delete]");
    if (del) {
      e.stopPropagation();
      const fn = del.dataset.delete;
      if (confirm(`Delete ${fn}?`)) {
        await api("/api/files/delete", "POST", { name: fn });
        appState.openTabs = appState.openTabs.filter((t) => t.name !== fn);
        if (appState.activeFile === fn) appState.activeFile = null;
        await refreshFiles(true);
      }
      return;
    }
    const ren = e.target.closest("[data-rename]");
    if (ren) {
      e.stopPropagation();
      const oldN = ren.dataset.rename;
      const newN = prompt("Rename file to:", oldN);
      if (newN && newN !== oldN) {
        const res = await api("/api/files/rename", "POST", { old_name: oldN, new_name: newN });
        const tab = appState.openTabs.find((t) => t.name === oldN);
        if (tab) tab.name = res.new_name;
        if (appState.activeFile === oldN) appState.activeFile = res.new_name;
        renderTabs();
        await refreshFiles();
      }
      return;
    }
    const row = e.target.closest("[data-file]");
    if (row) await openWorkspaceFile(row.dataset.file);
  });

  // Tabs
  $("editor-tabs").addEventListener("click", (e) => {
    const cls = e.target.closest("[data-close]");
    if (cls) {
      e.stopPropagation();
      const name = cls.dataset.close;
      appState.openTabs = appState.openTabs.filter((t) => t.name !== name);
      if (appState.activeFile === name) {
        const next = appState.openTabs[0];
        if (next) switchToTab(next.name);
        else {
          appState.openTabs = [{ name: "untitled.asm", content: "", dirty: false, saved: false }];
          switchToTab("untitled.asm");
        }
      } else renderTabs();
      return;
    }
    const tab = e.target.closest("[data-tab]");
    if (tab) switchToTab(tab.dataset.tab);
  });

  // Editor events
  editorInput.addEventListener("input", () => {
    onEditorTextChanged();
    triggerAutocomplete(false);
  });
  editorInput.addEventListener("click", updateCursorInfo);
  editorInput.addEventListener("keyup", (e) => {
    if (!["ArrowUp", "ArrowDown", "Enter", "Escape"].includes(e.key)) updateCursorInfo();
  });
  editorScrollWrap.addEventListener("scroll", syncEditorScroll);

  editorInput.addEventListener("keydown", (e) => {
    const pop = $("autocomplete-popup");
    if (!pop.classList.contains("hidden")) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        appState.acSelected = (appState.acSelected + 1) % appState.acItems.length;
        pop.querySelectorAll(".ac-item").forEach((el, i) => el.classList.toggle("selected", i === appState.acSelected));
        return;
      }
      if (e.key === "ArrowUp") {
        e.preventDefault();
        appState.acSelected = (appState.acSelected - 1 + appState.acItems.length) % appState.acItems.length;
        pop.querySelectorAll(".ac-item").forEach((el, i) => el.classList.toggle("selected", i === appState.acSelected));
        return;
      }
      if (e.key === "Enter" || e.key === "Tab") {
        e.preventDefault();
        applyAutocomplete(appState.acSelected);
        return;
      }
      if (e.key === "Escape") {
        pop.classList.add("hidden");
        return;
      }
    }

    if (e.key === "Tab") {
      e.preventDefault();
      const s = editorInput.selectionStart;
      const end = editorInput.selectionEnd;
      editorInput.value = editorInput.value.slice(0, s) + "    " + editorInput.value.slice(end);
      editorInput.setSelectionRange(s + 4, s + 4);
      onEditorTextChanged();
    } else if (e.ctrlKey && e.code === "Space") {
      e.preventDefault();
      triggerAutocomplete(true);
    }
  });

  $("autocomplete-popup").addEventListener("click", (e) => {
    const item = e.target.closest("[data-ac]");
    if (item) applyAutocomplete(parseInt(item.dataset.ac, 10));
  });

  editorGutter.addEventListener("click", async (e) => {
    const row = e.target.closest("[data-line]");
    if (!row) return;
    const ln = parseInt(row.dataset.line, 10);
    if (appState.breakpoints.has(ln)) appState.breakpoints.delete(ln);
    else appState.breakpoints.add(ln);
    applyState(await api("/api/breakpoints", "POST", { breakpoints: Array.from(appState.breakpoints) }));
  });

  document.querySelectorAll(".panel-tab").forEach((b) => {
    b.addEventListener("click", () => switchBottomPanel(b.dataset.panel));
  });
  document.querySelectorAll(".insp-tab").forEach((b) => {
    b.addEventListener("click", () => {
      document.querySelectorAll(".insp-tab").forEach((t) => t.classList.toggle("active", t === b));
      document.querySelectorAll(".insp-pane").forEach((p) => p.classList.toggle("active", p.id === "insp-" + b.dataset.insp));
    });
  });

  $("btn-clear-terminal").addEventListener("click", () => { $("terminal-output").innerHTML = ""; });
  $("btn-toggle-bottom-max").addEventListener("click", () => { $("bottom-panel").classList.toggle("maximized"); });

  $("radix-group").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-radix]");
    if (!btn) return;
    appState.radix = btn.dataset.radix;
    document.querySelectorAll(".radix-btn").forEach((b) => b.classList.toggle("active", b === btn));
    if (appState.cpuState) renderRegisters(appState.cpuState);
  });

  $("registers-grid").addEventListener("dblclick", async (e) => {
    const card = e.target.closest("[data-reg]");
    if (!card) return;
    const reg = card.dataset.reg;
    const cur = appState.cpuState?.registers_64_hex?.[reg] || "0";
    const val = prompt(`Set ${reg} (e.g. 1A2BH, 42, 0xFF):`, "0x" + cur);
    if (val === null) return;
    try {
      applyState(await api("/api/edit_register", "POST", { name: reg, value: val }));
    } catch (err) {
      alert(err.message);
    }
  });

  $("flags-strip").addEventListener("click", async (e) => {
    const pill = e.target.closest("[data-flag]");
    if (pill) applyState(await api("/api/toggle_flag", "POST", { flag: pill.dataset.flag }));
  });

  const jumpMem = async (addrVal) => applyState(await api(`/api/state?mem_base=${encodeURIComponent(addrVal)}`));
  $("mem-go-btn").addEventListener("click", () => {
    const addr = parseInt($("mem-addr-input").value.trim(), 16);
    if (!isNaN(addr)) jumpMem(addr);
  });
  document.querySelectorAll(".mem-presets button").forEach((btn) => {
    btn.addEventListener("click", () => {
      let a = 0x00401000;
      if (btn.dataset.addr === "DATA") a = appState.cpuState?.data_base ?? 0x00401000;
      else if (btn.dataset.addr === "BSS") a = appState.cpuState?.bss_base ?? 0x00410000;
      else if (btn.dataset.addr === "SP") {
        const spHex = appState.cpuState?.registers_64_hex?.RSP;
        a = spHex ? parseInt(spHex, 16) : (appState.cpuState?.registers?.SP ?? 0xFFFE);
      }
      $("mem-addr-input").value = a.toString(16).toUpperCase().padStart(8, "0");
      jumpMem(a);
    });
  });
  $("memory-grid").addEventListener("click", async (e) => {
    const cell = e.target.closest(".mem-byte");
    if (!cell) return;
    const phys = parseInt(cell.dataset.addr, 10);
    const valStr = prompt(`Edit byte at ${phys.toString(16).toUpperCase()}H (hex):`, cell.textContent);
    if (valStr === null) return;
    const byteVal = parseInt(valStr, 16);
    if (!isNaN(byteVal)) applyState(await api("/api/edit_memory", "POST", { addr: phys, value: byteVal }));
  });

  // Stdin submission with automatic continuation if running!
  const sendStdin = async () => {
    const inp = $("io-stdin-input");
    const mode = appState.cpuState?.waiting_for_input?.mode || "line";
    let val = inp.value;
    if (mode === "line") val += "\n";
    if (!val) val = "\n";
    inp.value = "";
    const state = await api("/api/input", "POST", { text: val });
    applyState(state);
    if (appState.continueAfterInput && !state.halted && !state.waiting_for_input && !state.last_error) {
      await runProgram(true);
    }
  };
  $("io-stdin-send").addEventListener("click", sendStdin);
  $("io-stdin-input").addEventListener("keydown", (e) => { if (e.key === "Enter") sendStdin(); });

  $("terminal-cmd").addEventListener("keydown", async (e) => {
    if (e.key !== "Enter") return;
    const cmd = e.target.value.trim();
    e.target.value = "";
    if (!cmd) return;
    if (cmd.toLowerCase() === "clear") { $("terminal-output").innerHTML = ""; return; }
    logTerminal("asm> " + cmd, "cmd");
    try {
      const res = await api("/api/terminal", "POST", { command: cmd });
      if (res.output) logTerminal(res.output, "sys");
      applyState(res.state);
    } catch (err) {
      logTerminal("ERR: " + err.message, "err");
    }
  });

  $("problems-list").addEventListener("click", (e) => {
    const row = e.target.closest("[data-line]");
    if (row) scrollToLine(parseInt(row.dataset.line, 10));
  });
  $("status-problems").addEventListener("click", () => switchBottomPanel("problems"));

  $("ref-search").addEventListener("input", (e) => renderReference(e.target.value));
  $("ref-list").addEventListener("click", (e) => {
    const card = e.target.closest("[data-insert]");
    if (!card) return;
    const pos = editorInput.selectionStart;
    const snip = card.dataset.insert + "\n";
    editorInput.value = editorInput.value.slice(0, pos) + snip + editorInput.value.slice(pos);
    onEditorTextChanged();
  });

  $("find-close-btn").addEventListener("click", () => $("find-widget").classList.add("hidden"));
  $("find-input").addEventListener("input", () => {
    const q = $("find-input").value;
    if (!q) { $("find-count").textContent = "0 matches"; return; }
    const re = new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi");
    const matches = [...editorInput.value.matchAll(re)];
    appState.findMatches = matches.map((m) => ({ start: m.index, end: m.index + m[0].length }));
    appState.findIndex = 0;
    $("find-count").textContent = `${matches.length} match${matches.length === 1 ? "" : "es"}`;
  });
  $("find-next-btn").addEventListener("click", () => {
    if (!appState.findMatches.length) return;
    const m = appState.findMatches[appState.findIndex % appState.findMatches.length];
    appState.findIndex++;
    editorInput.focus();
    editorInput.setSelectionRange(m.start, m.end);
  });
  $("replace-one-btn").addEventListener("click", () => {
    const q = $("find-input").value;
    const rep = $("replace-input").value;
    if (!q) return;
    editorInput.value = editorInput.value.replace(q, rep);
    onEditorTextChanged();
  });
  $("replace-all-btn").addEventListener("click", () => {
    const q = $("find-input").value;
    const rep = $("replace-input").value;
    if (!q) return;
    editorInput.value = editorInput.value.split(q).join(rep);
    onEditorTextChanged();
  });

  $("hidden-file-input").addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const text = await file.text();
    const saved = await api("/api/files/save", "POST", { name: file.name, content: text });
    await refreshFiles();
    await openWorkspaceFile(saved.name);
    e.target.value = "";
  });

  $("symbol-list").addEventListener("click", (e) => {
    const row = e.target.closest("[data-sym]");
    if (!row) return;
    const sym = row.dataset.sym;
    const varInfo = appState.analysis.variables?.[sym];
    if (varInfo?.line) { scrollToLine(varInfo.line); return; }
    const idx = appState.analysis.labels?.[sym];
    const preview = appState.analysis.program_preview?.[idx];
    if (preview?.line_number) scrollToLine(preview.line_number);
  });

  window.addEventListener("resize", renderEditorOverlay);

  window.addEventListener("keydown", (e) => {
    if (e.key === "F5" && e.shiftKey) { e.preventDefault(); resetCPU(); }
    else if (e.key === "F5") { e.preventDefault(); runProgram(false); }
    else if (e.key === "F10" && e.shiftKey) { e.preventDefault(); stepBack(); }
    else if (e.key === "F10") { e.preventDefault(); stepForward(); }
    else if (e.ctrlKey && e.key.toLowerCase() === "s") { e.preventDefault(); saveActiveFile(); }
    else if (e.ctrlKey && e.key.toLowerCase() === "n") { e.preventDefault(); $("tb-new").click(); }
    else if (e.ctrlKey && e.key.toLowerCase() === "f") { e.preventDefault(); $("tb-find").click(); }
    else if (e.ctrlKey && e.key === "/") { e.preventDefault(); toggleLineComment(); }
    else if (e.ctrlKey && e.key === "Enter") { e.preventDefault(); assembleAndLoad(); }
    else if (e.ctrlKey && e.key.toLowerCase() === "b") { e.preventDefault(); $("sidebar").classList.toggle("collapsed"); }
    else if (e.ctrlKey && e.key.toLowerCase() === "j") { e.preventDefault(); $("bottom-panel").classList.toggle("collapsed"); }
    else if (e.key === "Escape") {
      $("find-widget").classList.add("hidden");
      $("pdf-modal").classList.add("hidden");
      $("autocomplete-popup").classList.add("hidden");
    }
  });
}

async function boot() {
  initResizers();
  bindEvents();
  renderPracticals();
  renderReference();
  updateProUI();

  await refreshFiles(true);
  applyState(await api("/api/state"));
}

boot().catch((err) => {
  console.error(err);
  logTerminal("Startup error: " + err.message, "err");
});
