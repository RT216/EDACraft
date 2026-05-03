from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Reg, Const, Mux, Cat  # noqa: E402
from rtlgen.logic import If, Else  # noqa: E402

from .params import BLOCK_SUM_W, FP32_CANONICAL_QNAN, FP32_NEG_INF, FP32_POS_INF


class SignedIntToFP32RNE(Module):
    def __init__(self, name: str = "SignedIntToFP32RNE"):
        super().__init__(name)
        self.signed_sum = Input(BLOCK_SUM_W, "signed_sum")
        self.scale_sum = Input(9, "scale_sum")
        self.invalid_nan = Input(1, "invalid_nan")
        self.fp32 = Output(32, "fp32")
        self.flags = Output(5, "flags")

        @self.comb
        def logic():
            sign = self.signed_sum[BLOCK_SUM_W - 1]
            abs_sum = Mux(sign, (Const(0, BLOCK_SUM_W) - self.signed_sum)[BLOCK_SUM_W - 1:0], self.signed_sum)
            zero = abs_sum == Const(0, BLOCK_SUM_W)

            msb = Const(0, 6)
            for bit_idx in range(BLOCK_SUM_W):
                msb = Mux(abs_sum[bit_idx], Const(bit_idx, 6), msb)

            sum_plus = Cat(Const(0, 1), self.scale_sum) + Cat(Const(0, 4), msb)
            normal_pre = (sum_plus >= Const(146, 10)) & (sum_plus < Const(400, 10))
            overflow_pre = sum_plus >= Const(400, 10)
            biased_exp = sum_plus - Const(145, 10)

            right_shift = Mux(msb > Const(23, 6), msb - Const(23, 6), Const(0, 6))
            left_shift = Mux(msb < Const(23, 6), Const(23, 6) - msb, Const(0, 6))
            norm_shifted = Mux(msb > Const(23, 6), abs_sum >> right_shift, abs_sum << left_shift)
            norm_sig = norm_shifted[23:0]
            norm_guard = Const(0, 1)
            norm_sticky = Const(0, 1)
            for bit_idx in range(BLOCK_SUM_W):
                norm_guard = Mux(right_shift == Const(bit_idx + 1, 6), abs_sum[bit_idx], norm_guard)
                norm_sticky = norm_sticky | (abs_sum[bit_idx] & (right_shift > Const(bit_idx + 1, 6)))
            norm_inc = norm_guard & (norm_sticky | norm_sig[0])
            norm_rounded = Cat(Const(0, 1), norm_sig) + Cat(Const(0, 24), norm_inc)
            norm_carry = norm_rounded[24]
            norm_exp_rounded = biased_exp + Cat(Const(0, 9), norm_carry)
            norm_overflow = norm_exp_rounded >= Const(255, 10)
            norm_frac = Mux(norm_carry, Const(0, 23), norm_rounded[22:0])
            normal_fp32 = Cat(sign, norm_exp_rounded[7:0], norm_frac)

            sub_right = Mux(self.scale_sum < Const(123, 9), Const(123, 9) - self.scale_sum, Const(0, 9))
            sub_left = Mux(self.scale_sum >= Const(123, 9), self.scale_sum - Const(123, 9), Const(0, 9))
            sub_shifted = Mux(self.scale_sum < Const(123, 9), abs_sum >> sub_right, abs_sum << sub_left)
            sub_frac_base = sub_shifted[22:0]
            sub_guard = Const(0, 1)
            sub_sticky = Const(0, 1)
            for bit_idx in range(BLOCK_SUM_W):
                sub_guard = Mux(sub_right == Const(bit_idx + 1, 9), abs_sum[bit_idx], sub_guard)
                sub_sticky = sub_sticky | (abs_sum[bit_idx] & (sub_right > Const(bit_idx + 1, 9)))
            sub_inc = sub_guard & (sub_sticky | sub_frac_base[0])
            sub_rounded = Cat(Const(0, 1), sub_frac_base) + Cat(Const(0, 23), sub_inc)
            sub_carry_to_normal = sub_rounded[23]
            subnormal_fp32 = Mux(
                sub_carry_to_normal,
                Cat(sign, Const(1, 8), Const(0, 23)),
                Cat(sign, Const(0, 8), sub_rounded[22:0]),
            )

            inf = Mux(sign, Const(FP32_NEG_INF, 32), Const(FP32_POS_INF, 32))
            finite_fp32 = Mux(overflow_pre | (normal_pre & norm_overflow), inf, Mux(normal_pre, normal_fp32, subnormal_fp32))
            self.fp32 <<= Mux(self.invalid_nan, Const(FP32_CANONICAL_QNAN, 32), Mux(zero, Const(0, 32), finite_fp32))
            self.flags <<= Mux(
                self.invalid_nan,
                Const(0b10000, 5),
                Mux(overflow_pre | (normal_pre & norm_overflow), Const(0b01010, 5), Const(0, 5)),
            )


