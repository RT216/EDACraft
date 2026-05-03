from __future__ import annotations

from rtlgen import Simulator

from mxfp8_accelerator.ref.golden_dot import block_dot_fp32_bits, dot_blocks_fp32_accum
from mxfp8_accelerator.ref.mxfp8 import pack_block
from mxfp8_accelerator.rtl.llmt_unit import LLMTUnit


def test_llmt_accumulates_four_blocks():
    a_block = pack_block(0x7F, [0x38] * 32)
    b_block = pack_block(0x7F, [0x38] * 32)
    dut = LLMTUnit()
    sim = Simulator(dut)
    sim.reset("rst_n")
    sim.set("o_ready", 1)
    for idx in range(4):
        sim.set("i_valid", 1)
        sim.set("ctx_id", 0)
        sim.set("first_block", int(idx == 0))
        sim.set("last_block", int(idx == 3))
        sim.set("a_block", a_block)
        sim.set("w_block", b_block)
        assert sim.get_int("i_ready") == 1
        sim.step()
    sim.set("i_valid", 0)
    assert sim.get_int("o_valid") == 1
    assert sim.get_int("result_fp32") == dot_blocks_fp32_accum([a_block] * 4, [b_block] * 4)


def test_llmt_block_debug_output_matches_reference():
    a_block = pack_block(0x7F, [0x38] * 32)
    b_block = pack_block(0x7F, [0x38] * 32)
    dut = LLMTUnit()
    sim = Simulator(dut)
    sim.reset("rst_n")
    sim.set("o_ready", 1)
    sim.set("i_valid", 1)
    sim.set("ctx_id", 0)
    sim.set("first_block", 1)
    sim.set("last_block", 1)
    sim.set("a_block", a_block)
    sim.set("w_block", b_block)
    sim.step()
    assert sim.get_int("block_fp32") == block_dot_fp32_bits(a_block, b_block)
