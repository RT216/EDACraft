`ifndef MXFP8ACCELERATORTOP_BASE_SEQUENCE_SV
`define MXFP8ACCELERATORTOP_BASE_SEQUENCE_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_base_sequence extends uvm_sequence #(MXFP8AcceleratorTop_transaction);
    `uvm_object_utils(MXFP8AcceleratorTop_base_sequence)

    function new(string name = "MXFP8AcceleratorTop_base_sequence");
        super.new(name);
    endfunction

    virtual task pre_body();
        if (starting_phase != null)
            starting_phase.raise_objection(this);
    endtask

    virtual task post_body();
        if (starting_phase != null)
            starting_phase.drop_objection(this);
    endtask

endclass : MXFP8AcceleratorTop_base_sequence

// Simple random sequence
class MXFP8AcceleratorTop_random_sequence extends MXFP8AcceleratorTop_base_sequence;
    `uvm_object_utils(MXFP8AcceleratorTop_random_sequence)

    rand int num_transactions = 10;

    function new(string name = "MXFP8AcceleratorTop_random_sequence");
        super.new(name);
    endfunction

    virtual task body();
        MXFP8AcceleratorTop_transaction txn;
        repeat (num_transactions) begin
            txn = MXFP8AcceleratorTop_transaction::type_id::create("txn");
            start_item(txn);
            if (!txn.randomize()) `uvm_fatal(get_name(), "Randomize failed")
            finish_item(txn);
        end
    endtask

endclass : MXFP8AcceleratorTop_random_sequence

`endif // MXFP8ACCELERATORTOP_BASE_SEQUENCE_SV
