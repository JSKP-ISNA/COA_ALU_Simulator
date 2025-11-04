
        `timescale 1ns/1ps
        module tb_alu;
            reg [3:0] a = 4'd10;
            reg [3:0] b = 4'd10;
            reg [1:0] opcode = 2'b00;
            wire [3:0] result;

            ALU uut(.a(a), .b(b), .opcode(opcode), .result(result));

            initial begin
                $display("A=%d, B=%d, Opcode=%b, Result=%d", a, b, opcode, result);
                #10;
                $finish;
            end
        endmodule
        