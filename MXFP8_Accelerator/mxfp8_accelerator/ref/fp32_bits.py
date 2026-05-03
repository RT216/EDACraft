from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
import struct

FP32_CANONICAL_QNAN = 0x7FC00000
FP32_POS_INF = 0x7F800000
FP32_NEG_INF = 0xFF800000
FP32_POS_ZERO = 0x00000000
FP32_NEG_ZERO = 0x80000000


@dataclass(frozen=True)
class FP32Decoded:
    bits: int
    sign: int
    exp: int
    frac: int
    is_zero: bool
    is_subnormal: bool
    is_normal: bool
    is_inf: bool
    is_nan: bool

    @property
    def exact(self) -> Fraction | None:
        if self.is_nan or self.is_inf:
            return None
        if self.is_zero:
            return Fraction(0)
        if self.is_subnormal:
            magnitude = Fraction(self.frac) * Fraction(2) ** -149
        else:
            magnitude = Fraction((1 << 23) | self.frac) * Fraction(2) ** (self.exp - 150)
        return -magnitude if self.sign else magnitude


def bits_to_float(bits: int) -> float:
    return struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]


def float_to_bits(value: float) -> int:
    return struct.unpack(">I", struct.pack(">f", float(value)))[0]


def decode_fp32(bits: int) -> FP32Decoded:
    bits &= 0xFFFFFFFF
    sign = (bits >> 31) & 1
    exp = (bits >> 23) & 0xFF
    frac = bits & 0x7FFFFF
    is_zero = exp == 0 and frac == 0
    is_subnormal = exp == 0 and frac != 0
    is_inf = exp == 0xFF and frac == 0
    is_nan = exp == 0xFF and frac != 0
    is_normal = 0 < exp < 0xFF
    return FP32Decoded(bits, sign, exp, frac, is_zero, is_subnormal, is_normal, is_inf, is_nan)


def _pow2(exp: int) -> Fraction:
    if exp >= 0:
        return Fraction(1 << exp)
    return Fraction(1, 1 << -exp)


def _floor_log2(value: Fraction) -> int:
    if value <= 0:
        raise ValueError("floor_log2 requires a positive value")
    estimate = value.numerator.bit_length() - value.denominator.bit_length()
    if value < _pow2(estimate):
        estimate -= 1
    elif value >= _pow2(estimate + 1):
        estimate += 1
    return estimate


def round_fraction_to_int_rne(value: Fraction) -> int:
    if value < 0:
        raise ValueError("RNE integer rounding expects a nonnegative fraction")
    quotient, remainder = divmod(value.numerator, value.denominator)
    twice = remainder * 2
    if twice < value.denominator:
        return quotient
    if twice > value.denominator:
        return quotient + 1
    return quotient + (quotient & 1)


def fraction_to_fp32_bits(value: Fraction, negative_zero: bool = False) -> int:
    if value == 0:
        return FP32_NEG_ZERO if negative_zero else FP32_POS_ZERO
    sign = 1 if value < 0 else 0
    magnitude = -value if sign else value
    exponent = _floor_log2(magnitude)

    if exponent > 127:
        return FP32_NEG_INF if sign else FP32_POS_INF

    if exponent >= -126:
        scaled = magnitude / _pow2(exponent - 23)
        significand = round_fraction_to_int_rne(scaled)
        if significand == (1 << 24):
            significand >>= 1
            exponent += 1
        if exponent > 127:
            return FP32_NEG_INF if sign else FP32_POS_INF
        exp_field = exponent + 127
        frac_field = significand - (1 << 23)
        return (sign << 31) | (exp_field << 23) | (frac_field & 0x7FFFFF)

    frac_field = round_fraction_to_int_rne(magnitude / _pow2(-149))
    if frac_field == 0:
        return FP32_NEG_ZERO if sign else FP32_POS_ZERO
    if frac_field >= (1 << 23):
        return (sign << 31) | (1 << 23)
    return (sign << 31) | frac_field


def number_to_fp32_bits(value: float | int | Fraction) -> int:
    if isinstance(value, Fraction):
        return fraction_to_fp32_bits(value)
    if isinstance(value, int):
        return fraction_to_fp32_bits(Fraction(value))
    if math.isnan(value):
        return FP32_CANONICAL_QNAN
    if math.isinf(value):
        return FP32_NEG_INF if value < 0 else FP32_POS_INF
    return fraction_to_fp32_bits(Fraction.from_float(float(value)))


def fp32_bits_to_fraction(bits: int) -> Fraction | None:
    return decode_fp32(bits).exact


def fp32_add_rne_bits(a_bits: int, b_bits: int) -> int:
    a = decode_fp32(a_bits)
    b = decode_fp32(b_bits)
    if a.is_nan or b.is_nan:
        return FP32_CANONICAL_QNAN
    if a.is_inf and b.is_inf:
        if a.sign != b.sign:
            return FP32_CANONICAL_QNAN
        return FP32_NEG_INF if a.sign else FP32_POS_INF
    if a.is_inf:
        return FP32_NEG_INF if a.sign else FP32_POS_INF
    if b.is_inf:
        return FP32_NEG_INF if b.sign else FP32_POS_INF
    if a.is_zero and b.is_zero:
        return FP32_NEG_ZERO if a.sign and b.sign else FP32_POS_ZERO
    a_value = a.exact
    b_value = b.exact
    assert a_value is not None and b_value is not None
    return fraction_to_fp32_bits(a_value + b_value)


def signed_int_scaled_to_fp32_bits(signed_sum: int, scale_sum: int, invalid_nan: bool = False) -> int:
    if invalid_nan:
        return FP32_CANONICAL_QNAN
    return fraction_to_fp32_bits(Fraction(signed_sum) * _pow2(scale_sum - 272))


def fp32_ordered_key(bits: int) -> int:
    bits &= 0xFFFFFFFF
    if bits & 0x80000000:
        return (~bits) & 0xFFFFFFFF
    return bits | 0x80000000


def ulp_distance(a_bits: int, b_bits: int) -> int:
    a = decode_fp32(a_bits)
    b = decode_fp32(b_bits)
    if a.is_nan or b.is_nan:
        return 0 if a.is_nan and b.is_nan else 2**32
    return abs(fp32_ordered_key(a_bits) - fp32_ordered_key(b_bits))
