`timescale 1ns/1ps

module tb_apb_slave();
    logic        PCLK;
    logic        PRESETn;
    logic [31:0] PADDR;
    logic        PSEL;
    logic        PENABLE;
    logic        PWRITE;
    logic [31:0] PWDATA;
    logic [31:0] PRDATA;
    logic        PREADY;
    logic        PSLVERR;

    apb_slave dut (.*);

    initial begin
        PCLK = 0;
        forever #5 PCLK = ~PCLK;
    end

    initial begin
        PRESETn = 0; PSEL = 0; PENABLE = 0; PWRITE = 0; PADDR = 0; PWDATA = 0;
        #23; PRESETn = 1; #10;

        apb_write(32'h00, 32'hDEADBEEF);
        apb_write(32'h04, 32'hCAFEBABE);
        apb_write(32'h08, 32'h88888888);
        apb_write(32'h0C, 32'h66666666);

        apb_read(32'h00, 32'hDEADBEEF);
        apb_read(32'h04, 32'hCAFEBABE);
        apb_read(32'h08, 32'h88888888);
        apb_read(32'h0C, 32'h66666666);
        apb_read(32'h20, 32'h00000000);

        $display("=========================================");
        $display(" [SUCCESS] 工业级 APB 读写时序与异常验证完美通过！");
        $display("=========================================");
        $finish;
    end

    // ================= 工业级 #1 延迟驱动 Task =================
    task apb_write(input [31:0] addr, input [31:0] data);
        begin
            @(posedge PCLK); #1; // 模拟硬件 Tco 延迟
            PSEL = 1; PWRITE = 1; PADDR = addr; PWDATA = data;
            
            @(posedge PCLK); #1;
            PENABLE = 1;
            
            while(PREADY !== 1'b1) begin @(posedge PCLK); #1; end
            
            @(posedge PCLK); #1;
            PSEL = 0; PENABLE = 0;
        end
    endtask

    task apb_read(input [31:0] addr, input [31:0] exp_data);
        begin
            @(posedge PCLK); #1;
            PSEL = 1; PWRITE = 0; PADDR = addr;
            
            @(posedge PCLK); #1;
            PENABLE = 1;
            
            while(PREADY !== 1'b1) begin @(posedge PCLK); #1; end
            
            #1; // 给组合逻辑一点 settling time
            if (PRDATA !== exp_data && addr <= 32'h0C) begin
                $display("Error- [APB_TB] Read mismatch at addr %0h. Exp: %0h, Got: %0h", addr, exp_data, PRDATA);
                $finish;
            end
            if (addr > 32'h0C && PSLVERR !== 1'b1) begin
                $display("Error- [APB_TB] Expected PSLVERR to be HIGH for invalid addr %0h.", addr);
                $finish;
            end

            @(posedge PCLK); #1;
            PSEL = 0; PENABLE = 0;
        end
    endtask

    initial begin
        #5000;
        $display("Fatal- [APB_TB] Simulation Timeout!");
        $finish;
    end
endmodule