from __future__ import annotations

from rtlgen import Simulator, VerilogEmitter

from mxfp8_accelerator.rtl.controller import MXFP8StreamController
from mxfp8_accelerator.rtl.top import MXFP8AcceleratorTop


def test_controller_initial_issue_flags():
    dut = MXFP8StreamController()
    sim = Simulator(dut)
    sim.reset("rst_n")
    sim.set("start", 1)
    sim.set("issue_ready", 0)
    sim.step()
    sim.set("start", 0)
    assert sim.get_int("issue_valid") == 1
    assert sim.get_int("first_block") == 1
    assert sim.get_int("last_block") == 0
    assert sim.get_int("row") == 0
    assert sim.get_int("col_tile") == 0
    assert sim.get_int("k_block") == 0


def test_controller_context_advances_before_k_block():
    dut = MXFP8StreamController()
    sim = Simulator(dut)
    sim.reset("rst_n")
    sim.set("start", 1)
    sim.set("issue_ready", 0)
    sim.step()
    sim.set("start", 0)
    sim.set("issue_ready", 1)
    for expected_ctx in range(1, 8):
        sim.step()
        assert sim.get_int("ctx_id") == expected_ctx
        assert sim.get_int("k_block") == 0
    sim.step()
    assert sim.get_int("ctx_id") == 0
    assert sim.get_int("k_block") == 1


def test_top_verilog_generation_contains_array_and_controller():
    text = VerilogEmitter().emit_design(MXFP8AcceleratorTop())
    assert "module MXFP8AcceleratorTop" in text
    assert "module MXFP8StreamController" in text
    assert "module MXFP8ComputeArray16" in text
    assert "module LLMTUnit" in text
