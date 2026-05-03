from fractions import Fraction
import math

from mxfp8_accelerator.ref.mxfp8 import (
    decode_e4m3_exact,
    decode_e4m3_float,
    decode_e8m0,
    encode_e4m3_rne_saturate,
    pack_block,
    unpack_block,
)


def test_e4m3_directed_values():
    assert decode_e4m3_exact(0x00) == 0
    assert decode_e4m3_exact(0x80) == 0
    assert decode_e4m3_exact(0x01) == Fraction(1, 512)
    assert decode_e4m3_exact(0x81) == Fraction(-1, 512)
    assert decode_e4m3_exact(0x07) == Fraction(7, 512)
    assert decode_e4m3_exact(0x08) == Fraction(1, 64)
    assert decode_e4m3_exact(0x7E) == 448
    assert decode_e4m3_exact(0xFE) == -448
    assert math.isnan(decode_e4m3_float(0x7F))
    assert math.isnan(decode_e4m3_float(0xFF))


def test_e8m0_directed_values():
    assert decode_e8m0(0x00).exponent == -127
    assert decode_e8m0(0x7F).exponent == 0
    assert decode_e8m0(0x80).exponent == 1
    assert decode_e8m0(0xFE).exponent == 127
    assert decode_e8m0(0xFF).is_nan


def test_e4m3_encode_round_ties_to_even():
    assert encode_e4m3_rne_saturate(Fraction(1, 1024)) == 0x00
    assert encode_e4m3_rne_saturate(Fraction(3, 1024)) == 0x02
    assert encode_e4m3_rne_saturate(9999.0) == 0x7E
    assert encode_e4m3_rne_saturate(float("inf")) == 0x7E
    assert encode_e4m3_rne_saturate(float("-inf")) == 0xFE


def test_block_pack_roundtrip():
    elements = list(range(32))
    block = pack_block(0x7F, elements)
    scale, unpacked = unpack_block(block)
    assert scale == 0x7F
    assert unpacked == elements
