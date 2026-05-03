`ifndef MXFP8ACCELERATORTOP_DRIVER_SV
`define MXFP8ACCELERATORTOP_DRIVER_SV

import MXFP8AcceleratorTop_pkg::*;
import uvm_pkg::*;
`include "uvm_macros.svh"

class MXFP8AcceleratorTop_driver extends uvm_driver #(MXFP8AcceleratorTop_transaction);
    `uvm_component_utils(MXFP8AcceleratorTop_driver)

    virtual MXFP8AcceleratorTop_if.MP vif;

    function new(string name = "MXFP8AcceleratorTop_driver", uvm_component parent = null);
        super.new(name, parent);
    endfunction

    virtual task run_phase(uvm_phase phase);
        forever begin
            seq_item_port.get_next_item(req);
            @vif.cb;
            vif.start <= req.start;
            vif.stream_valid <= req.stream_valid;
            vif.a_block <= req.a_block;
            vif.w_blocks_flat <= req.w_blocks_flat;
            vif.o_ready <= req.o_ready;
            seq_item_port.item_done();
        end
    endtask

endclass : MXFP8AcceleratorTop_driver

`endif // MXFP8ACCELERATORTOP_DRIVER_SV
