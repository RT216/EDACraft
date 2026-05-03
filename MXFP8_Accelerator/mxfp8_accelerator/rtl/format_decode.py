from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Wire, Mux, Const  # noqa: E402


class E4M3Decode(Module):
    def __init__(self, name: str = "E4M3Decode"):
        super().__init__(name)
        self.x = Input(8, "x")
        self.sign = Output(1, "sign")
        self.exp = Output(4, "exp")
        self.mant = Output(3, "mant")
        self.sig = Output(4, "sig")
        self.eff_exp = Output(4, "eff_exp")
        self.is_zero = Output(1, "is_zero")
        self.is_nan = Output(1, "is_nan")

        @self.comb
        def logic():
            self.sign <<= self.x[7]
            self.exp <<= self.x[6:3]
            self.mant <<= self.x[2:0]
            self.is_zero <<= (self.x[6:3] == Const(0, 4)) & (self.x[2:0] == Const(0, 3))
            self.is_nan <<= (self.x[6:3] == Const(0xF, 4)) & (self.x[2:0] == Const(0x7, 3))
            self.eff_exp <<= Mux(self.x[6:3] == Const(0, 4), Const(1, 4), self.x[6:3])
            self.sig <<= Mux(
                (self.x[6:3] == Const(0, 4)) & (self.x[2:0] == Const(0, 3)),
                Const(0, 4),
                Mux(self.x[6:3] == Const(0, 4), self.x[2:0], Const(8, 4) | self.x[2:0]),
            )


class E8M0Decode(Module):
    def __init__(self, name: str = "E8M0Decode"):
        super().__init__(name)
        self.x = Input(8, "x")
        self.is_nan = Output(1, "is_nan")
        self.biased_exp = Output(8, "biased_exp")

        @self.comb
        def logic():
            self.biased_exp <<= self.x
            self.is_nan <<= self.x == Const(0xFF, 8)