class FP32AddCore(Module):
    def __init__(self, name: str = "FP32AddCore"):
        super().__init__(name)
        self.a = Input(32, "a")
        self.b = Input(32, "b")
        self.result = Output(32, "result")
        self.flags = Output(5, "flags")
        self.conv = SignedIntToFP32RNE("u_add_conv")

        @self.comb
        def comb_logic():
            a_sign = self.a[31]
            b_sign = self.b[31]
            a_exp = self.a[30:23]
            b_exp = self.b[30:23]
            a_frac = self.a[22:0]
            b_frac = self.b[22:0]
            a_nan = (a_exp == Const(0xFF, 8)) & (a_frac != Const(0, 23))
            b_nan = (b_exp == Const(0xFF, 8)) & (b_frac != Const(0, 23))
            a_inf = (a_exp == Const(0xFF, 8)) & (a_frac == Const(0, 23))
            b_inf = (b_exp == Const(0xFF, 8)) & (b_frac == Const(0, 23))
            a_zero = (a_exp == Const(0, 8)) & (a_frac == Const(0, 23))
            b_zero = (b_exp == Const(0, 8)) & (b_frac == Const(0, 23))

            a_eff_exp = Mux(a_exp == Const(0, 8), Const(1, 8), a_exp)
            b_eff_exp = Mux(b_exp == Const(0, 8), Const(1, 8), b_exp)
            a_mant = Mux(a_zero, Const(0, 24), Mux(a_exp == Const(0, 8), Cat(Const(0, 1), a_frac), Cat(Const(1, 1), a_frac)))
            b_mant = Mux(b_zero, Const(0, 24), Mux(b_exp == Const(0, 8), Cat(Const(0, 1), b_frac), Cat(Const(1, 1), b_frac)))

            a_bigger = (a_eff_exp > b_eff_exp) | ((a_eff_exp == b_eff_exp) & (a_mant >= b_mant))
            big_sign = Mux(a_bigger, a_sign, b_sign)
            small_sign = Mux(a_bigger, b_sign, a_sign)
            big_exp = Mux(a_bigger, a_eff_exp, b_eff_exp)
            small_exp = Mux(a_bigger, b_eff_exp, a_eff_exp)
            big_mant = Mux(a_bigger, a_mant, b_mant)
            small_mant = Mux(a_bigger, b_mant, a_mant)
            exp_diff = big_exp - small_exp

            big_ext = Cat(Const(0, BLOCK_SUM_W - 27), big_mant, Const(0, 3))
            small_ext = Cat(Const(0, BLOCK_SUM_W - 27), small_mant, Const(0, 3))
            small_shifted = small_ext >> exp_diff
            small_sticky = Const(0, 1)
            for bit_idx in range(BLOCK_SUM_W):
                small_sticky = small_sticky | (small_ext[bit_idx] & (exp_diff > Const(bit_idx, 8)))
            small_aligned = small_shifted | Cat(Const(0, BLOCK_SUM_W - 1), small_sticky)

            same_sign = big_sign == small_sign
            finite_mag = Mux(same_sign, big_ext + small_aligned, big_ext - small_aligned)
            finite_signed = Mux(big_sign, (Const(0, BLOCK_SUM_W) - finite_mag)[BLOCK_SUM_W - 1:0], finite_mag)
            finite_scale = Cat(Const(0, 1), big_exp) + Const(119, 9)
            self.conv.signed_sum <<= finite_signed
            self.conv.scale_sum <<= finite_scale
            self.conv.invalid_nan <<= Const(0, 1)

            invalid = a_nan | b_nan | (a_inf & b_inf & (a_sign != b_sign))
            inf_sign = Mux(a_inf, a_sign, b_sign)
            inf_result = Mux(inf_sign, Const(FP32_NEG_INF, 32), Const(FP32_POS_INF, 32))
            zero_result = Mux(a_zero & b_zero & a_sign & b_sign, Const(0x80000000, 32), Const(0, 32))
            self.result <<= Mux(invalid, Const(FP32_CANONICAL_QNAN, 32), Mux(a_inf | b_inf, inf_result, Mux(a_zero & b_zero, zero_result, self.conv.fp32)))
            self.flags <<= Mux(invalid, Const(0b10000, 5), Mux(a_inf | b_inf, Const(0, 5), self.conv.flags))


class FP32AdderRNE(Module):
    def __init__(self, name: str = "FP32AdderRNE"):
        super().__init__(name)
        self.clk = Input(1, "clk")
        self.rst_n = Input(1, "rst_n")
        self.i_valid = Input(1, "i_valid")
        self.i_ready = Output(1, "i_ready")
        self.a = Input(32, "a")
        self.b = Input(32, "b")
        self.o_valid = Output(1, "o_valid")
        self.o_ready = Input(1, "o_ready")
        self.result = Output(32, "result")
        self.flags = Output(5, "flags")

        self.valid_r = Reg(1, "valid_r")
        self.result_r = Reg(32, "result_r")
        self.flags_r = Reg(5, "flags_r")
        self.core = FP32AddCore("u_add_core")
        self.core.a <<= self.a
        self.core.b <<= self.b

        @self.comb
        def comb_logic():
            self.i_ready <<= ~self.valid_r | self.o_ready
            self.o_valid <<= self.valid_r
            self.result <<= self.result_r
            self.flags <<= self.flags_r

        @self.seq(self.clk, self.rst_n, reset_async=True, reset_active_low=True)
        def seq_logic():
            with If(self.rst_n == Const(0, 1)):
                self.valid_r <<= Const(0, 1)
                self.result_r <<= Const(0, 32)
                self.flags_r <<= Const(0, 5)
            with Else():
                with If(self.i_ready):
                    self.valid_r <<= self.i_valid
                    with If(self.i_valid):
                        self.result_r <<= self.core.result
                        self.flags_r <<= self.core.flags
