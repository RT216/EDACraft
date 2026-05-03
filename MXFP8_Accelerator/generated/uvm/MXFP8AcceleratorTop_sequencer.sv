`ifndef MXFP8ACCELERATORTOP_SEQUENCER_SV
`define MXFP8ACCELERATORTOP_SEQUENCER_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_sequencer extends uvm_sequencer #(MXFP8AcceleratorTop_transaction);
    `uvm_component_utils(MXFP8AcceleratorTop_sequencer)

    function new(string name = "MXFP8AcceleratorTop_sequencer", uvm_component parent = null);
        super.new(name, parent);
    endfunction

endclass : MXFP8AcceleratorTop_sequencer

`endif // MXFP8ACCELERATORTOP_SEQUENCER_SV
