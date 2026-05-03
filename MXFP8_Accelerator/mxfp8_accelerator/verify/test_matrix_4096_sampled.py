from mxfp8_accelerator.ref.matrix_model import COL_TILES, K_BLOCKS, MATRIX_DIM, expected_output_count, iter_4096_schedule


def test_4096_schedule_counts_outputs():
    issues = 0
    first = 0
    last = 0
    seen_rows = set()
    seen_col_tiles = set()
    for issue in iter_4096_schedule(contexts=8):
        issues += 1
        first += int(issue.first_block)
        last += int(issue.last_block)
        seen_rows.add(issue.row)
        seen_col_tiles.add(issue.col_tile)
    assert issues == MATRIX_DIM * COL_TILES * K_BLOCKS
    assert first == MATRIX_DIM * COL_TILES
    assert last == MATRIX_DIM * COL_TILES
    assert len(seen_rows) == MATRIX_DIM
    assert len(seen_col_tiles) == COL_TILES
    assert expected_output_count() == MATRIX_DIM * COL_TILES * 16
