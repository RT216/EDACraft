from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Iterable, Sequence

MX_BLOCK_SIZE = 32
MX_ELEM_W = 8
MX_SCALE_W = 8
MX_BLOCK_W = MX_SCALE_W + MX_BLOCK_SIZE * MX_ELEM_W
E4M3_BIAS = 7
E8M0_BIAS = 127
E8M0_NAN = 0xFF
E4M3_CANONICAL_NAN = 0x7F
E4M3_MAX_POS = 0x7E
E4M3_MAX_NEG = 0xFE


@dataclass(frozen=True)
class E4M3Decoded:
    bits: int
    sign: int
    exp: int
    mant: int
    sig: int
    eff_exp: int
    is_zero: bool
    is_nan: bool

    @property
    def exact(self) -> Fraction | None:
        if self.is_nan:
            return None
        if self.is_zero:
            return Fraction(0)
        magnitude = Fraction(self.sig) * Fraction(2) ** (self.eff_exp - 10)
        return -magnitude if self.sign else magnitude

    @property
    def as_float(self) -> float:
        exact = self.exact
        return math.nan if exact is None else float(exact)


@dataclass(frozen=True)
class E8M0Decoded:
    bits: int
    is_nan: bool
    exponent: int | None

    @property
    def as_float(self) -> float:
        if self.is_nan:
            return math.nan
        assert self.exponent is not None
        return math.ldexp(1.0, self.exponent)


def decode_e4m3_components(bits: int) -> E4M3Decoded:
    bits &= 0xFF
    sign = (bits >> 7) & 0x1
    exp = (bits >> 3) & 0xF
    mant = bits & 0x7
    is_zero = exp == 0 and mant == 0
    is_nan = exp == 0xF and mant == 0x7
    sig = mant if exp == 0 else 0x8 | mant
    eff_exp = 1 if exp == 0 else exp
    if is_zero:
        sig = 0
    return E4M3Decoded(bits, sign, exp, mant, sig, eff_exp, is_zero, is_nan)


def decode_e4m3_exact(bits: int) -> Fraction | None:
    return decode_e4m3_components(bits).exact


def decode_e4m3_float(bits: int) -> float:
    return decode_e4m3_components(bits).as_float


def decode_e8m0(bits: int) -> E8M0Decoded:
    bits &= 0xFF
    if bits == E8M0_NAN:
        return E8M0Decoded(bits, True, None)
    return E8M0Decoded(bits, False, bits - E8M0_BIAS)


def encode_e8m0_from_exp(exponent: int) -> int:
    biased = exponent + E8M0_BIAS
    if not 0 <= biased <= 0xFE:
        raise ValueError(f"E8M0 exponent {exponent} is outside finite range [-127, 127]")
    return biased


def _to_fraction(value: float | int | Fraction) -> Fraction | None:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if math.isnan(value):
        return None
    if math.isinf(value):
        return None
    return Fraction.from_float(float(value))


def finite_e4m3_codebook() -> list[tuple[int, Fraction]]:
    values: list[tuple[int, Fraction]] = []
    for bits in range(256):
        decoded = decode_e4m3_components(bits)
        if decoded.is_nan:
            continue
        exact = decoded.exact
        assert exact is not None
        values.append((bits, exact))
    return values


def encode_e4m3_rne_saturate(value: float | int | Fraction) -> int:
    if isinstance(value, float) and math.isnan(value):
        return E4M3_CANONICAL_NAN
    if isinstance(value, float) and math.isinf(value):
        return E4M3_MAX_NEG if value < 0 else E4M3_MAX_POS
    target = _to_fraction(value)
    if target is None:
        return E4M3_CANONICAL_NAN

    max_pos = decode_e4m3_exact(E4M3_MAX_POS)
    max_neg = decode_e4m3_exact(E4M3_MAX_NEG)
    assert max_pos is not None and max_neg is not None
    if target >= max_pos:
        return E4M3_MAX_POS
    if target <= max_neg:
        return E4M3_MAX_NEG

    best_bits = 0
    best_dist: Fraction | None = None
    for bits, exact in finite_e4m3_codebook():
        dist = abs(target - exact)
        if best_dist is None or dist < best_dist:
            best_bits = bits
            best_dist = dist
        elif dist == best_dist:
            if (bits & 1) == 0 and (best_bits & 1) == 1:
                best_bits = bits
            elif (bits & 1) == (best_bits & 1) and bits < best_bits:
                best_bits = bits
    return best_bits


