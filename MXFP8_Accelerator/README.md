# MXFP8 Accelerator

Python-first RTLCraft implementation scaffold for an OCP-style MXFP8 LLMT compute array.

## Implemented

- Bit-level Python reference model for:
  - E4M3 decode/encode with subnormals, max finite values, NaN, and round-to-nearest-even quantization.
  - E8M0 scale decode.
  - Packed MXFP8 blocks: `block[263:256]` scale and `block[255:0]` 32 E4M3 elements.
  - Exact 32-element MXFP8 block dot and FP32 round-to-even reference accumulation.
  - 4096-point MAC accuracy reporting and 4096x4096 schedule coverage.
- RTLCraft Python DSL modules for:
  - E4M3/E8M0 format decode.
  - Exact 32-lane MXFP8 block dot.
  - Scaled signed-integer to FP32 conversion.
  - FP32 adder, LLMT unit, 16-column compute array, stream controller, and top-level structure.
- Verification with pytest and RTLCraft Simulator.
- Generated artifacts under `generated/`:
  - RTL from `VerilogEmitter.emit_design`.
  - SV UVM scaffold from `UVMEmitter.emit_full_testbench`.
  - cocotb scaffold from `CocotbEmitter.emit_full_cocotb`.

## Current limitations

- The numerical core is covered at reference-model, decode RTL, block-dot RTL, FP32 RTL directed-test, and multi-block LLMT feedback levels.
- The current accumulator uses a single sequential FP32 feedback path. Multi-context one-block-per-cycle scheduling is structured in the controller but still needs throughput-oriented RTL optimization before claiming sustained full-rate accumulation for every context.
- Generated UVM/cocotb files are scaffolds; no external Verilog simulator was run.
- No synthesis/PPA tool was run.

## Commands

Use `uv` for all Python execution:

```bash
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator pytest -q
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator python -m mxfp8_accelerator.scripts.run_smoke
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator python -m mxfp8_accelerator.scripts.run_sampled_4096
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator python -m mxfp8_accelerator.scripts.generate_artifacts
```

Latest local results from this session:

- `pytest -q`: 23 passed.
- `run_smoke`: generated `MXFP8BlockDot` and `MXFP8AcceleratorTop` RTL.
- `run_sampled_4096`: `samples=64 max_rel=2.57198e-05 mean_rel=8.70301e-07 p99_rel=1.12091e-05 max_abs=3.05176e-05 max_ulp=320`.
