# Smoke 与 RTL 生成流程说明

## 目标

本阶段提供两个主要脚本：

```text
mxfp8_accelerator/scripts/run_smoke.py
mxfp8_accelerator/scripts/generate_artifacts.py
```

用于快速确认 RTLCraft Python DSL 模块可以被实例化并生成下游文件。

## Smoke 脚本

命令：

```bash
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator python -m mxfp8_accelerator.scripts.run_smoke
```

作用：

1. 实例化 `MXFP8BlockDot`。
2. 实例化 `MXFP8AcceleratorTop`。
3. 使用 `VerilogEmitter().emit_design()` 生成 RTL 字符串。
4. 打印生成 RTL 字符数。

本阶段输出：

```text
MXFP8BlockDot: 84174 generated RTL characters
MXFP8AcceleratorTop: 3289521 generated RTL characters
```

说明：字符数只用于 smoke，不代表面积/PPA。

## Artifact 生成脚本

命令：

```bash
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator python -m mxfp8_accelerator.scripts.generate_artifacts
```

生成内容：

```text
generated/rtl/MXFP8AcceleratorTop.v
generated/uvm/*
generated/cocotb/*
generated/reports/artifact_generation.txt
```

脚本内部执行：

```python
top = MXFP8AcceleratorTop()
verilog = VerilogEmitter().emit_design(top)
uvm_files = UVMEmitter().emit_full_testbench(top)
cocotb_files = CocotbEmitter().emit_full_cocotb(top, [rtl_path])
```

## 生成报告

报告文件：

```text
generated/reports/artifact_generation.txt
```

内容记录：

```text
RTL: generated with VerilogEmitter.emit_design(MXFP8AcceleratorTop)
UVM: generated with UVMEmitter.emit_full_testbench(MXFP8AcceleratorTop)
cocotb: generated with CocotbEmitter.emit_full_cocotb(MXFP8AcceleratorTop)
External simulator: not run by this script
Synthesis/PPA: not run by this script
```

## 为什么生成物放在 generated/

本项目坚持：

```text
Python RTLCraft DSL = 源设计
generated/* = 可再生成 artifact
```

这样可以避免手改 Verilog/SystemVerilog 造成源设计和生成物不一致。

## 当前生成物列表

RTL：

```text
generated/rtl/MXFP8AcceleratorTop.v
```

UVM：

```text
generated/uvm/MXFP8AcceleratorTop_if.sv
generated/uvm/MXFP8AcceleratorTop_pkg.sv
generated/uvm/MXFP8AcceleratorTop_transaction.sv
generated/uvm/MXFP8AcceleratorTop_sequencer.sv
generated/uvm/MXFP8AcceleratorTop_sequence.sv
generated/uvm/MXFP8AcceleratorTop_driver.sv
generated/uvm/MXFP8AcceleratorTop_monitor.sv
generated/uvm/MXFP8AcceleratorTop_agent.sv
generated/uvm/MXFP8AcceleratorTop_scoreboard.sv
generated/uvm/MXFP8AcceleratorTop_env.sv
generated/uvm/MXFP8AcceleratorTop_test.sv
generated/uvm/tb_top.sv
```

cocotb：

```text
generated/cocotb/Makefile
generated/cocotb/test_mxfp8acceleratortop.py
```

## 注意事项

- `generated/rtl/MXFP8AcceleratorTop.v` 是自动生成文件，不应作为源 RTL 手工维护。
- UVM/cocotb scaffold 需要下一阶段接入真实 stimulus、scoreboard 和 coverage。
- 当前没有运行外部 simulator，因此不能宣称 generated testbench 已仿真通过。
- 当前没有运行 synthesis/PPA，因此不能宣称面积、时序或功耗结果。
