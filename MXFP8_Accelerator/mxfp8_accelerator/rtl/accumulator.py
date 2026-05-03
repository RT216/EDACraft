from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Reg, Const, Mux  # noqa: E402
from rtlgen.logic import If, Else  # noqa: E402

from .fp32 import FP32AddCore


class FP32ContextAccumulator(Module):
    def __init__(self, contexts: int = 8, ctx_w: int = 3, name: str = "FP32ContextAccumulator"):
        super().__init__(name)
        self.contexts = contexts
        self.ctx_w = ctx_w
        self.clk = Input(1, "clk")
        self.rst_n = Input(1, "rst_n")
        self.i_valid = Input(1, "i_valid")
        self.i_ready = Output(1, "i_ready")
        self.ctx_id = Input(ctx_w, "ctx_id")
        self.first_block = Input(1, "first_block")
        self.last_block = Input(1, "last_block")
        self.block_fp32 = Input(32, "block_fp32")
        self.block_flags = Input(5, "block_flags")
        self.o_valid = Output(1, "o_valid")
        self.o_ready = Input(1, "o_ready")
        self.o_ctx_id = Output(ctx_w, "o_ctx_id")
        self.result_fp32 = Output(32, "result_fp32")
        self.flags = Output(5, "flags")

        self.acc_r = Reg(32, "acc_r")
        self.flags_r = Reg(5, "flags_r")
        self.out_valid_r = Reg(1, "out_valid_r")
        self.out_ctx_r = Reg(ctx_w, "out_ctx_r")
        self.out_result_r = Reg(32, "out_result_r")
        self.out_flags_r = Reg(5, "out_flags_r")
        self.add_core = FP32AddCore("u_acc_add_core")

        @self.comb
        def comb_logic():
            base_acc = Mux(self.first_block, Const(0, 32), self.acc_r)
            self.add_core.a <<= base_acc
            self.add_core.b <<= self.block_fp32
            self.i_ready <<= (self.out_valid_r == Const(0, 1)) | self.o_ready
            self.o_valid <<= self.out_valid_r
            self.o_ctx_id <<= self.out_ctx_r
            self.result_fp32 <<= self.out_result_r
            self.flags <<= self.out_flags_r

        @self.seq(self.clk, self.rst_n, reset_async=True, reset_active_low=True)
        def seq_logic():
            with If(self.rst_n == Const(0, 1)):
                self.acc_r <<= Const(0, 32)
                self.flags_r <<= Const(0, 5)
                self.out_valid_r <<= Const(0, 1)
                self.out_ctx_r <<= Const(0, ctx_w)
                self.out_result_r <<= Const(0, 32)
                self.out_flags_r <<= Const(0, 5)
            with Else():
                with If(self.out_valid_r & self.o_ready):
                    self.out_valid_r <<= Const(0, 1)
                with If(self.i_valid & self.i_ready):
                    next_flags = self.flags_r | self.block_flags | self.add_core.flags
                    self.acc_r <<= self.add_core.result
                    self.flags_r <<= Mux(self.first_block, self.block_flags | self.add_core.flags, next_flags)
                    with If(self.last_block):
                        self.out_valid_r <<= Const(1, 1)
                        self.out_ctx_r <<= self.ctx_id
                        self.out_result_r <<= self.add_core.result
                        self.out_flags_r <<= Mux(self.first_block, self.block_flags | self.add_core.flags, next_flags)
