/* =====================================================================
   MicroDebug 8086 — Professional White & Blue Assembly IDE Frontend
   ===================================================================== */

const INSTRUCTION_DOCS = [
  { name: "MOV", cat: "Transfer", syntax: "MOV dst, src", flags: "None", desc: "Copy 8/16-bit value from src to dst." },
  { name: "XCHG", cat: "Transfer", syntax: "XCHG op1, op2", flags: "None", desc: "Exchange contents of two registers or reg/mem." },
  { name: "LEA", cat: "Transfer", syntax: "LEA reg16, mem", flags: "None", desc: "Load effective offset address into reg16." },
  { name: "PUSH", cat: "Stack", syntax: "PUSH src16", flags: "None", desc: "Decrement SP by 2 and push 16-bit word onto stack." },
  { name: "POP", cat: "Stack", syntax: "POP dst16", flags: "None", desc: "Pop 16-bit word from [SS:SP] into dst16." },
  { name: "PUSHF", cat: "Stack", syntax: "PUSHF", flags: "None", desc: "Push 16-bit FLAGS register onto stack." },
  { name: "POPF", cat: "Stack", syntax: "POPF", flags: "All", desc: "Pop top of stack into FLAGS register." },
  { name: "IN", cat: "I/O", syntax: "IN AL|AX, port", flags: "None", desc: "Read from I/O port (00h = DIP switches)." },
  { name: "OUT", cat: "I/O", syntax: "OUT port, AL|AX", flags: "None", desc: "Write to I/O port (01h = LEDs, 02h = 7-Seg)." },
  { name: "ADD", cat: "Arithmetic", syntax: "ADD dst, src", flags: "CF,PF,AF,ZF,SF,OF", desc: "Add src to dst." },
  { name: "ADC", cat: "Arithmetic", syntax: "ADC dst, src", flags: "CF,PF,AF,ZF,SF,OF", desc: "Add src + CF to dst." },
  { name: "SUB", cat: "Arithmetic", syntax: "SUB dst, src", flags: "CF,PF,AF,ZF,SF,OF", desc: "Subtract src from dst." },
  { name: "SBB", cat: "Arithmetic", syntax: "SBB dst, src", flags: "CF,PF,AF,ZF,SF,OF", desc: "Subtract src + CF from dst." },
  { name: "INC", cat: "Arithmetic", syntax: "INC dst", flags: "PF,AF,ZF,SF,OF", desc: "Increment operand by 1 (preserves CF)." },
  { name: "DEC", cat: "Arithmetic", syntax: "DEC dst", flags: "PF,AF,ZF,SF,OF", desc: "Decrement operand by 1 (preserves CF)." },
  { name: "NEG", cat: "Arithmetic", syntax: "NEG dst", flags: "CF,PF,AF,ZF,SF,OF", desc: "Two's complement negation (0 - dst)." },
  { name: "CMP", cat: "Arithmetic", syntax: "CMP op1, op2", flags: "CF,PF,AF,ZF,SF,OF", desc: "Compare op1 - op2 and update flags." },
  { name: "MUL", cat: "Arithmetic", syntax: "MUL src", flags: "CF,OF", desc: "Unsigned multiply: AX = AL*src or DX:AX = AX*src." },
  { name: "IMUL", cat: "Arithmetic", syntax: "IMUL src", flags: "CF,OF", desc: "Signed multiply." },
  { name: "DIV", cat: "Arithmetic", syntax: "DIV src", flags: "Undef", desc: "Unsigned divide: AL=AX/src, AH=rem (8-bit) or AX=DX:AX/src, DX=rem." },
  { name: "IDIV", cat: "Arithmetic", syntax: "IDIV src", flags: "Undef", desc: "Signed divide." },
  { name: "CBW", cat: "Arithmetic", syntax: "CBW", flags: "None", desc: "Sign-extend AL into AX." },
  { name: "CWD", cat: "Arithmetic", syntax: "CWD", flags: "None", desc: "Sign-extend AX into DX:AX." },
  { name: "DAA", cat: "Arithmetic", syntax: "DAA", flags: "CF,PF,AF,ZF,SF", desc: "Decimal adjust AL after packed BCD addition." },
  { name: "AND", cat: "Logic", syntax: "AND dst, src", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise AND dst and src." },
  { name: "OR", cat: "Logic", syntax: "OR dst, src", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise OR dst and src." },
  { name: "XOR", cat: "Logic", syntax: "XOR dst, src", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise XOR dst and src." },
  { name: "NOT", cat: "Logic", syntax: "NOT dst", flags: "None", desc: "Bitwise one's complement." },
  { name: "TEST", cat: "Logic", syntax: "TEST op1, op2", flags: "CF=0,OF=0,PF,ZF,SF", desc: "Bitwise AND for flag testing." },
  { name: "SHL", cat: "Shift", syntax: "SHL dst, count", flags: "CF,OF,PF,ZF,SF", desc: "Logical shift left." },
  { name: "SHR", cat: "Shift", syntax: "SHR dst, count", flags: "CF,OF,PF,ZF,SF", desc: "Logical shift right." },
  { name: "SAR", cat: "Shift", syntax: "SAR dst, count", flags: "CF,OF,PF,ZF,SF", desc: "Arithmetic shift right." },
  { name: "ROL", cat: "Shift", syntax: "ROL dst, count", flags: "CF,OF", desc: "Rotate bits left." },
  { name: "ROR", cat: "Shift", syntax: "ROR dst, count", flags: "CF,OF", desc: "Rotate bits right." },
  { name: "RCL", cat: "Shift", syntax: "RCL dst, count", flags: "CF,OF", desc: "Rotate left through CF." },
  { name: "RCR", cat: "Shift", syntax: "RCR dst, count", flags: "CF,OF", desc: "Rotate right through CF." },
  { name: "JMP", cat: "Branch", syntax: "JMP label", flags: "None", desc: "Unconditional jump." },
  { name: "JE", cat: "Branch", syntax: "JE / JZ label", flags: "None", desc: "Jump if Equal / Zero (ZF = 1)." },
  { name: "JNE", cat: "Branch", syntax: "JNE / JNZ label", flags: "None", desc: "Jump if Not Equal / Not Zero (ZF = 0)." },
  { name: "JG", cat: "Branch", syntax: "JG label", flags: "None", desc: "Signed Jump if Greater." },
  { name: "JL", cat: "Branch", syntax: "JL label", flags: "None", desc: "Signed Jump if Less." },
  { name: "JA", cat: "Branch", syntax: "JA label", flags: "None", desc: "Unsigned Jump if Above." },
  { name: "JB", cat: "Branch", syntax: "JB / JC label", flags: "None", desc: "Unsigned Jump if Below / Carry." },
  { name: "LOOP", cat: "Branch", syntax: "LOOP label", flags: "None", desc: "Decrement CX and jump if CX != 0." },
  { name: "CALL", cat: "Branch", syntax: "CALL proc", flags: "None", desc: "Push return IP and call procedure." },
  { name: "RET", cat: "Branch", syntax: "RET [n]", flags: "None", desc: "Pop return IP from stack." },
  { name: "MOVSB", cat: "String", syntax: "[REP] MOVSB", flags: "None", desc: "Copy byte [DS:SI] -> [ES:DI]." },
  { name: "STOSB", cat: "String", syntax: "[REP] STOSB", flags: "None", desc: "Store AL -> [ES:DI]." },
  { name: "INT", cat: "Interrupt", syntax: "INT 21H", flags: "IF,TF", desc: "Software interrupt (AH=01h input, 02h char, 09h string, 4Ch exit)." },
  { name: "HLT", cat: "Control", syntax: "HLT", flags: "None", desc: "Halt processor execution." },
  { name: "NOP", cat: "Control", syntax: "NOP", flags: "None", desc: "No operation." },
];

const REGISTERS_LIST = [
  "AX", "BX", "CX", "DX",
  "SI", "DI", "SP", "BP",
  "IP", "CS", "DS", "SS", "ES",
];

const ALL_REG_NAMES = new Set([
  "AX", "BX", "CX", "DX", "SI", "DI", "SP", "BP", "IP", "CS", "DS", "SS", "ES",
  "AL", "AH", "BL", "BH", "CL", "CH", "DL", "DH",
]);

const DIRECTIVE_NAMES = new Set([
  "DB", "DW", "DD", "EQU", "ORG", "PROC", "ENDP", "END", "DUP", "OFFSET",
  "PTR", "BYTE", "WORD", "DWORD", "SEGMENT", "ENDS", "ASSUME", "SHORT", "NEAR",
  "FAR", "REP", "REPE", "REPZ", "REPNE", "REPNZ", ".MODEL", ".STACK", ".DATA", ".CODE",
  "SMALL", "TINY", "@DATA",
]);

const INSTR_NAMES = new Set(INSTRUCTION_DOCS.map((d) => d.name).concat([
  "JZ", "JNZ", "JGE", "JNL", "JNLE", "JNGE", "JLE", "JNG", "JNBE", "JAE", "JNB", "JNC",
  "JNAE", "JC", "JBE", "JNA", "JS", "JNS", "JO", "JNO", "JP", "JPE", "JNP", "JPO", "JCXZ",
  "LOOPE", "LOOPZ", "LOOPNE", "LOOPNZ", "SAL", "MOVSW", "STOSW", "LODSB", "LODSW",
  "CMPSB", "CMPSW", "SCASB", "SCASW", "CLC", "STC", "CMC", "CLD", "STD", "CLI", "STI",
  "DAS", "AAA", "AAS", "AAM", "AAD", "PUSHA", "POPA", "LAHF", "SAHF", "LDS", "LES", "XLAT", "XLATB",
]));

const CGA_PALETTE = [
  "#000000", "#0000aa", "#00aa00", "#00aaaa", "#aa0000", "#aa00aa", "#aa5500", "#aaaaaa",
  "#555555", "#5555ff", "#55ff55", "#55ffff", "#ff5555", "#ff55ff", "#ffff55", "#ffffff",
];

const SEG_DIGIT_MAP = {
  "0": 0b0111111, "1": 0b0000110, "2": 0b1011011, "3": 0b1001111,
  "4": 0b1100110, "5": 0b1101101, "6": 0b1111101, "7": 0b0000111,
  "8": 0b1111111, "9": 0b1101111, "A": 0b1110111, "B": 0b1111100,
  "C": 0b0111001, "D": 0b1011110, "E": 0b1111001, "F": 0b1110001,
};

// Classic 01/86 document badge icon matching classic IDE tab style
const ASM_FILE_ICON = `<svg viewBox="0 0 18 18" width="14" height="14" style="flex-shrink:0">
  <path d="M3 2h8l4 4v10H3V2z" fill="#ffffff" stroke="#475569" stroke-width="1.2"/>
  <path d="M11 2v4h4" fill="#dbeafe" stroke="#475569" stroke-width="1"/>
  <rect x="4.5" y="9" width="8.5" height="5.5" rx="1" fill="#0066cc"/>
  <text x="8.7" y="13.2" text-anchor="middle" font-size="4.8" font-weight="700" fill="#ffffff" font-family="monospace">86</text>
</svg>`;

const appState = {
  files: [],
  openTabs: [], // [{ name, content, dirty, saved }]
  activeFile: null,
  cpuState: null,
  analysis: { diagnostics: [], labels: {}, variables: {}, program_preview: [] },
  radix: "hex",
  breakpoints: new Set(),
  watches: ["AX", "BX", "CX", "DX", "SP"],
  runningTimer: null,
  isRunning: false,
  lastConsoleLen: 0,
  acItems: [],
  acSelected: 0,
  findMatches: [],
  findIndex: 0,
};

const $ = (id) => document.getElementById(id);
const editorInput = $("code-input");
const editorPre = $("code-highlight-inner");
const editorGutter = $("editor-gutter");
const lineHighlights = $("line-highlights");
const editorScrollWrap = $("editor-scroll-wrap");

async function api(url, method = "GET", body = null) {
  const opts = { method, headers: {} };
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

    if (ch === "'" || ch === '"') {
      const q = ch;
      let j = i + 1;
      while (j < n && line[j] !== q) j++;
      if (j < n) j++;
      out += `<span class="tok-str">${escHtml(line.slice(i, j))}</span>`;
      i = j;
      continue;
    }

    if (/[A-Za-z0-9_.$?@]/.test(ch)) {
      let j = i;
      while (j < n && /[A-Za-z0-9_.$?@]/.test(line[j])) j++;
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
      isActive ? `<span class="ip-arrow" title="Instruction Pointer">▶</span>` : "",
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
  $("cursor-doc").textContent = doc ? `${doc.syntax}  (${doc.flags}) — ${doc.desc}` : "";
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
// Render CPU State
// =====================================================================
function formatVal(val, bits = 16) {
  const v = val & (bits === 8 ? 0xFF : 0xFFFF);
  if (appState.radix === "hex") return v.toString(16).toUpperCase().padStart(bits === 8 ? 2 : 4, "0") + "H";
  if (appState.radix === "dec") return String(v);
  if (appState.radix === "sgn") {
    const signBit = bits === 8 ? 0x80 : 0x8000;
    const mod = bits === 8 ? 256 : 65536;
    return String(v & signBit ? v - mod : v);
  }
  return v.toString(2).padStart(bits, "0");
}

function renderRegisters(state) {
  const grid = $("registers-grid");
  const changed = new Set(state.changed_registers || []);
  const regs = state.registers;

  grid.innerHTML = REGISTERS_LIST.map((r) => {
    const val = regs[r] ?? 0;
    const isChanged = changed.has(r);
    const hasSplit = ["AX", "BX", "CX", "DX"].includes(r);
    const hi = (val >> 8) & 0xFF;
    const lo = val & 0xFF;
    const subLeft = hasSplit
      ? `${r[0]}H:${hi.toString(16).toUpperCase().padStart(2, "0")}  ${r[0]}L:${lo.toString(16).toUpperCase().padStart(2, "0")}`
      : `DEC ${val}`;
    const subRight = hasSplit ? `DEC ${val}` : "";

    return `
      <div class="reg-card${isChanged ? " changed" : ""}" data-reg="${r}" title="Double-click to edit ${r}">
        <div class="reg-top">
          <span class="reg-name">${r}</span>
          <span class="reg-val">${formatVal(val, 16)}</span>
        </div>
        <div class="reg-sub"><span>${subLeft}</span><span>${subRight}</span></div>
      </div>
    `;
  }).join("");
}

function renderFlags(state) {
  const strip = $("flags-strip");
  const changed = new Set(state.changed_flags || []);
  const order = ["CF", "PF", "AF", "ZF", "SF", "TF", "IF", "DF", "OF"];
  $("flags-word-hex").textContent = state.flags_word.toString(16).toUpperCase().padStart(4, "0") + "H";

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

function renderALU(state) {
  const box = $("alu-visualizer");
  const alu = state.last_alu;
  if (!alu) {
    box.innerHTML = `<div class="alu-empty">No ALU operation executed yet.</div>`;
    return;
  }
  const bits = alu.width || 16;
  const fmtBin = (n) => n.toString(2).padStart(bits, "0").replace(/(.{4})/g, "$1 ").trim();
  const fmtHex = (n) => n.toString(16).toUpperCase().padStart(bits === 8 ? 2 : 4, "0") + "H";

  box.innerHTML = `
    <div class="alu-row"><strong>${alu.op} (${bits}-bit)</strong><span>${escHtml(alu.notes || "")}</span></div>
    <div class="alu-row"><span>A: ${fmtHex(alu.a)}</span><span class="alu-bits">${fmtBin(alu.a)}</span></div>
    ${alu.b !== null ? `<div class="alu-row"><span>B: ${fmtHex(alu.b)}</span><span class="alu-bits">${fmtBin(alu.b)}</span></div>` : ""}
    <div class="alu-row" style="border-top:1px solid var(--border-soft);padding-top:3px;margin-top:3px;">
      <span style="color:var(--green);font-weight:700">R: ${fmtHex(alu.result)} (${alu.result})</span>
      <span class="alu-bits" style="color:var(--green)">${fmtBin(alu.result)}</span>
    </div>
  `;
}

function renderDatapath(state) {
  const active = new Set(state.last_datapath || ["CU"]);
  ["CU", "IP", "REG", "ALU", "FLAGS", "IO", "MEM", "STACK"].forEach((id) => {
    const node = $("node-" + id);
    if (node) node.classList.toggle("active", active.has(id));
  });
  $("dp-bus-top").classList.toggle("active", active.has("REG") || active.has("IP"));
  $("dp-bus-mid").classList.toggle("active", active.has("ALU") || active.has("IO"));
  $("dp-bus-bot").classList.toggle("active", active.has("MEM") || active.has("STACK"));
}

function renderMemoryAndStack(state) {
  const grid = $("memory-grid");
  const base = state.memory_base || 0;
  const bytes = state.memory_bytes || [];
  const written = new Set(state.recent_mem_writes || []);

  const rows = [];
  for (let r = 0; r < bytes.length; r += 16) {
    const addr = (base + r) & 0xFFFFF;
    const slice = bytes.slice(r, r + 16);
    const hexHtml = slice.map((b, i) => {
      const phys = (addr + i) & 0xFFFFF;
      const cls = ["mem-byte"];
      if (written.has(phys)) cls.push("written");
      else if (b !== 0) cls.push("nonzero");
      return `<span class="${cls.join(" ")}" data-addr="${phys}" title="Click to edit ${phys.toString(16).toUpperCase()}H">${b.toString(16).toUpperCase().padStart(2, "0")}</span>`;
    }).join("");
    const asc = slice.map((b) => (b >= 32 && b <= 126 ? escHtml(String.fromCharCode(b)) : ".")).join("");
    rows.push(`<div class="mem-row"><span class="mem-addr">${addr.toString(16).toUpperCase().padStart(5, "0")}</span><span class="mem-bytes">${hexHtml}</span><span class="mem-ascii">${asc}</span></div>`);
  }
  grid.innerHTML = rows.join("");

  $("stack-tower").innerHTML = (state.stack || []).map((item) => `
    <div class="stack-row${item.is_sp ? " is-sp" : ""}">
      <span>SS:${item.offset} ${item.is_sp ? "← SP" : ""}${item.is_bp ? " [BP]" : ""}</span>
      <span>${item.value_hex}H (${item.value_dec})</span>
    </div>
  `).join("");
}

function build7SegSvg(charHex) {
  const mask = SEG_DIGIT_MAP[charHex.toUpperCase()] || 0;
  const segs = [
    { bit: 0, x: 12, y: 4, w: 26, h: 5 },
    { bit: 1, x: 39, y: 10, w: 5, h: 24 },
    { bit: 2, x: 39, y: 40, w: 5, h: 24 },
    { bit: 3, x: 12, y: 65, w: 26, h: 5 },
    { bit: 4, x: 6, y: 40, w: 5, h: 24 },
    { bit: 5, x: 6, y: 10, w: 5, h: 24 },
    { bit: 6, x: 12, y: 34.5, w: 26, h: 5 },
  ];
  const rects = segs.map((s) => {
    const on = (mask >> s.bit) & 1;
    const fill = on ? "#38bdf8" : "#1e293b";
    return `<rect x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" rx="2.5" fill="${fill}"/>`;
  }).join("");
  return `<svg width="50" height="74" viewBox="0 0 50 74">${rects}</svg>`;
}

function renderVirtualIO(state) {
  const ports = state.ports || { switches: 0, leds: 0, seven_seg: 0 };

  $("led-hex-val").textContent = ports.leds.toString(16).toUpperCase().padStart(2, "0") + "H";
  let ledHtml = "";
  for (let b = 7; b >= 0; b--) {
    const on = (ports.leds >> b) & 1;
    ledHtml += `<div class="led-cell"><div class="led-bulb${on ? " on" : ""}"></div><span>D${b}</span></div>`;
  }
  $("led-bank").innerHTML = ledHtml;

  const segHex = ports.seven_seg.toString(16).toUpperCase().padStart(2, "0");
  $("seg-hex-val").textContent = segHex + "H";
  $("seven-seg-wrap").innerHTML = build7SegSvg(segHex[0]) + build7SegSvg(segHex[1]);

  $("dip-hex-val").textContent = ports.switches.toString(16).toUpperCase().padStart(2, "0") + "H";
  let dipHtml = "";
  for (let b = 7; b >= 0; b--) {
    const on = (ports.switches >> b) & 1;
    dipHtml += `
      <div class="dip-cell">
        <div class="dip-switch${on ? " on" : ""}" data-bit="${b}">
          <div class="dip-knob"></div>
        </div>
        <span>D${b}</span>
      </div>`;
  }
  $("dip-bank").innerHTML = dipHtml;

  const cells = state.vga_cells || [];
  $("vga-screen").innerHTML = cells.map(([ch, attr]) => {
    const fg = CGA_PALETTE[attr & 0x0F] || "#aaaaaa";
    const bg = CGA_PALETTE[(attr >> 4) & 0x07] || "#0f172a";
    const displayChar = ch >= 32 && ch <= 126 ? escHtml(String.fromCharCode(ch)) : "&nbsp;";
    return `<span class="vga-cell" style="color:${fg};background:${bg}">${displayChar}</span>`;
  }).join("");
}

function renderBottomPanels(state) {
  $("trace-list").innerHTML = (state.trace || []).slice().reverse().map((t) => `
    <div class="trace-row" data-step="${t.step}">
      <span>#${t.step}</span>
      <span>${t.ip.toString(16).toUpperCase().padStart(4, "0")}</span>
      <span>L${t.line_number}</span>
      <span>${escHtml(t.summary)}</span>
      <span style="color:var(--accent)">${t.changed_registers.join(",") || "-"}${t.changed_flags.length ? " | " + t.changed_flags.join(",") : ""}</span>
      <span>${t.cycles}</span>
    </div>
  `).join("");

  const maxStep = state.history_len + state.redo_len;
  const slider = $("tl-slider");
  slider.max = maxStep;
  slider.value = state.history_len;
  $("tl-label").textContent = `Step ${state.history_len} / ${maxStep}`;
  const lastFrame = state.trace && state.trace.length ? state.trace[state.trace.length - 1] : null;
  $("tl-detail").innerHTML = lastFrame
    ? `Step #${lastFrame.step} (Line ${lastFrame.line_number}): <strong>${escHtml(lastFrame.summary)}</strong> | Bytes: ${lastFrame.opcode_hex} | Cycles: ${lastFrame.cycles}`
    : "No execution history recorded yet.";

  const prof = state.profiler || {};
  const totalExec = Object.values(prof).reduce((a, b) => a + b, 0) || 1;
  $("profiler-summary").innerHTML = `<div class="insp-title">SUMMARY (${state.executed_count} instr / ${state.cycle_count} cycles)</div>` +
    (Object.keys(prof).length
      ? Object.entries(prof).map(([cat, cnt]) => {
          const pct = Math.round((cnt / totalExec) * 100);
          return `<div class="prof-bar-row"><div style="display:flex;justify-content:space-between"><span>${cat}</span><span>${cnt} (${pct}%)</span></div><div class="prof-bar-track"><div class="prof-bar-fill" style="width:${pct}%"></div></div></div>`;
        }).join("")
      : `<div class="alu-empty">Run code to view instruction breakdown.</div>`);

  $("opcode-tbody").innerHTML = (state.program_table || []).map((p) => `
    <tr class="${p.index === state.current_ip ? "active-row" : ""}">
      <td>${p.index}</td>
      <td>${p.address}H</td>
      <td>${p.line_number}</td>
      <td>${p.opcode_hex}</td>
      <td>${escHtml(p.original)}</td>
      <td>${p.category}</td>
      <td>${p.cycles}</td>
    </tr>
  `).join("");

  $("watch-list").innerHTML = (state.watches || []).map((w, idx) => `
    <div class="watch-row">
      <span>${escHtml(w.expr)}</span>
      <span style="color:${w.error ? "var(--red)" : "var(--accent-dark)"}">${w.error ? "ERR" : `${w.hex} (${w.dec})`}</span>
      <button class="watch-del" data-idx="${idx}">✕</button>
    </div>
  `).join("");

  $("callstack-list").innerHTML = (state.call_stack || ["<ENTRY>"]).slice().reverse().map((c, i) => `
    <li class="symbol-row"><span>${escHtml(c)}</span><span class="sym-kind">#${i}</span></li>
  `).join("");

  $("breakpoint-list").innerHTML = (state.breakpoints || []).length
    ? state.breakpoints.map((bp) => `<li class="symbol-row" data-bp="${bp}"><span>Line ${bp}</span><span class="sym-kind" style="color:var(--red)">BP</span></li>`).join("")
    : `<li class="symbol-row"><span style="color:var(--text-muted)">None</span></li>`;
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

  $("status-cycles").textContent = `Cycles: ${state.cycle_count}`;
  $("status-steps").textContent = `Step: ${state.history_len} / ${state.history_len + state.redo_len}`;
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
    $("io-wait-label").textContent = wait.mode === "line" ? "INT 21h AH=0Ah input:" : "INT 21h AH=01h char:";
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
  renderALU(state);
  renderDatapath(state);
  renderMemoryAndStack(state);
  renderVirtualIO(state);
  renderBottomPanels(state);
  renderStatusBar(state);
  renderEditorOverlay();
}

// =====================================================================
// Live Diagnostics
// =====================================================================
let analyzeTimer = null;
function scheduleAnalyze() {
  clearTimeout(analyzeTimer);
  analyzeTimer = setTimeout(runAnalyze, 200);
}

async function runAnalyze() {
  try {
    const res = await api("/api/analyze", "POST", { code: editorInput.value });
    appState.analysis = res;
    renderDiagnostics(res.diagnostics || []);
    renderSymbols(res.labels || {}, res.variables || {}, res.equ_table || {});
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
    box.innerHTML = `<div style="color:var(--green);padding:6px;">No errors.</div>`;
    return;
  }
  box.innerHTML = diags.map((d) => `
    <div class="problem-row" data-line="${d.line}">
      <span><strong>[${d.severity.toUpperCase()}]</strong> ${escHtml(d.message)}</span>
      <span style="color:var(--text-muted)">Line ${d.line}</span>
    </div>
  `).join("");
}

function renderSymbols(labels, variables, equs) {
  const rows = [];
  Object.entries(labels).forEach(([k, v]) => rows.push(`<li class="symbol-row" data-sym="${k}"><span>${k}:</span><span class="sym-kind">LBL @${v}</span></li>`));
  Object.entries(variables).forEach(([k, v]) => rows.push(`<li class="symbol-row" data-sym="${k}"><span>${k}</span><span class="sym-kind">${v.offset.toString(16).toUpperCase()}h</span></li>`));
  Object.entries(equs).forEach(([k, v]) => rows.push(`<li class="symbol-row" data-sym="${k}"><span>${k}</span><span class="sym-kind">EQU ${v}</span></li>`));
  $("symbol-list").innerHTML = rows.length ? rows.join("") : `<li class="symbol-row"><span style="color:var(--text-muted)">No symbols</span></li>`;
}

// =====================================================================
// Execution Controls
// =====================================================================
async function assembleAndLoad(quiet = false) {
  stopAnimatedRun();
  appState.lastConsoleLen = 0;
  const state = await api("/api/load", "POST", { code: editorInput.value });
  await api("/api/breakpoints", "POST", { breakpoints: Array.from(appState.breakpoints) });
  await api("/api/watches", "POST", { watches: appState.watches });
  applyState(state);
  if (!quiet) logTerminal(`Assembled (${state.total_instructions} instructions).`, "sys");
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
  appState.lastConsoleLen = 0;
  applyState(await api("/api/load", "POST", { code: editorInput.value }));
  logTerminal("CPU reset.", "sys");
}

function stopAnimatedRun() {
  appState.isRunning = false;
  if (appState.runningTimer) {
    clearTimeout(appState.runningTimer);
    appState.runningTimer = null;
  }
  $("btn-pause").disabled = true;
  if (appState.cpuState) renderStatusBar(appState.cpuState);
}

async function runProgram() {
  if (appState.isRunning) return;
  if (!appState.cpuState || appState.cpuState.halted || appState.cpuState.total_instructions === 0) {
    await assembleAndLoad(true);
  }
  const speedMs = parseInt($("run-speed").value, 10) || 0;
  const maxSteps = parseInt($("max-steps-input").value, 10) || 10000;

  if (speedMs === 0) {
    const state = await api("/api/run", "POST", { max_steps: maxSteps });
    applyState(state);
    logTerminal(`Finished (${state.paused_reason}, ${state.executed_count} instr, ${state.cycle_count} cycles).`, "sys");
    return;
  }

  appState.isRunning = true;
  $("btn-pause").disabled = false;
  let steps = 0;

  const tick = async () => {
    if (!appState.isRunning) return;
    if (steps >= maxSteps) {
      stopAnimatedRun();
      logTerminal(`Stopped at cycle guard (${maxSteps}).`, "err");
      return;
    }
    const nextLine = appState.cpuState?.active_line;
    if (steps > 0 && nextLine && appState.breakpoints.has(nextLine)) {
      stopAnimatedRun();
      logTerminal(`Breakpoint at line ${nextLine}.`, "sys");
      return;
    }
    try {
      const state = await api("/api/step", "POST", {});
      steps++;
      applyState(state);
      if (state.halted || state.waiting_for_input || state.last_error || state.paused_reason === "BREAKPOINT") {
        stopAnimatedRun();
        if (state.halted) logTerminal(`Halted (${state.executed_count} instr, ${state.cycle_count} cycles).`, "sys");
        return;
      }
      appState.runningTimer = setTimeout(tick, speedMs);
    } catch (err) {
      stopAnimatedRun();
      logTerminal("Error: " + err.message, "err");
    }
  };
  tick();
}

// =====================================================================
// Workspace Files & Tabs
// =====================================================================
async function refreshFiles(initBlankIfEmpty = false) {
  const data = await api("/api/files");
  appState.files = data.files || [];
  renderFileList();

  if (initBlankIfEmpty && !appState.activeFile) {
    if (appState.files.length > 0) {
      await openWorkspaceFile(appState.files[0].name);
    } else {
      appState.openTabs = [{ name: "program.asm", content: "", dirty: false, saved: false }];
      switchToTab("program.asm");
    }
  }
}

function renderFileList() {
  $("file-list").innerHTML = appState.files.length
    ? appState.files.map((f) => `
      <li class="file-row${appState.activeFile === f.name ? " active" : ""}" data-file="${escHtml(f.name)}">
        <span class="file-name">${ASM_FILE_ICON} ${escHtml(f.name)}</span>
        <span class="file-row-actions">
          <button data-rename="${escHtml(f.name)}" title="Rename">✎</button>
          <button data-delete="${escHtml(f.name)}" title="Delete">✕</button>
        </span>
      </li>
    `).join("")
    : `<li class="symbol-row"><span style="color:var(--text-muted)">No saved files yet</span></li>`;
}

function renderTabs() {
  $("editor-tabs").innerHTML = appState.openTabs.map((t) => `
    <div class="ed-tab${t.name === appState.activeFile ? " active" : ""}" data-tab="${escHtml(t.name)}">
      ${ASM_FILE_ICON}
      <span>${escHtml(t.name)}${t.dirty ? " *" : ""}</span>
      <button class="ed-tab-close" data-close="${escHtml(t.name)}">×</button>
    </div>
  `).join("");
  $("crumb-path").textContent = appState.activeFile || "program.asm";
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
  let targetName = appState.activeFile || "program.asm";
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

function renderReference(filter = "") {
  const q = filter.trim().toUpperCase();
  const items = INSTRUCTION_DOCS.filter((d) => !q || d.name.includes(q) || d.desc.toUpperCase().includes(q) || d.cat.toUpperCase().includes(q));
  $("ref-list").innerHTML = items.map((d) => `
    <div class="ref-card" data-insert="${d.syntax}" title="Click to insert at cursor">
      <div class="ref-head"><span>${d.name}</span><span style="font-size:10px;color:var(--text-muted)">${d.cat}</span></div>
      <div style="font-family:var(--font-mono);font-size:11px;color:var(--accent);margin-top:2px">${d.syntax}</div>
      <div class="ref-desc">${d.desc} (${d.flags})</div>
    </div>
  `).join("");
}

// =====================================================================
// Autocomplete, Formatting & Quick Access
// =====================================================================
function triggerAutocomplete(force = false) {
  const pos = editorInput.selectionStart;
  const before = editorInput.value.slice(0, pos);
  const match = before.match(/([A-Za-z_.$?@][A-Za-z0-9_.$?@]*)$/);
  const prefix = match ? match[1].toUpperCase() : "";
  if (!force && prefix.length < 2) {
    $("autocomplete-popup").classList.add("hidden");
    return;
  }

  const candidates = [];
  INSTRUCTION_DOCS.forEach((d) => candidates.push({ label: d.name, kind: d.cat, insert: d.name + " " }));
  ALL_REG_NAMES.forEach((r) => candidates.push({ label: r, kind: "Reg", insert: r }));
  Object.keys(appState.analysis.labels || {}).forEach((l) => candidates.push({ label: l, kind: "Label", insert: l }));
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
  const match = before.match(/([A-Za-z_.$?@][A-Za-z0-9_.$?@]*)$/);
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
    if (trimmed.startsWith(";") || trimmed.startsWith(".") || /^[A-Z0-9_.$?@]+:\s*$/i.test(trimmed) || /\b(PROC|ENDP|END|ENDS|SEGMENT)\b/i.test(trimmed)) {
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

function openCommandPalette() {
  const modal = $("command-palette");
  modal.classList.remove("hidden");
  const inp = $("palette-input");
  inp.value = "";
  renderPalette("");
  inp.focus();
}

function getPaletteCommands() {
  const cmds = [
    { label: "Assemble & Load", kbd: "Ctrl+Enter", fn: () => assembleAndLoad() },
    { label: "Run Program", kbd: "F5", fn: () => runProgram() },
    { label: "Step Over", kbd: "F10", fn: () => stepForward() },
    { label: "Step Back", kbd: "Shift+F10", fn: () => stepBack() },
    { label: "Reset CPU", kbd: "Shift+F5", fn: () => resetCPU() },
    { label: "Save File", kbd: "Ctrl+S", fn: () => saveActiveFile() },
    { label: "New Assembly File", kbd: "Ctrl+N", fn: () => handleAction("new-file") },
    { label: "Format Code", kbd: "", fn: () => formatAssembly() },
    { label: "Show Hardware I/O", kbd: "", fn: () => document.querySelector('[data-insp="io"]').click() },
    { label: "Show Memory & Stack", kbd: "", fn: () => document.querySelector('[data-insp="memory"]').click() },
  ];
  appState.files.forEach((f) => cmds.push({ label: `Open: ${f.name}`, kbd: "ASM", fn: () => openWorkspaceFile(f.name) }));
  return cmds;
}

function renderPalette(query) {
  const q = query.toLowerCase();
  const list = getPaletteCommands().filter((c) => c.label.toLowerCase().includes(q));
  const ul = $("palette-list");
  ul.innerHTML = list.map((c, i) => `<li class="palette-item${i === 0 ? " active" : ""}" data-pidx="${i}"><span>${escHtml(c.label)}</span><kbd>${c.kbd}</kbd></li>`).join("");
  ul._filtered = list;
}

async function handleAction(action) {
  if (action === "new-file") {
    const name = prompt("New assembly file name (e.g. lab1.asm):");
    if (!name) return;
    const saved = await api("/api/files/save", "POST", { name, content: "" });
    await refreshFiles();
    await openWorkspaceFile(saved.name);
  } else if (action === "save-file") {
    await saveActiveFile();
  } else if (action === "import-file") {
    $("hidden-file-input").click();
  } else if (action === "export-file") {
    const blob = new Blob([editorInput.value], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = appState.activeFile || "program.asm";
    a.click();
  } else if (action === "export-report") {
    const report = JSON.stringify({ file: appState.activeFile, state: appState.cpuState }, null, 2);
    const blob = new Blob([report], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "8086_trace_report.json";
    a.click();
  } else if (action === "find") {
    $("find-widget").classList.remove("hidden");
    $("find-input").focus();
  } else if (action === "toggle-comment") {
    toggleLineComment();
  } else if (action === "format-code") {
    formatAssembly();
  } else if (action === "clear-breakpoints") {
    appState.breakpoints.clear();
    await api("/api/breakpoints", "POST", { breakpoints: [] });
    renderEditorOverlay();
  } else if (action === "assemble-load") {
    await assembleAndLoad();
  } else if (action === "run-program") {
    await runProgram();
  } else if (action === "step-forward") {
    await stepForward();
  } else if (action === "step-back") {
    await stepBack();
  } else if (action === "pause-program") {
    stopAnimatedRun();
  } else if (action === "reset-cpu") {
    await resetCPU();
  } else if (action === "command-palette") {
    openCommandPalette();
  } else if (action === "toggle-sidebar") {
    $("sidebar").classList.toggle("collapsed");
  } else if (action === "toggle-bottom") {
    $("bottom-panel").classList.toggle("collapsed");
  } else if (action === "toggle-inspector") {
    $("inspector-panel").classList.toggle("collapsed");
  } else if (action === "open-reference") {
    switchSidebarView("reference");
  } else if (action === "show-shortcuts") {
    $("help-modal").classList.remove("hidden");
  }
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
      target.style.width = Math.max(170, Math.min(540, w)) + "px";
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
  document.querySelectorAll(".menu-item .menu-btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const parent = btn.parentElement;
      const wasOpen = parent.classList.contains("open");
      document.querySelectorAll(".menu-item").forEach((m) => m.classList.remove("open"));
      if (!wasOpen) parent.classList.add("open");
    });
  });
  document.querySelectorAll(".menu-dropdown button").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".menu-item").forEach((m) => m.classList.remove("open"));
      handleAction(btn.dataset.action);
    });
  });
  window.addEventListener("click", () => {
    document.querySelectorAll(".menu-item").forEach((m) => m.classList.remove("open"));
  });

  // Classic Toolbar Buttons
  $("tb-new").addEventListener("click", () => handleAction("new-file"));
  $("tb-open").addEventListener("click", () => handleAction("import-file"));
  $("tb-find").addEventListener("click", () => handleAction("find"));
  $("btn-save").addEventListener("click", () => saveActiveFile());
  $("btn-assemble").addEventListener("click", () => assembleAndLoad());
  $("btn-run").addEventListener("click", () => runProgram());
  $("btn-step").addEventListener("click", () => stepForward());
  $("btn-back").addEventListener("click", () => stepBack());
  $("btn-pause").addEventListener("click", () => stopAnimatedRun());
  $("btn-reset").addEventListener("click", () => resetCPU());
  $("btn-format").addEventListener("click", () => formatAssembly());
  $("quick-access-input").addEventListener("click", openCommandPalette);

  document.querySelectorAll(".act-btn").forEach((b) => {
    b.addEventListener("click", () => switchSidebarView(b.dataset.view));
  });
  $("btn-new-file").addEventListener("click", () => handleAction("new-file"));
  $("btn-refresh-files").addEventListener("click", () => refreshFiles());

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
          appState.openTabs = [{ name: "program.asm", content: "", dirty: false, saved: false }];
          switchToTab("program.asm");
        }
      } else renderTabs();
      return;
    }
    const tab = e.target.closest("[data-tab]");
    if (tab) switchToTab(tab.dataset.tab);
  });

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
    const cur = appState.cpuState?.registers[reg] ?? 0;
    const val = prompt(`Set ${reg} (e.g. 1A2BH, 42, 1010B):`, cur.toString(16).toUpperCase() + "H");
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
      const a = btn.dataset.addr === "SP" ? (appState.cpuState?.registers.SP ?? 0xFFFE) : parseInt(btn.dataset.addr, 16);
      $("mem-addr-input").value = a.toString(16).toUpperCase().padStart(4, "0");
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

  $("dip-bank").addEventListener("click", async (e) => {
    const sw = e.target.closest("[data-bit]");
    if (!sw) return;
    const bit = parseInt(sw.dataset.bit, 10);
    const cur = appState.cpuState?.ports?.switches || 0;
    applyState(await api("/api/ports/switches", "POST", { value: cur ^ (1 << bit) }));
  });

  const sendStdin = async () => {
    const inp = $("io-stdin-input");
    const mode = appState.cpuState?.waiting_for_input?.mode || "char";
    let val = inp.value;
    if (mode === "line") val += "\n";
    if (!val) val = "A";
    inp.value = "";
    applyState(await api("/api/input", "POST", { text: val }));
  };
  $("io-stdin-send").addEventListener("click", sendStdin);
  $("io-stdin-input").addEventListener("keydown", (e) => { if (e.key === "Enter") sendStdin(); });

  $("terminal-cmd").addEventListener("keydown", async (e) => {
    if (e.key !== "Enter") return;
    const cmd = e.target.value.trim();
    e.target.value = "";
    if (!cmd) return;
    if (cmd.toLowerCase() === "clear") { $("terminal-output").innerHTML = ""; return; }
    logTerminal("8086> " + cmd, "cmd");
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

  $("trace-list").addEventListener("click", async (e) => {
    const row = e.target.closest("[data-step]");
    if (!row) return;
    stopAnimatedRun();
    applyState(await api("/api/goto_step", "POST", { step: parseInt(row.dataset.step, 10) }));
  });
  $("tl-slider").addEventListener("input", async (e) => {
    stopAnimatedRun();
    applyState(await api("/api/goto_step", "POST", { step: parseInt(e.target.value, 10) }));
  });
  $("tl-start").addEventListener("click", async () => applyState(await api("/api/goto_step", "POST", { step: 0 })));
  $("tl-prev").addEventListener("click", () => stepBack());
  $("tl-next").addEventListener("click", () => stepForward());
  $("tl-end").addEventListener("click", async () => {
    const maxS = (appState.cpuState?.history_len || 0) + (appState.cpuState?.redo_len || 0);
    applyState(await api("/api/goto_step", "POST", { step: maxS }));
  });

  $("btn-add-watch").addEventListener("click", async () => {
    const expr = prompt("Watch expression (e.g. AX, AL, [0200H]):");
    if (!expr) return;
    appState.watches.push(expr.trim());
    applyState(await api("/api/watches", "POST", { watches: appState.watches }));
  });
  $("watch-list").addEventListener("click", async (e) => {
    const del = e.target.closest("[data-idx]");
    if (!del) return;
    appState.watches.splice(parseInt(del.dataset.idx, 10), 1);
    applyState(await api("/api/watches", "POST", { watches: appState.watches }));
  });
  $("btn-clear-bp").addEventListener("click", () => handleAction("clear-breakpoints"));

  $("sidebar-search-input").addEventListener("input", (e) => {
    const q = e.target.value.trim().toLowerCase();
    const box = $("sidebar-search-results");
    if (!q) { box.innerHTML = ""; return; }
    const hits = [];
    editorInput.value.split("\n").forEach((line, i) => {
      if (line.toLowerCase().includes(q)) hits.push({ line: i + 1, text: line.trim() });
    });
    box.innerHTML = hits.slice(0, 40).map((h) => `<div class="search-hit" data-hit="${h.line}"><strong>L${h.line}:</strong> ${escHtml(h.text)}</div>`).join("") || `<div style="color:var(--text-muted)">No matches</div>`;
  });
  $("sidebar-search-results").addEventListener("click", (e) => {
    const hit = e.target.closest("[data-hit]");
    if (hit) scrollToLine(parseInt(hit.dataset.hit, 10));
  });

  $("ref-search").addEventListener("input", (e) => renderReference(e.target.value));
  $("ref-list").addEventListener("click", (e) => {
    const card = e.target.closest("[data-insert]");
    if (!card) return;
    const pos = editorInput.selectionStart;
    const snip = card.dataset.insert + "\n";
    editorInput.value = editorInput.value.slice(0, pos) + snip + editorInput.value.slice(pos);
    onEditorTextChanged();
  });

  $("font-size-slider").addEventListener("input", (e) => {
    const px = e.target.value;
    $("font-size-val").textContent = px;
    document.documentElement.style.setProperty("--editor-font-size", px + "px");
    document.documentElement.style.setProperty("--editor-line-height", Math.round(px * 1.55) + "px");
    renderEditorOverlay();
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

  $("command-palette").addEventListener("click", (e) => {
    if (e.target === $("command-palette")) $("command-palette").classList.add("hidden");
  });
  $("palette-input").addEventListener("input", (e) => renderPalette(e.target.value));
  $("palette-input").addEventListener("keydown", (e) => {
    if (e.key === "Escape") $("command-palette").classList.add("hidden");
    if (e.key === "Enter") {
      const list = $("palette-list")._filtered || [];
      if (list[0]) {
        $("command-palette").classList.add("hidden");
        list[0].fn();
      }
    }
  });
  $("palette-list").addEventListener("click", (e) => {
    const item = e.target.closest("[data-pidx]");
    if (!item) return;
    const list = $("palette-list")._filtered || [];
    const cmd = list[parseInt(item.dataset.pidx, 10)];
    $("command-palette").classList.add("hidden");
    if (cmd) cmd.fn();
  });

  $("help-close").addEventListener("click", () => $("help-modal").classList.add("hidden"));
  $("help-modal").addEventListener("click", (e) => {
    if (e.target === $("help-modal")) $("help-modal").classList.add("hidden");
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

  $("breakpoint-list").addEventListener("click", (e) => {
    const row = e.target.closest("[data-bp]");
    if (row) scrollToLine(parseInt(row.dataset.bp, 10));
  });

  window.addEventListener("resize", renderEditorOverlay);

  window.addEventListener("keydown", (e) => {
    if (e.key === "F5" && e.shiftKey) { e.preventDefault(); resetCPU(); }
    else if (e.key === "F5") { e.preventDefault(); runProgram(); }
    else if (e.key === "F10" && e.shiftKey) { e.preventDefault(); stepBack(); }
    else if (e.key === "F10") { e.preventDefault(); stepForward(); }
    else if (e.ctrlKey && e.shiftKey && e.key.toUpperCase() === "P") { e.preventDefault(); openCommandPalette(); }
    else if (e.ctrlKey && e.key.toLowerCase() === "s") { e.preventDefault(); saveActiveFile(); }
    else if (e.ctrlKey && e.key.toLowerCase() === "n") { e.preventDefault(); handleAction("new-file"); }
    else if (e.ctrlKey && e.key.toLowerCase() === "f") { e.preventDefault(); handleAction("find"); }
    else if (e.ctrlKey && e.key === "/") { e.preventDefault(); toggleLineComment(); }
    else if (e.ctrlKey && e.key === "Enter") { e.preventDefault(); assembleAndLoad(); }
    else if (e.ctrlKey && e.key.toLowerCase() === "b") { e.preventDefault(); handleAction("toggle-sidebar"); }
    else if (e.ctrlKey && e.key.toLowerCase() === "j") { e.preventDefault(); handleAction("toggle-bottom"); }
    else if (e.key === "Escape") {
      $("find-widget").classList.add("hidden");
      $("command-palette").classList.add("hidden");
      $("autocomplete-popup").classList.add("hidden");
    }
  });
}

async function boot() {
  initResizers();
  bindEvents();
  renderReference();

  await refreshFiles(true);
  applyState(await api("/api/state"));
}

boot().catch((err) => {
  console.error(err);
  logTerminal("Startup error: " + err.message, "err");
});
