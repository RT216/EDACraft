from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Const, Mux, Cat  # noqa: E402

from .params import BLOCK_SUM_W, LANE_MAG_W, MX_BLOCK_SIZE, MX_BLOCK_W, MX_ELEM_W


class MXFP8BlockDot(Module):
    def __init__(self, name: str = "MXFP8BlockDot"):
        super().__init__(name)
        self.a_block = Input(MX_BLOCK_W, "a_block")
        self.b_block = Input(MX_BLOCK_W, "b_block")
        self.signed_sum = Output(BLOCK_SUM_W, "signed_sum")
        self.scale_sum = Output(9, "scale_sum")
        self.invalid_nan = Output(1, "invalid_nan")
        self.exact_zero = Output(1, "exact_zero")

        @self.comb
        def logic():
            a_scale = self.a_block[MX_BLOCK_W - 1:MX_BLOCK_W - 8]
            b_scale = self.b_block[MX_BLOCK_W - 1:MX_BLOCK_W - 8]
            self.scale_sum <<= a_scale + b_scale

            nan = (a_scale == Const(0xFF, 8)) | (b_scale == Const(0xFF, 8))
            total = Const(0, BLOCK_SUM_W)

            for idx in range(MX_BLOCK_SIZE):
                lo = idx * MX_ELEM_W
                a_sign = self.a_block[lo + 7]
                b_sign = self.b_block[lo + 7]
                a_exp = self.a_block[lo + 6:lo + 3]
                b_exp = self.b_block[lo + 6:lo + 3]
                a_mant = self.a_block[lo + 2:lo]
                b_mant = self.b_block[lo + 2:lo]

                a_zero = (a_exp == Const(0, 4)) & (a_mant == Const(0, 3))
                b_zero = (b_exp == Const(0, 4)) & (b_mant == Const(0, 3))
                a_nan = (a_exp == Const(0xF, 4)) & (a_mant == Const(0x7, 3))
                b_nan = (b_exp == Const(0xF, 4)) & (b_mant == Const(0x7, 3))
                nan = nan | a_nan | b_nan

                a_eff = Mux(a_exp == Const(0, 4), Const(1, 4), a_exp)
                b_eff = Mux(b_exp == Const(0, 4), Const(1, 4), b_exp)
                a_sig = Mux(a_zero, Const(0, 4), Mux(a_exp == Const(0, 4), Cat(Const(0, 1), a_mant), Cat(Const(1, 1), a_mant)))
                b_sig = Mux(b_zero, Const(0, 4), Mux(b_exp == Const(0, 4), Cat(Const(0, 1), b_mant), Cat(Const(1, 1), b_mant)))
                product = a_sig * b_sig
                shift = (a_eff + b_eff) - Const(2, 5)
                shifted = (product << shift)[LANE_MAG_W - 1:0]
                magnitude_ext = Cat(Const(0, BLOCK_SUM_W - LANE_MAG_W), shifted)
                signed_lane = Mux(a_sign ^ b_sign, (~magnitude_ext + Const(1, BLOCK_SUM_W))[BLOCK_SUM_W - 1:0], magnitude_ext)
                total = total + Mux(a_zero | b_zero | a_nan | b_nan, Const(0, BLOCK_SUM_W), signed_lane)

            total_trunc = total[BLOCK_SUM_W - 1:0]
            self.invalid_nan <<= nan
            self.signed_sum <<= total_trunc
            self.exact_zero <<= (total_trunc == Const(0, BLOCK_SUM_W)) & (nan == Const(0, 1))
