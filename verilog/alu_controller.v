module ALUController(
  input [1:0] opcode,
  output [1:0] control
);
  // Simple direct mapping from opcode to control signals
  assign control = opcode;
endmodule
