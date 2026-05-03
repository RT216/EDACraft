`ifndef MXFP8ACCELERATORTOP_ENV_SV
`define MXFP8ACCELERATORTOP_ENV_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_env extends uvm_env;
    `uvm_component_utils(MXFP8AcceleratorTop_env)

    MXFP8AcceleratorTop_agent       agent;
    MXFP8AcceleratorTop_scoreboard  sb;

    function new(string name = "MXFP8AcceleratorTop_env", uvm_component parent = null);
        super.new(name, parent);
    endfunction

    virtual function void build_phase(uvm_phase phase);
        super.build_phase(phase);
        agent = MXFP8AcceleratorTop_agent::type_id::create("agent", this);
        sb    = MXFP8AcceleratorTop_scoreboard::type_id::create("sb", this);
    endfunction

    virtual function void connect_phase(uvm_phase phase);
        super.connect_phase(phase);
        agent.mon.ap.connect(sb.exp);
    endfunction

endclass : MXFP8AcceleratorTop_env

`endif // MXFP8ACCELERATORTOP_ENV_SV
