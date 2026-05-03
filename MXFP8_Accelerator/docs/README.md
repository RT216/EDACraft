# MXFP8 Accelerator 阶段文档总览

本文档目录记录当前阶段在 `MXFP8_Accelerator/` 中完成的 Python-first RTLCraft 设计、黄金模型、验证和生成物工作。

## 文档索引

- [RTL 设计说明](rtl_design.md)
- [黄金模型设计说明](golden_model.md)
- [验证设计说明](verification.md)
- [UVM/cocotb 框架说明](uvm_cocotb.md)
- [Smoke 与 RTL 生成流程](smoke_and_generation.md)
- [阶段成果与限制](stage_summary.md)

## 当前工程结构

```text
MXFP8_Accelerator/
  mxfp8_accelerator/
    rtl/       # RTLCraft Python DSL RTL 源码
    ref/       # Python bit-level 黄金模型
    verify/    # pytest + RTLCraft Simulator 验证
    scripts/   # smoke、4096 采样、artifact 生成脚本
  generated/
    rtl/       # VerilogEmitter 生成 RTL
    uvm/       # UVMEmitter 生成 SV UVM scaffold
    cocotb/    # CocotbEmitter 生成 cocotb scaffold
    reports/   # 生成报告
  reference_papers/
  docs/
```

## 设计原则

1. 以 Python/RTLCraft DSL 作为 RTL 唯一源设计，不手写 Verilog/SystemVerilog RTL。
2. 先完成 bit-level 黄金模型，再用 RTLCraft Simulator 验证 RTL 模块。
3. 生成物放在 `generated/` 下，后续需要时可从 Python 源重新生成。
4. 所有 Python 执行统一使用 `uv`。

## 本阶段本地验证结果

- `pytest -q`：23 passed。
- `run_smoke`：可生成 `MXFP8BlockDot` 与 `MXFP8AcceleratorTop` RTL。
- `run_sampled_4096`：`samples=64 max_rel=2.57198e-05 mean_rel=8.70301e-07 p99_rel=1.12091e-05 max_abs=3.05176e-05 max_ulp=320`。
- artifact 生成：已生成 RTL、SV UVM scaffold、cocotb scaffold。

## 明确未完成/未宣称项

- 未运行外部 Verilog/SystemVerilog 仿真器。
- 未运行综合、PPA、STA 或物理设计工具。
- 当前 accumulator 已能通过多 block LLMT RTL 仿真，但持续 full-rate multi-context accumulation 还需要下一阶段做吞吐优化和更完整时序验证。
