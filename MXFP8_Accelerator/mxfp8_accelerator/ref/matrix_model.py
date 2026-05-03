from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Iterator, Sequence

from .golden_dot import dot4096_mxfp8_fp32_accum

MATRIX_DIM = 4096
MX_BLOCK_SIZE = 32
ARRAY_COLS = 16
K_BLOCKS = MATRIX_DIM // MX_BLOCK_SIZE
COL_TILES = MATRIX_DIM // ARRAY_COLS


@dataclass(frozen=True)
class ScheduleIssue:
    row: int
    col_tile: int
    k_block: int
    ctx_id: int
    first_block: bool
    last_block: bool


def iter_4096_schedule(contexts: int = 8) -> Iterator[ScheduleIssue]:
    if contexts <= 0:
        raise ValueError("contexts must be positive")
    for col_tile in range(COL_TILES):
        for row_group in range(0, MATRIX_DIM, contexts):
            for k_block in range(K_BLOCKS):
                for ctx in range(contexts):
                    row = row_group + ctx
                    if row >= MATRIX_DIM:
                        continue
                    yield ScheduleIssue(
                        row=row,
                        col_tile=col_tile,
                        k_block=k_block,
                        ctx_id=ctx,
                        first_block=k_block == 0,
                        last_block=k_block == K_BLOCKS - 1,
                    )


def expected_output_count() -> int:
    return MATRIX_DIM * COL_TILES * ARRAY_COLS


def sampled_rows() -> tuple[int, ...]:
    return (0, 1, 2, 3, 17, 255, 1024, 2047, 4095)


def sampled_col_tiles() -> tuple[int, ...]:
    return (0, 1, 17, 127, 255)


def compute_sampled_outputs(
    a_by_row: dict[int, Sequence[int]],
    w_by_col_tile: dict[int, Sequence[Sequence[int]]],
    rows: Iterable[int] = sampled_rows(),
    col_tiles: Iterable[int] = sampled_col_tiles(),
) -> dict[tuple[int, int, int], int]:
    outputs: dict[tuple[int, int, int], int] = {}
    for row in rows:
        a_blocks = a_by_row[row]
        for col_tile in col_tiles:
            weights = w_by_col_tile[col_tile]
            if len(weights) != ARRAY_COLS:
                raise ValueError("each column tile must contain 16 weight block vectors")
            for col_offset, b_blocks in enumerate(weights):
                outputs[(row, col_tile, col_offset)] = dot4096_mxfp8_fp32_accum(a_blocks, b_blocks)
    return outputs
