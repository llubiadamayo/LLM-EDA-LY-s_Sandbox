`timescale 1ns/1ps

module tb_counter;

    parameter WIDTH = 8;

    reg              clk;
    reg              rst_n;
    reg              en;
    wire [WIDTH-1:0] cnt;

    counter #(
        .WIDTH(WIDTH)
    ) u_counter (
        .clk  (clk),
        .rst_n(rst_n),
        .en   (en),
        .cnt  (cnt)
    );

    initial begin
        clk = 0;
        forever #5 clk = ~clk; 
    end

    initial begin
        rst_n = 0;
        en    = 0;
        #20;

        rst_n = 1;
        #10;
        en    = 1;

        #200;
        en    = 0;
        #20;

        en    = 1;
        #200;

        $display("========================================");
        $display("   Simulation Finished Successfully!    ");
        $display("========================================");
        $finish;
    end

    // 自动抓取波形并生成 fsdb 文件
    initial begin
        $fsdbDumpfile("tb_counter.fsdb");
        $fsdbDumpvars(0, tb_counter);
        $fsdbDumpMDA();
    end

endmodule