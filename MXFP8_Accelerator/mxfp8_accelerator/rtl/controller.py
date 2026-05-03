from __future__ import annotations

import sys
from pathlib import Path

RTLCRAFT_ROOT = Path(__file__).resolve().parents[3] / "RTLCraft"
if str(RTLCRAFT_ROOT) not in sys.path:
    sys.path.insert(0, str(RTLCRAFT_ROOT))

from rtlgen import Module, Input, Output, Reg, Const, Mux  # noqa: E402

from .params import COL_TILES_4096, K_BLOCKS_4096, MATRIX_DIM_4096


class MXFP8StreamController(Module):
    def __init__(self, ctx_w: int = 3, contexts: int = 8, name: str = "MXFP8StreamController"):
        super().__init__(name)
        self.ctx_w = ctx_w
        self.contexts = contexts
        self.clk = Input(1, "clk")
        self.rst_n = Input(1, "rst_n")
        self.start = Input(1, "start")
        self.issue_ready = Input(1, "issue_ready")
        self.issue_valid = Output(1, "issue_valid")
        self.ctx_id = Output(ctx_w, "ctx_id")
        self.first_block = Output(1, "first_block")
        self.last_block = Output(1, "last_block")
        self.row = Output(12, "row")
        self.col_tile = Output(8, "col_tile")
        self.k_block = Output(7, "k_block")
        self.done = Output(1, "done")

        self.running_r = Reg(1, "running_r")
        self.row_r = Reg(12, "row_r")
        self.col_tile_r = Reg(8, "col_tile_r")
        self.k_block_r = Reg(7, "k_block_r")
        self.ctx_r = Reg(ctx_w, "ctx_r")
        self.done_r = Reg(1, "done_r")

        @self.comb
        def comb_logic():
            self.issue_valid <<= self.running_r
            self.ctx_id <<= self.ctx_r
            self.first_block <<= self.k_block_r == Const(0, 7)
            self.last_block <<= self.k_block_r == Const(K_BLOCKS_4096 - 1, 7)
            self.row <<= self.row_r
            self.col_tile <<= self.col_tile_r
            self.k_block <<= self.k_block_r
            self.done <<= self.done_r

        @self.seq(self.clk, self.rst_n, reset_async=True, reset_active_low=True)
        def seq_logic():
            self.running_r <<= Const(0, 1)
            self.row_r <<= Const(0, 12)
            self.col_tile_r <<= Const(0, 8)
            self.k_block_r <<= Const(0, 7)
            self.ctx_r <<= Const(0, ctx_w)
            self.done_r <<= Const(0, 1)

            self.done_r <<= Const(0, 1)
            self.running_r <<= Mux(self.start, Const(1, 1), self.running_r)
            self.row_r <<= Mux(self.start, Const(0, 12), self.row_r)
            self.col_tile_r <<= Mux(self.start, Const(0, 8), self.col_tile_r)
            self.k_block_r <<= Mux(self.start, Const(0, 7), self.k_block_r)
            self.ctx_r <<= Mux(self.start, Const(0, ctx_w), self.ctx_r)

            fire = self.running_r & self.issue_ready
            ctx_last = self.ctx_r == Const(contexts - 1, ctx_w)
            k_last = self.k_block_r == Const(K_BLOCKS_4096 - 1, 7)
            row_last = self.row_r == Const(MATRIX_DIM_4096 - 1, 12)
            col_last = self.col_tile_r == Const(COL_TILES_4096 - 1, 8)

            self.ctx_r <<= Mux(fire, Mux(ctx_last, Const(0, ctx_w), self.ctx_r + Const(1, ctx_w)), self.ctx_r)
            self.k_block_r <<= Mux(fire & ctx_last, Mux(k_last, Const(0, 7), self.k_block_r + Const(1, 7)), self.k_block_r)
            self.row_r <<= Mux(fire & ctx_last & k_last, Mux(row_last, Const(0, 12), self.row_r + Const(1, 12)), self.row_r)
            self.col_tile_r <<= Mux(fire & ctx_last & k_last & row_last, Mux(col_last, Const(0, 8), self.col_tile_r + Const(1, 8)), self.col_tile_r)
            self.running_r <<= Mux(fire & ctx_last & k_last & row_last & col_last, Const(0, 1), Mux(self.start, Const(1, 1), self.running_r))
            self.done_r <<= fire & ctx_last & k_last & row_last & col_last
