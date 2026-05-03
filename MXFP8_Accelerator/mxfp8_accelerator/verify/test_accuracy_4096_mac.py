from __future__ import annotations

from random import Random

from mxfp8_accelerator.ref.fp32_bits import bits_to_float, number_to_fp32_bits
from mxfp8_accelerator.ref.golden_dot import dot4096_mxfp8_fp32_accum, dot_blocks_exact
from mxfp8_accelerator.ref.mxfp8 import quantize_block


def make_random_dot(seed: int):
    rng = Random(seed)
    a_blocks = []
    b_blocks = []
    for _ in range(128):
        a_blocks.append(quantize_block([rng.uniform(-1.0, 1.0) for _ in range(32)]))
        b_blocks.append(quantize_block([rng.uniform(-1.0, 1.0) for _ in range(32)]))
    return a_blocks, b_blocks


def test_random_4096_mac_error_is_bounded():
    a_blocks, b_blocks = make_random_dot(1234)
    actual_bits = dot4096_mxfp8_fp32_accum(a_blocks, b_blocks)
    exact = dot_blocks_exact(a_blocks, b_blocks)
    assert exact is not None
    reference_bits = number_to_fp32_bits(exact)
    actual = bits_to_float(actual_bits)
    reference = bits_to_float(reference_bits)
    assert abs(actual - reference) / max(abs(reference), 1e-6) < 1e-3


def test_deepseek_reference_threshold_context():
    a_blocks, b_blocks = make_random_dot(5678)
    actual = bits_to_float(dot4096_mxfp8_fp32_accum(a_blocks, b_blocks))
    exact = dot_blocks_exact(a_blocks, b_blocks)
    assert exact is not None
    reference = bits_to_float(number_to_fp32_bits(exact))
    assert abs(actual - reference) / max(abs(reference), 1e-6) < 0.02
