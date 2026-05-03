interface MXFP8AcceleratorTop_if (input logic clk);

    logic rst_n;
    logic start;
    logic stream_valid;
    logic [263:0] a_block;
    logic [4223:0] w_blocks_flat;
    logic o_ready;
    logic stream_ready;
    logic [15:0] o_valid_mask;
    logic [2:0] o_ctx_id;
    logic [511:0] results_flat;
    logic [79:0] flags_flat;
    logic [11:0] issue_row;
    logic [7:0] issue_col_tile;
    logic [6:0] issue_k_block;
    logic done;

    clocking cb @(posedge clk);
        output start;
        output stream_valid;
        output [263:0] a_block;
        output [4223:0] w_blocks_flat;
        output o_ready;
        input stream_ready;
        input [15:0] o_valid_mask;
        input [2:0] o_ctx_id;
        input [511:0] results_flat;
        input [79:0] flags_flat;
        input [11:0] issue_row;
        input [7:0] issue_col_tile;
        input [6:0] issue_k_block;
        input done;
    endclocking

    modport MP (clocking cb);
endinterface : MXFP8AcceleratorTop_if
