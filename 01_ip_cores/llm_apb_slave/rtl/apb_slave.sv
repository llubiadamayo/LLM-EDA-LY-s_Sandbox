module apb_slave (
    input  logic        PCLK,
    input  logic        PRESETn,
    input  logic [31:0] PADDR,
    input  logic        PSEL,
    input  logic        PENABLE,
    input  logic        PWRITE,
    input  logic [31:0] PWDATA,
    output logic [31:0] PRDATA,
    output logic        PREADY,
    output logic        PSLVERR
);

    // 4 x 32-bit registers
    logic [31:0] reg0, reg1, reg2, reg3;

    // Address decode
    logic        addr_ok;
    logic [1:0]  reg_sel;

    assign addr_ok = (PADDR[31:2] == 30'h0);  // Only offsets 0x0-0xC valid
    assign reg_sel = PADDR[1:0];

    // PREADY: always ready when selected
    assign PREADY = PSEL;

    // PSLVERR: error on undefined address access
    assign PSLVERR = PSEL & PENABLE & ~addr_ok;

    // Write operation: PSEL && PENABLE && PWRITE at clock edge
    always_ff @(posedge PCLK or negedge PRESETn) begin
        if (!PRESETn) begin
            reg0 <= 32'h0;
            reg1 <= 32'h0;
            reg2 <= 32'h0;
            reg3 <= 32'h0;
        end else if (PSEL && PENABLE && PWRITE && addr_ok) begin
            case (reg_sel)
                2'b00:   reg0 <= PWDATA;
                2'b01:   reg1 <= PWDATA;
                2'b10:   reg2 <= PWDATA;
                2'b11:   reg3 <= PWDATA;
                default: ;
            endcase
        end
    end

    // Read operation: pure combinational output
    always_comb begin
        if (PSEL && ~PWRITE && addr_ok) begin
            case (reg_sel)
                2'b00:   PRDATA = reg0;
                2'b01:   PRDATA = reg1;
                2'b10:   PRDATA = reg2;
                2'b11:   PRDATA = reg3;
                default: PRDATA = 32'h0;
            endcase
        end else begin
            PRDATA = 32'h0;
        end
    end

endmodule