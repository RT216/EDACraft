from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output  # noqa: E402

from .compute_array import MXFP8ComputeArray16
from .controller import MXFP8StreamController
from .params import ARRAY_COLS, FP32_FLAGS_W, MX_BLOCK_W


class MXFP8AcceleratorTop(Module):
    def __init__(self, ctx_w: int = 3, name: str = "MXFP8AcceleratorTop"):
        super().__init__(name)
        self.clk = Input(1, "clk")
        self.rst_n = Input(1, "rst_n")
        self.start = Input(1, "start")
        self.stream_valid = Input(1, "stream_valid")
        self.stream_ready = Output(1, "stream_ready")
        self.a_block = Input(MX_BLOCK_W, "a_block")
        self.w_blocks_flat = Input(ARRAY_COLS * MX_BLOCK_W, "w_blocks_flat")
        self.o_ready = Input(1, "o_ready")
        self.o_valid_mask = Output(ARRAY_COLS, "o_valid_mask")
        self.o_ctx_id = Output(ctx_w, "o_ctx_id")
        self.results_flat = Output(ARRAY_COLS * 32, "results_flat")
        self.flags_flat = Output(ARRAY_COLS * FP32_FLAGS_W, "flags_flat")
        self.issue_row = Output(12, "issue_row")
        self.issue_col_tile = Output(8, "issue_col_tile")
        self.issue_k_block = Output(7, "issue_k_block")
        self.done = Output(1, "done")

        self.ctrl = MXFP8StreamController(ctx_w=ctx_w, name="u_ctrl")
        self.array = MXFP8ComputeArray16(ctx_w=ctx_w, name="u_array")

        self.ctrl.clk <<= self.clk
        self.ctrl.rst_n <<= self.rst_n
        self.ctrl.start <<= self.start
        self.ctrl.issue_ready <<= self.stream_valid & self.array.i_ready

        self.array.clk <<= self.clk
        self.array.rst_n <<= self.rst_n
        self.array.i_valid <<= self.stream_valid & self.ctrl.issue_valid
        self.array.ctx_id <<= self.ctrl.ctx_id
        self.array.first_block <<= self.ctrl.first_block
        self.array.last_block <<= self.ctrl.last_block
        self.array.a_block <<= self.a_block
        self.array.w_blocks_flat <<= self.w_blocks_flat
        self.array.o_ready <<= self.o_ready

        self.stream_ready <<= self.ctrl.issue_valid & self.array.i_ready
        self.o_valid_mask <<= self.array.o_valid_mask
        self.o_ctx_id <<= self.array.o_ctx_id
        self.results_flat <<= self.array.results_flat
        self.flags_flat <<= self.array.flags_flat
        self.issue_row <<= self.ctrl.row
        self.issue_col_tile <<= self.ctrl.col_tile
        self.issue_k_block <<= self.ctrl.k_block
        self.done <<= self.ctrl.done
