from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output  # noqa: E402


class RoundRNE(Module):
    def __init__(self, name: str = "RoundRNE"):
        super().__init__(name)
        self.guard = Input(1, "guard")
        self.round_bit = Input(1, "round_bit")
        self.sticky = Input(1, "sticky")
        self.lsb = Input(1, "lsb")
        self.increment = Output(1, "increment")

        @self.comb
        def logic():
            self.increment <<= self.guard & (self.round_bit | self.sticky | self.lsb)
