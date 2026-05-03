`ifndef MXFP8ACCELERATORTOP_TRANSACTION_SV
`define MXFP8ACCELERATORTOP_TRANSACTION_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_transaction extends uvm_sequence_item;
    `uvm_object_utils_begin(MXFP8AcceleratorTop_transaction)
        `uvm_field_int(start, UVM_ALL_ON)
        `uvm_field_int(stream_valid, UVM_ALL_ON)
        `uvm_field_int(a_block, UVM_ALL_ON)
        `uvm_field_int(w_blocks_flat, UVM_ALL_ON)
        `uvm_field_int(o_ready, UVM_ALL_ON)
        `uvm_field_int(stream_ready, UVM_ALL_ON)
        `uvm_field_int(o_valid_mask, UVM_ALL_ON)
        `uvm_field_int(o_ctx_id, UVM_ALL_ON)
        `uvm_field_int(results_flat, UVM_ALL_ON)
        `uvm_field_int(flags_flat, UVM_ALL_ON)
        `uvm_field_int(issue_row, UVM_ALL_ON)
        `uvm_field_int(issue_col_tile, UVM_ALL_ON)
        `uvm_field_int(issue_k_block, UVM_ALL_ON)
        `uvm_field_int(done, UVM_ALL_ON)
    `uvm_object_utils_end

    rand logic start;
    rand logic stream_valid;
    rand logic [263:0] a_block;
    rand logic [4223:0] w_blocks_flat;
    rand logic o_ready;
    rand logic stream_ready;
    rand logic [15:0] o_valid_mask;
    rand logic [2:0] o_ctx_id;
    rand logic [511:0] results_flat;
    rand logic [79:0] flags_flat;
    rand logic [11:0] issue_row;
    rand logic [7:0] issue_col_tile;
    rand logic [6:0] issue_k_block;
    rand logic done;

    function new(string name = "MXFP8AcceleratorTop_transaction");
        super.new(name);
    endfunction

endclass : MXFP8AcceleratorTop_transaction

`endif // MXFP8ACCELERATORTOP_TRANSACTION_SV
