module counter (
    input  logic       clk,
    input  logic       rst_n,
    input  logic       en,
    output logic [7:0] cnt
);

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            cnt <= 8'h00;
        end else if (en) begin
            cnt <= cnt + 1'b1;
        end
    end

endmodule