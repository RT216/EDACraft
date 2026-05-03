from __future__ import annotations

from random import Random

from mxfp8_accelerator.ref.accuracy import format_error_stats, summarize_fp32_bit_errors
from mxfp8_accelerator.ref.fp32_bits import number_to_fp32_bits
from mxfp8_accelerator.ref.golden_dot import dot4096_mxfp8_fp32_accum, dot_blocks_exact
from mxfp8_accelerator.ref.mxfp8 import quantize_block


def make_blocks(rng: Random, count: int = 128):
    blocks = []
    for _ in range(count):
        values = [rng.uniform(-4.0, 4.0) for _ in range(32)]
        blocks.append(quantize_block(values))
    return blocks


def main() -> None:
    rng = Random(0x4D584650)
    actual = []
    reference = []
    for _ in range(64):
        a_blocks = make_blocks(rng)
        b_blocks = make_blocks(rng)
        actual.append(dot4096_mxfp8_fp32_accum(a_blocks, b_blocks))
        exact = dot_blocks_exact(a_blocks, b_blocks)
        reference.append(number_to_fp32_bits(float("nan") if exact is None else exact))
    print(format_error_stats(summarize_fp32_bit_errors(actual, reference)))


if __name__ == "__main__":
    main()
