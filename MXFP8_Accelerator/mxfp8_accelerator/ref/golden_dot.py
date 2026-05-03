from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Sequence

from .fp32_bits import (
    FP32_CANONICAL_QNAN,
    fp32_add_rne_bits,
    fp32_bits_to_fraction,
    signed_int_scaled_to_fp32_bits,
)
from .mxfp8 import MX_BLOCK_SIZE, decode_e4m3_components, decode_e8m0, unpack_block


@dataclass(frozen=True)
class BlockDotExact:
    signed_sum: int
    scale_sum: int
    invalid_nan: bool
    exact_zero: bool

    @property
    def fp32_bits(self) -> int:
        return signed_int_scaled_to_fp32_bits(self.signed_sum, self.scale_sum, self.invalid_nan)

    @property
    def exact_value(self) -> Fraction | None:
        if self.invalid_nan:
            return None
        return Fraction(self.signed_sum) * Fraction(2) ** (self.scale_sum - 272)


def block_dot_exact(a_block: int, b_block: int) -> BlockDotExact:
    a_scale_bits, a_elems = unpack_block(a_block)
    b_scale_bits, b_elems = unpack_block(b_block)
    a_scale = decode_e8m0(a_scale_bits)
    b_scale = decode_e8m0(b_scale_bits)
    if a_scale.is_nan or b_scale.is_nan:
        return BlockDotExact(0, 0, True, False)

    signed_sum = 0
    invalid_nan = False
    for a_bits, b_bits in zip(a_elems, b_elems, strict=True):
        a = decode_e4m3_components(a_bits)
        b = decode_e4m3_components(b_bits)
        if a.is_nan or b.is_nan:
            invalid_nan = True
            continue
        if a.is_zero or b.is_zero:
            continue
        product_mag = a.sig * b.sig
        shift = a.eff_exp + b.eff_exp - 2
        aligned = product_mag << shift
        signed_sum += -aligned if a.sign ^ b.sign else aligned
    return BlockDotExact(signed_sum, a_scale_bits + b_scale_bits, invalid_nan, signed_sum == 0 and not invalid_nan)


def block_dot_fp32_bits(a_block: int, b_block: int) -> int:
    return block_dot_exact(a_block, b_block).fp32_bits


def dot_blocks_fp32_accum(a_blocks: Sequence[int], b_blocks: Sequence[int]) -> int:
    if len(a_blocks) != len(b_blocks):
        raise ValueError("dot block vectors must have equal length")
    acc = 0
    for a_block, b_block in zip(a_blocks, b_blocks, strict=True):
        partial = block_dot_fp32_bits(a_block, b_block)
        acc = fp32_add_rne_bits(acc, partial)
    return acc


def dot_blocks_exact(a_blocks: Sequence[int], b_blocks: Sequence[int]) -> Fraction | None:
    if len(a_blocks) != len(b_blocks):
        raise ValueError("dot block vectors must have equal length")
    total = Fraction(0)
    for a_block, b_block in zip(a_blocks, b_blocks, strict=True):
        partial = block_dot_exact(a_block, b_block).exact_value
        if partial is None:
            return None
        total += partial
    return total


def dot4096_mxfp8_fp32_accum(a_blocks: Sequence[int], b_blocks: Sequence[int]) -> int:
    if len(a_blocks) != 4096 // MX_BLOCK_SIZE or len(b_blocks) != 4096 // MX_BLOCK_SIZE:
        raise ValueError("4096-point MXFP8 dot requires 128 blocks per operand")
    return dot_blocks_fp32_accum(a_blocks, b_blocks)


def dot4096_reference_value(a_blocks: Sequence[int], b_blocks: Sequence[int]) -> float:
    exact = dot_blocks_exact(a_blocks, b_blocks)
    return math.nan if exact is None else float(exact)


def result_fraction_or_nan(bits: int) -> Fraction | None:
    if bits == FP32_CANONICAL_QNAN:
        return None
    return fp32_bits_to_fraction(bits)
