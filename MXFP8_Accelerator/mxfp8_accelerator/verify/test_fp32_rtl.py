from __future__ import annotations

from rtlgen import Simulator

from mxfp8_accelerator.ref.fp32_bits import bits_to_float, float_to_bits, fp32_add_rne_bits, signed_int_scaled_to_fp32_bits
from mxfp8_accelerator.rtl.fp32 import FP32AdderRNE, SignedIntToFP32RNE


def test_signed_int_to_fp32_rtl_directed():
    dut = SignedIntToFP32RNE()
    sim = Simulator(dut)
    cases = [
        (0, 0xFE, False),
        (1 << 18, 0xFE, False),
        (-(1 << 18), 0xFE, False),
        (32 << 18, 0xFE, False),
        (1, 0xFE, False),
        (1, 0x00, False),
        (0, 0, True),
    ]
    for signed_sum, scale_sum, invalid_nan in cases:
        sim.set("signed_sum", signed_sum & ((1 << 42) - 1))
        sim.set("scale_sum", scale_sum)
        sim.set("invalid_nan", int(invalid_nan))
        sim.step()
        assert sim.get_int("fp32") == signed_int_scaled_to_fp32_bits(signed_sum, scale_sum, invalid_nan)


def test_fp32_adder_rtl_directed():
    dut = FP32AdderRNE()
    sim = Simulator(dut)
    sim.reset("rst_n")
    cases = [
        (float_to_bits(1.0), float_to_bits(1.0)),
        (float_to_bits(1.5), float_to_bits(-0.5)),
        (float_to_bits(4096.0), float_to_bits(32.0)),
        (float_to_bits(1.0), float_to_bits(2**-24)),
    ]
    for a, b in cases:
        sim.set("i_valid", 1)
        sim.set("o_ready", 1)
        sim.set("a", a)
        sim.set("b", b)
        sim.step()
        sim.set("i_valid", 0)
        assert sim.get_int("o_valid") == 1
        actual = sim.get_int("result")
        expected = fp32_add_rne_bits(a, b)
        assert actual == expected, (hex(a), hex(b), hex(actual), hex(expected), bits_to_float(actual), bits_to_float(expected))
        sim.step()
