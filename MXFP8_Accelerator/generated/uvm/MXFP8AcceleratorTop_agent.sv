`ifndef MXFP8ACCELERATORTOP_AGENT_SV
`define MXFP8ACCELERATORTOP_AGENT_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_agent extends uvm_agent;
    `uvm_component_utils(MXFP8AcceleratorTop_agent)

    MXFP8AcceleratorTop_sequencer sqr;
    MXFP8AcceleratorTop_driver    drv;
    MXFP8AcceleratorTop_monitor   mon;

    function new(string name = "MXFP8AcceleratorTop_agent", uvm_component parent = null);
        super.new(name, parent);
    endfunction

    virtual function void build_phase(uvm_phase phase);
        super.build_phase(phase);
        sqr = MXFP8AcceleratorTop_sequencer::type_id::create("sqr", this);
        drv = MXFP8AcceleratorTop_driver::type_id::create("drv", this);
        mon = MXFP8AcceleratorTop_monitor::type_id::create("mon", this);
    endfunction

    virtual function void connect_phase(uvm_phase phase);
        super.connect_phase(phase);
        drv.seq_item_port.connect(sqr.seq_item_export);
    endfunction

endclass : MXFP8AcceleratorTop_agent

`endif // MXFP8ACCELERATORTOP_AGENT_SV
