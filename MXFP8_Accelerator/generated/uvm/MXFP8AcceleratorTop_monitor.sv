`ifndef MXFP8ACCELERATORTOP_MONITOR_SV
`define MXFP8ACCELERATORTOP_MONITOR_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_monitor extends uvm_monitor;
    `uvm_component_utils(MXFP8AcceleratorTop_monitor)

    virtual MXFP8AcceleratorTop_if.MP vif;
    uvm_analysis_port #(MXFP8AcceleratorTop_transaction) ap;

    function new(string name = "MXFP8AcceleratorTop_monitor", uvm_component parent = null);
        super.new(name, parent);
    endfunction

    virtual function void build_phase(uvm_phase phase);
        super.build_phase(phase);
        ap = new("ap", this);
    endfunction

    virtual task run_phase(uvm_phase phase);
        MXFP8AcceleratorTop_transaction txn;
        forever begin
            @vif.cb;
            txn = MXFP8AcceleratorTop_transaction::type_id::create("txn");
            txn.stream_ready = vif.stream_ready;
            txn.o_valid_mask = vif.o_valid_mask;
            txn.o_ctx_id = vif.o_ctx_id;
            txn.results_flat = vif.results_flat;
            txn.flags_flat = vif.flags_flat;
            txn.issue_row = vif.issue_row;
            txn.issue_col_tile = vif.issue_col_tile;
            txn.issue_k_block = vif.issue_k_block;
            txn.done = vif.done;
            ap.write(txn);
        end
    endtask

endclass : MXFP8AcceleratorTop_monitor

`endif // MXFP8ACCELERATORTOP_MONITOR_SV
