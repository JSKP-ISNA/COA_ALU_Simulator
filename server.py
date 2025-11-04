from flask import Flask, render_template, request, jsonify, send_from_directory
import os

app = Flask(__name__, static_folder="static", template_folder="templates")

# --- Simple Python ALU simulator (8-bit for safe web display) ---
def alu_simulate(a: int, b: int, opcode: str):
    """Simulate ALU operation. opcode: 'ADD','SUB','AND','OR','XOR','SHL','SHR','SLT'"""
    # Constrain to 8-bit signed/unsigned behaviour where relevant
    mask8 = 0xFF
    # signed helpers
    def to_signed8(x): return x if x < 0x80 else x - 0x100
    def from_signed8(x): return x & mask8

    A = a & mask8
    B = b & mask8
    result = 0
    overflow = 0
    carry = 0

    if opcode == "ADD":
        res = A + B
        result = res & mask8
        carry = 1 if res > 0xFF else 0
        # signed overflow (8-bit)
        sA, sB, sR = to_signed8(A), to_signed8(B), to_signed8(result)
        overflow = 1 if (sA >= 0 and sB >= 0 and sR < 0) or (sA < 0 and sB < 0 and sR >= 0) else 0

    elif opcode == "SUB":
        res = (A - B) & 0x1FF  # keep borrow info
        result = res & mask8
        carry = 1 if A >= B else 0  # borrow flag sense
        sA, sB, sR = to_signed8(A), to_signed8(B), to_signed8(result)
        overflow = 1 if (sA >= 0 and sB < 0 and sR < 0) or (sA < 0 and sB >= 0 and sR >= 0) else 0

    elif opcode == "AND":
        result = A & B

    elif opcode == "OR":
        result = A | B

    elif opcode == "XOR":
        result = A ^ B

    elif opcode == "SHL":
        res = (A << (B & 0x07)) & 0x1FF
        result = res & mask8
        carry = 1 if res > 0xFF else 0

    elif opcode == "SHR":
        result = (A >> (B & 0x07)) & mask8

    elif opcode == "SLT":
        # signed less-than
        result = 1 if to_signed8(A) < to_signed8(B) else 0

    else:
        result = 0

    zero = 1 if result == 0 else 0

    return {
        "A_dec": A,
        "B_dec": B,
        "A_bin": format(A, "08b"),
        "B_bin": format(B, "08b"),
        "result_dec": to_signed8(result) if opcode in ("ADD","SUB","SLT") else result,
        "result_unsigned_dec": result,
        "result_bin": format(result, "08b"),
        "zero": zero,
        "carry": carry,
        "overflow": overflow,
        "opcode": opcode
    }

# Minimal mapping from select index in UI to opcode string
OP_MAP = {
    "0": "ADD",
    "1": "SUB",
    "2": "AND",
    "3": "OR",
    "4": "XOR",
    "5": "SHL",
    "6": "SHR",
    "7": "SLT"
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/run", methods=["POST"])
def run():
    try:
        a = int(request.form.get("a", 0))
        b = int(request.form.get("b", 0))
        op_idx = request.form.get("op", "0")
        opcode = OP_MAP.get(op_idx, "ADD")

        # Run Python ALU simulation (portable, fast)
        result = alu_simulate(a, b, opcode)

        # Provide a 'verilog_equivalent' message and the verilog source files (read-only)
        verilog_dir = os.path.join(os.getcwd(), "verilog")
        verilog_files = {}
        for fname in ("alu.v", "alu_controller.v"):
            path = os.path.join(verilog_dir, fname)
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    verilog_files[fname] = f.read()
            else:
                verilog_files[fname] = f"// {fname} not found in verilog/ (included as reference)"

        response = {
            "result": result,
            "verilog_equivalent": f"This Python simulation mirrors the behavior of an equivalent Verilog ALU (see provided verilog/*.v files).",
            "verilog_sources": verilog_files
        }
        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Static file routing (if needed)
@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory("static", filename)

if __name__ == "__main__":
    app.run(debug=True)
