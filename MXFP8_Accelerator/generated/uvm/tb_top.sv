`timescale 1ns/1ps

module tb_top;

    logic clk;
    logic rst_n;

    MXFP8AcceleratorTop_if vif (.clk(clk));

    MXFP8AcceleratorTop dut (
        .clk(clk),
        .rst_n(rst_n),
        .start(vif.start),
        .stream_valid(vif.stream_valid),
        .a_block(vif.a_block),
        .w_blocks_flat(vif.w_blocks_flat),
        .o_ready(vif.o_ready),
        .stream_ready(vif.stream_ready),
        .o_valid_mask(vif.o_valid_mask),
        .o_ctx_id(vif.o_ctx_id),
        .results_flat(vif.results_flat),
        .flags_flat(vif.flags_flat),
        .issue_row(vif.issue_row),
        .issue_col_tile(vif.issue_col_tile),
        .issue_k_block(vif.issue_k_block),
        .done(vif.done)
    );

    initial begin
        uvm_config_db # (virtual MXFP8AcceleratorTop_if.MP)::set(null, "*", "vif", vif);
        run_test("MXFP8AcceleratorTop_base_test");
    end

    initial begin
        clk = 0;
        forever #10 clk = ~clk;
    end

endmodule
