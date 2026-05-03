`ifndef MXFP8ACCELERATORTOP_BASE_TEST_SV
`define MXFP8ACCELERATORTOP_BASE_TEST_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_base_test extends uvm_test;
    `uvm_component_utils(MXFP8AcceleratorTop_base_test)

    MXFP8AcceleratorTop_env env;

    function new(string name = "MXFP8AcceleratorTop_base_test", uvm_component parent = null);
        super.new(name, parent);
    endfunction

    virtual function void build_phase(uvm_phase phase);
        super.build_phase(phase);
        env = MXFP8AcceleratorTop_env::type_id::create("env", this);
    endfunction

    virtual task run_phase(uvm_phase phase);
        MXFP8AcceleratorTop_random_sequence seq;
        phase.raise_objection(this);
        seq = MXFP8AcceleratorTop_random_sequence::type_id::create("seq");
        seq.start(env.agent.sqr);
        phase.drop_objection(this);
    endtask

endclass : MXFP8AcceleratorTop_base_test

`endif // MXFP8ACCELERATORTOP_BASE_TEST_SV
