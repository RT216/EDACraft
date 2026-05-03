# UVM / cocotb 框架设计说明

## 目标

本阶段生成 UVM 和 cocotb scaffold，作为后续外部 RTL 仿真与覆盖率验证的起点。生成物位于：

```text
generated/uvm/
generated/cocotb/
```

这些文件由 RTLCraft emitter 从 `MXFP8AcceleratorTop` 自动生成，不是手写验证环境。

## 生成入口

脚本：

```text
mxfp8_accelerator/scripts/generate_artifacts.py
```

使用的 generator：

```python
VerilogEmitter().emit_design(top)
UVMEmitter().emit_full_testbench(top)
CocotbEmitter().emit_full_cocotb(top, [rtl_path])
```

## UVM scaffold

生成目录：

```text
generated/uvm/
```

生成文件包括：

```text
MXFP8AcceleratorTop_if.sv
MXFP8AcceleratorTop_pkg.sv
MXFP8AcceleratorTop_transaction.sv
MXFP8AcceleratorTop_sequencer.sv
MXFP8AcceleratorTop_sequence.sv
MXFP8AcceleratorTop_driver.sv
MXFP8AcceleratorTop_monitor.sv
MXFP8AcceleratorTop_agent.sv
MXFP8AcceleratorTop_scoreboard.sv
MXFP8AcceleratorTop_env.sv
MXFP8AcceleratorTop_test.sv
tb_top.sv
```

当前 UVM scaffold 的作用：

- 根据顶层 port 自动生成 interface。
- 生成 transaction / driver / monitor / agent / env / test 基本结构。
- 为后续手动或生成式接入 scoreboard 留出框架。

当前尚未完成：

- 未实现 MXFP8-aware sequence item 随机约束。
- 未接入 Python 黄金模型作为 scoreboard oracle。
- 未定义 coverage bins：subnormal、max finite、scale NaN、element NaN、first/last block、ctx rollover 等。
- 未运行 VCS/Questa/Xcelium/Icarus 等外部仿真器。

## 建议的 UVM 后续增强

后续可按以下方向扩展：

1. transaction 增加语义字段：
   - `a_block`
   - `w_blocks[16]`
   - `ctx_id`
   - `first_block`
   - `last_block`
2. sequence 增加 directed case：
   - zero block。
   - subnormal block。
   - ±max finite block。
   - cancellation block。
   - random 128-block 4096-point dot。
3. scoreboard：
   - 复用 `mxfp8_accelerator/ref/golden_dot.py` 的逻辑，或导出 test vector/result JSON。
4. coverage：
   - element class coverage。
   - scale class coverage。
   - ctx_id coverage。
   - first/last block transition coverage。

## cocotb scaffold

生成目录：

```text
generated/cocotb/
```

生成文件：

```text
Makefile
test_mxfp8acceleratortop.py
```

当前 cocotb scaffold 的作用：

- 启动 clock。
- 自动识别 reset。
- 对顶层输入生成 random driving 框架。
- 暴露输出读取位置。

当前尚未完成：

- 未接入 MXFP8 block packing helper。
- 未接入 Python 黄金模型 scoreboard。
- 未运行 cocotb 外部仿真。

## 建议的 cocotb 后续增强

1. 把 `mxfp8_accelerator/ref/mxfp8.py` 和 `golden_dot.py` 作为 cocotb Python oracle 直接导入。
2. directed test：
   - 单周期 16-column block dot。
   - 4-block/128-block LLMT accumulation。
   - controller full traversal spot check。
3. random test：
   - 固定 seed 生成可复现 MXFP8 block。
   - 对 16 columns 分别计算 expected FP32 result。
4. 输出 waveform：
   - `i_valid/i_ready`
   - `first_block/last_block`
   - `ctx_id`
   - `o_valid_mask`
   - `results_flat`

## pyUVM 状态

本阶段未生成 pyUVM-transpiled SV，因为当前还没有完整 Python pyUVM test class。目录规划中保留了后续扩展空间：

```text
mxfp8_accelerator/verify/pyuvm_mxfp8.py
```

下一阶段若要补 pyUVM，可先用 Python 黄金模型构造 scoreboard，再用 RTLCraft `PyUVMEmitter` 生成 SV。

## 报告规则

当前仅声明：

- RTL 已由 VerilogEmitter 生成。
- UVM scaffold 已由 UVMEmitter 生成。
- cocotb scaffold 已由 CocotbEmitter 生成。

不声明：

- UVM/cocotb 已外部仿真通过。
- RTL synthesis clean。
- timing/PPA clean。