def choose_mxfp8_scale(values: Sequence[float | int | Fraction]) -> int:
    max_abs = 0.0
    for value in values:
        if isinstance(value, Fraction):
            current = float(abs(value))
        else:
            current = abs(float(value))
        if math.isnan(current):
            return E8M0_NAN
        max_abs = max(max_abs, current)
    if max_abs == 0.0:
        return encode_e8m0_from_exp(0)
    exponent = math.floor(math.log2(max_abs)) - 8
    exponent = max(-127, min(127, exponent))
    return encode_e8m0_from_exp(exponent)


def _scale_value_for_element(value: float | int | Fraction, inv_scale_exp: int) -> float | Fraction:
    if isinstance(value, Fraction):
        return value * Fraction(2) ** inv_scale_exp
    return math.ldexp(float(value), inv_scale_exp)


def quantize_block(values: Sequence[float | int | Fraction], scale: int | None = None) -> int:
    if len(values) != MX_BLOCK_SIZE:
        raise ValueError(f"MXFP8 block requires {MX_BLOCK_SIZE} elements")
    scale_bits = choose_mxfp8_scale(values) if scale is None else scale & 0xFF
    scale_dec = decode_e8m0(scale_bits)
    packed = scale_bits << (MX_BLOCK_SIZE * MX_ELEM_W)
    if scale_dec.is_nan:
        elem_bits = [E4M3_CANONICAL_NAN] * MX_BLOCK_SIZE
    else:
        assert scale_dec.exponent is not None
        inv_scale_exp = -scale_dec.exponent
        elem_bits = [encode_e4m3_rne_saturate(_scale_value_for_element(v, inv_scale_exp)) for v in values]
    for idx, bits in enumerate(elem_bits):
        packed |= (bits & 0xFF) << (idx * MX_ELEM_W)
    return packed


def pack_block(scale_bits: int, elements: Sequence[int]) -> int:
    if len(elements) != MX_BLOCK_SIZE:
        raise ValueError(f"MXFP8 block requires {MX_BLOCK_SIZE} elements")
    block = (scale_bits & 0xFF) << (MX_BLOCK_SIZE * MX_ELEM_W)
    for idx, elem in enumerate(elements):
        block |= (elem & 0xFF) << (idx * MX_ELEM_W)
    return block


def unpack_block(block: int) -> tuple[int, list[int]]:
    scale = (block >> (MX_BLOCK_SIZE * MX_ELEM_W)) & 0xFF
    elements = [(block >> (idx * MX_ELEM_W)) & 0xFF for idx in range(MX_BLOCK_SIZE)]
    return scale, elements


def decode_block_exact(block: int) -> list[Fraction | None]:
    scale_bits, elements = unpack_block(block)
    scale = decode_e8m0(scale_bits)
    if scale.is_nan:
        return [None] * MX_BLOCK_SIZE
    assert scale.exponent is not None
    decoded: list[Fraction | None] = []
    for elem in elements:
        value = decode_e4m3_exact(elem)
        decoded.append(None if value is None else value * Fraction(2) ** scale.exponent)
    return decoded


def decoded_block_floats(block: int) -> list[float]:
    values = decode_block_exact(block)
    return [math.nan if value is None else float(value) for value in values]


def iter_blocks(elements: Iterable[int], scales: Iterable[int]) -> list[int]:
    elems = list(elements)
    scale_list = list(scales)
    if len(elems) % MX_BLOCK_SIZE != 0:
        raise ValueError("element count must be a multiple of 32")
    if len(scale_list) != len(elems) // MX_BLOCK_SIZE:
        raise ValueError("scale count must match number of 32-element blocks")
    return [pack_block(scale_list[i], elems[i * MX_BLOCK_SIZE:(i + 1) * MX_BLOCK_SIZE]) for i in range(len(scale_list))]
