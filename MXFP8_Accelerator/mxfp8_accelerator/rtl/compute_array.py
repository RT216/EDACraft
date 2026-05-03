from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Const  # noqa: E402

from .llmt_unit import LLMTUnit
from .params import ARRAY_COLS, FP32_FLAGS_W, MX_BLOCK_W


class MXFP8ComputeArray16(Module):
    def __init__(self, ctx_w: int = 3, name: str = "MXFP8ComputeArray16"):
        super().__init__(name)
        self.ctx_w = ctx_w
        self.clk = Input(1, "clk")
        self.rst_n = Input(1, "rst_n")
        self.i_valid = Input(1, "i_valid")
        self.i_ready = Output(1, "i_ready")
        self.ctx_id = Input(ctx_w, "ctx_id")
        self.first_block = Input(1, "first_block")
        self.last_block = Input(1, "last_block")
        self.a_block = Input(MX_BLOCK_W, "a_block")
        self.w_blocks_flat = Input(ARRAY_COLS * MX_BLOCK_W, "w_blocks_flat")
        self.o_ready = Input(1, "o_ready")
        self.o_valid_mask = Output(ARRAY_COLS, "o_valid_mask")
        self.o_ctx_id = Output(ctx_w, "o_ctx_id")
        self.results_flat = Output(ARRAY_COLS * 32, "results_flat")
        self.flags_flat = Output(ARRAY_COLS * FP32_FLAGS_W, "flags_flat")

        ready_all = Const(1, 1)
        for col in range(ARRAY_COLS):
            llmt = LLMTUnit(ctx_w=ctx_w, name=f"llmt_{col}")
            setattr(self, f"llmt_{col}", llmt)
            llmt.clk <<= self.clk
            llmt.rst_n <<= self.rst_n
            llmt.i_valid <<= self.i_valid
            llmt.ctx_id <<= self.ctx_id
            llmt.first_block <<= self.first_block
            llmt.last_block <<= self.last_block
            llmt.a_block <<= self.a_block
            llmt.w_block <<= self.w_blocks_flat[(col + 1) * MX_BLOCK_W - 1:col * MX_BLOCK_W]
            llmt.o_ready <<= self.o_ready
            self.o_valid_mask[col] <<= llmt.o_valid
            self.results_flat[(col + 1) * 32 - 1:col * 32] <<= llmt.result_fp32
            self.flags_flat[(col + 1) * FP32_FLAGS_W - 1:col * FP32_FLAGS_W] <<= llmt.flags
            ready_all = ready_all & llmt.i_ready
        self.i_ready <<= ready_all
        self.o_ctx_id <<= self.ctx_id
