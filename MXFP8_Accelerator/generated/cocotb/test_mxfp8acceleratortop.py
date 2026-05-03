import cocotb
from cocotb.triggers import ClockCycles, Timer
from cocotb.clock import Clock
import random


@cocotb.test()
async def test_mxfp8acceleratortop_random(dut):
    """Random stimulus test for MXFP8AcceleratorTop."""
    # Start clock (10 ns period -> 100 MHz)
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # Reset sequence (active_low)
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)

    # Main stimulus loop
    for _ in range(20):
        await ClockCycles(dut.clk, 1)
        dut.start.value = random.randint(0, (1 << 1) - 1)
        dut.stream_valid.value = random.randint(0, (1 << 1) - 1)
        dut.a_block.value = random.randint(0, (1 << 264) - 1)
        dut.w_blocks_flat.value = random.randint(0, (1 << 4224) - 1)
        dut.o_ready.value = random.randint(0, (1 << 1) - 1)
        # dut.stream_ready.value  # read output
        # dut.o_valid_mask.value  # read output
        # dut.o_ctx_id.value  # read output
        # dut.results_flat.value  # read output
        # dut.flags_flat.value  # read output
        # dut.issue_row.value  # read output
        # dut.issue_col_tile.value  # read output
        # dut.issue_k_block.value  # read output
        # dut.done.value  # read output

    await ClockCycles(dut.clk, 5)
