`ifndef MXFP8ACCELERATORTOP_SCOREBOARD_SV
`define MXFP8ACCELERATORTOP_SCOREBOARD_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_scoreboard extends uvm_scoreboard;
    `uvm_component_utils(MXFP8AcceleratorTop_scoreboard)

    uvm_analysis_imp #(MXFP8AcceleratorTop_transaction, MXFP8AcceleratorTop_scoreboard) exp;

    function new(string name = "MXFP8AcceleratorTop_scoreboard", uvm_component parent = null);
        super.new(name, parent);
    endfunction

    virtual function void build_phase(uvm_phase phase);
        super.build_phase(phase);
        exp = new("exp", this);
    endfunction

    virtual function void write(MXFP8AcceleratorTop_transaction txn);
        `uvm_info(get_name(), $sformatf("Received transaction: %s", txn.convert2string()), UVM_MEDIUM)
        // TODO: add checking logic
    endfunction

endclass : MXFP8AcceleratorTop_scoreboard

`endif // MXFP8ACCELERATORTOP_SCOREBOARD_SV
