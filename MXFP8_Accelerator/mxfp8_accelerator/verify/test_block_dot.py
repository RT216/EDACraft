from mxfp8_accelerator.ref.fp32_bits import bits_to_float, fp32_add_rne_bits, signed_int_scaled_to_fp32_bits
from mxfp8_accelerator.ref.golden_dot import block_dot_exact, block_dot_fp32_bits, dot4096_mxfp8_fp32_accum
from mxfp8_accelerator.ref.mxfp8 import pack_block


def test_block_dot_ones_scale_one():
    a = pack_block(0x7F, [0x38] * 32)
    b = pack_block(0x7F, [0x38] * 32)
    dot = block_dot_exact(a, b)
    assert not dot.invalid_nan
    assert dot.signed_sum == 32 << 18
    assert dot.scale_sum == 0xFE
    assert bits_to_float(block_dot_fp32_bits(a, b)) == 32.0


def test_block_dot_cancellation():
    a = pack_block(0x7F, [0x38, 0xB8] * 16)
    b = pack_block(0x7F, [0x38] * 32)
    dot = block_dot_exact(a, b)
    assert dot.exact_zero
    assert bits_to_float(dot.fp32_bits) == 0.0


def test_block_dot_nan_propagates():
    a = pack_block(0x7F, [0x7F] + [0x38] * 31)
    b = pack_block(0x7F, [0x38] * 32)
    assert block_dot_exact(a, b).invalid_nan


def test_fp32_reference_add():
    one = signed_int_scaled_to_fp32_bits(1 << 18, 0xFE)
    two = fp32_add_rne_bits(one, one)
    assert bits_to_float(one) == 1.0
    assert bits_to_float(two) == 2.0


def test_dot4096_reference():
    a_block = pack_block(0x7F, [0x38] * 32)
    b_block = pack_block(0x7F, [0x38] * 32)
    result = dot4096_mxfp8_fp32_accum([a_block] * 128, [b_block] * 128)
    assert bits_to_float(result) == 4096.0
