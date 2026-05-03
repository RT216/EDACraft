from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Const  # noqa: E402

from .accumulator import FP32ContextAccumulator
from .block_dot import MXFP8BlockDot
from .fp32 import SignedIntToFP32RNE
from .params import MX_BLOCK_W


class LLMTUnit(Module):
    def __init__(self, ctx_w: int = 3, name: str = "LLMTUnit"):
        super().__init__(name)
        self.clk = Input(1, "clk")
        self.rst_n = Input(1, "rst_n")
        self.i_valid = Input(1, "i_valid")
        self.i_ready = Output(1, "i_ready")
        self.ctx_id = Input(ctx_w, "ctx_id")
        self.first_block = Input(1, "first_block")
        self.last_block = Input(1, "last_block")
        self.a_block = Input(MX_BLOCK_W, "a_block")
        self.w_block = Input(MX_BLOCK_W, "w_block")
        self.o_valid = Output(1, "o_valid")
        self.o_ready = Input(1, "o_ready")
        self.o_ctx_id = Output(ctx_w, "o_ctx_id")
        self.result_fp32 = Output(32, "result_fp32")
        self.flags = Output(5, "flags")
        self.block_valid = Output(1, "block_valid")
        self.block_fp32 = Output(32, "block_fp32")

        self.dot = MXFP8BlockDot("u_block_dot")
        self.to_fp32 = SignedIntToFP32RNE("u_to_fp32")
        self.acc = FP32ContextAccumulator(ctx_w=ctx_w, name="u_acc")

        self.dot.a_block <<= self.a_block
        self.dot.b_block <<= self.w_block
        self.to_fp32.signed_sum <<= self.dot.signed_sum
        self.to_fp32.scale_sum <<= self.dot.scale_sum
        self.to_fp32.invalid_nan <<= self.dot.invalid_nan

        self.acc.clk <<= self.clk
        self.acc.rst_n <<= self.rst_n
        self.acc.i_valid <<= self.i_valid
        self.i_ready <<= self.acc.i_ready
        self.acc.ctx_id <<= self.ctx_id
        self.acc.first_block <<= self.first_block
        self.acc.last_block <<= self.last_block
        self.acc.block_fp32 <<= self.to_fp32.fp32
        self.acc.block_flags <<= self.to_fp32.flags
        self.acc.o_ready <<= self.o_ready
        self.o_valid <<= self.acc.o_valid
        self.o_ctx_id <<= self.acc.o_ctx_id
        self.result_fp32 <<= self.acc.result_fp32
        self.flags <<= self.acc.flags
        self.block_valid <<= self.i_valid
        self.block_fp32 <<= self.to_fp32.fp32
