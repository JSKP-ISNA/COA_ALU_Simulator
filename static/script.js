const runBtn = document.getElementById("runBtn");
const inA = document.getElementById("inA");
const inB = document.getElementById("inB");
const selectOp = document.getElementById("op");

const opName = document.getElementById("opName");
const resultDec = document.getElementById("resultDec");
const resultBin = document.getElementById("resultBin");
const flagZero = document.getElementById("flagZero");
const flagCarry = document.getElementById("flagCarry");
const flagOv = document.getElementById("flagOv");
const A_bin = document.getElementById("A_bin");
const B_bin = document.getElementById("B_bin");
const verilogArea = document.getElementById("verilogArea");

const OP_STR = {
  "0":"ADD","1":"SUB","2":"AND","3":"OR","4":"XOR","5":"SHL","6":"SHR","7":"SLT"
};

async function loadDefaultVerilog() {
  // we will request a run with default inputs to also fetch verilog sources
  try {
    const resp = await fetch("/run", {
      method: "POST",
      body: new FormData(document.createElement("form")) // empty (defaults)
    });
    const data = await resp.json();
    if (data.verilog_sources) {
      // display both files concatenated
      const s = Object.entries(data.verilog_sources).map(([k,v])=>`// ===== ${k} =====\n${v}`).join("\n\n");
      verilogArea.textContent = s;
    } else {
      verilogArea.textContent = "// verilog source not available";
    }
  } catch (e) {
    verilogArea.textContent = "// unable to load verilog sources (backend unreachable)";
  }
}

async function runSim() {
  runBtn.disabled = true;
  runBtn.textContent = "Running...";

  const form = new FormData();
  form.append("a", inA.value);
  form.append("b", inB.value);
  form.append("op", selectOp.value);

  try {
    const res = await fetch("/run", { method: "POST", body: form });
    const data = await res.json();

    if (data.error) {
      opName.textContent = "Error";
      resultDec.textContent = "—";
      resultBin.textContent = "—";
      verilogArea.textContent = `// ERROR:\n${data.error}`;
      flagZero.textContent = flagCarry.textContent = flagOv.textContent = "—";
    } else {
      const r = data.result;
      opName.textContent = r.opcode;
      resultDec.textContent = `${r.result_dec} (unsigned:${r.result_unsigned_dec})`;
      resultBin.textContent = r.result_bin;
      flagZero.textContent = r.zero;
      flagCarry.textContent = r.carry;
      flagOv.textContent = r.overflow;
      A_bin.textContent = r.A_bin;
      B_bin.textContent = r.B_bin;

      // show verilog sources returned
      if (data.verilog_sources) {
        const s = Object.entries(data.verilog_sources).map(([k,v])=>`// ===== ${k} =====\n${v}`).join("\n\n");
        verilogArea.textContent = s;
      }
      // pulse visual effect
      runBtn.textContent = "Done ✓";
      setTimeout(()=> runBtn.textContent = "Run (Simulate)", 900);
    }
  } catch (err) {
    opName.textContent = "Network error";
    verilogArea.textContent = `// ${err}`;
  } finally {
    runBtn.disabled = false;
  }
}

runBtn.addEventListener("click", runSim);

// load verilog preview once
loadDefaultVerilog();
