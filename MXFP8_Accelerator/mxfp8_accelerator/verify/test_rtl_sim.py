from __future__ import annotations

import random

from rtlgen import Simulator

from mxfp8_accelerator.ref.golden_dot import block_dot_exact
from mxfp8_accelerator.ref.mxfp8 import decode_e4m3_components, pack_block
from mxfp8_accelerator.rtl.block_dot import MXFP8BlockDot
from mxfp8_accelerator.rtl.format_decode import E4M3Decode, E8M0Decode


def test_e4m3_decode_rtl_matches_reference():
    dut = E4M3Decode()
    sim = Simulator(dut)
    for bits in range(256):
        ref = decode_e4m3_components(bits)
        sim.set("x", bits)
        sim.step()
        assert sim.get_int("sign") == ref.sign
        assert sim.get_int("exp") == ref.exp
        assert sim.get_int("mant") == ref.mant
        assert sim.get_int("sig") == ref.sig
        assert sim.get_int("eff_exp") == ref.eff_exp
        assert sim.get_int("is_zero") == int(ref.is_zero)
        assert sim.get_int("is_nan") == int(ref.is_nan)


def test_e8m0_decode_rtl_matches_reference():
    dut = E8M0Decode()
    sim = Simulator(dut)
    for bits in range(256):
        sim.set("x", bits)
        sim.step()
        assert sim.get_int("biased_exp") == bits
        assert sim.get_int("is_nan") == int(bits == 0xFF)


def test_block_dot_rtl_matches_directed_reference():
    cases = [
        (pack_block(0x7F, [0x38] * 32), pack_block(0x7F, [0x38] * 32)),
        (pack_block(0x7F, [0x38, 0xB8] * 16), pack_block(0x7F, [0x38] * 32)),
        (pack_block(0x80, [0x01] * 32), pack_block(0x7F, [0x7E] * 32)),
        (pack_block(0x7F, [0x7F] + [0x38] * 31), pack_block(0x7F, [0x38] * 32)),
    ]
    dut = MXFP8BlockDot()
    sim = Simulator(dut)
    for a_block, b_block in cases:
        ref = block_dot_exact(a_block, b_block)
        sim.set("a_block", a_block)
        sim.set("b_block", b_block)
        sim.step()
        assert sim.get_int("scale_sum") == ref.scale_sum
        assert sim.get_int("invalid_nan") == int(ref.invalid_nan)
        assert sim.get_int("exact_zero") == int(ref.exact_zero)
        if not ref.invalid_nan:
            assert sim.get_int("signed_sum") == (ref.signed_sum & ((1 << 42) - 1))


def test_block_dot_rtl_matches_random_reference():
    rng = random.Random(20260503)
    dut = MXFP8BlockDot()
    sim = Simulator(dut)
    finite = [bits for bits in range(256) if bits not in (0x7F, 0xFF)]
    for _ in range(32):
        a = pack_block(rng.randrange(0, 0xFE), [rng.choice(finite) for _ in range(32)])
        b = pack_block(rng.randrange(0, 0xFE), [rng.choice(finite) for _ in range(32)])
        ref = block_dot_exact(a, b)
        sim.set("a_block", a)
        sim.set("b_block", b)
        sim.step()
        assert sim.get_int("scale_sum") == ref.scale_sum
        assert sim.get_int("invalid_nan") == 0
        assert sim.get_int("signed_sum") == (ref.signed_sum & ((1 << 42) - 1))
