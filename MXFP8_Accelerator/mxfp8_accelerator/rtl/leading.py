from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Const, Mux  # noqa: E402


class LeadingOneDetector(Module):
    def __init__(self, width: int, name: str | None = None):
        super().__init__(name or f"LeadingOneDetector{width}")
        if width <= 0:
            raise ValueError("width must be positive")
        idx_w = max(1, (width - 1).bit_length())
        self.value = Input(width, "value")
        self.valid = Output(1, "valid")
        self.index = Output(idx_w, "index")

        @self.comb
        def logic():
            self.valid <<= self.value != Const(0, width)
            result = Const(0, idx_w)
            for idx in range(width):
                bit_idx = width - 1 - idx
                result = Mux(self.value[bit_idx], Const(bit_idx, idx_w), result)
            self.index <<= result
