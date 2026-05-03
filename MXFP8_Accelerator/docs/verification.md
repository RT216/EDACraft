# 验证设计说明

## 验证目标

本阶段验证目标是：

1. 验证 MXFP8 格式边界条件。
2. 验证黄金模型与 RTL 数值核心一致。
3. 验证 4096-point MAC accuracy。
4. 验证 4096x4096 调度规模覆盖。
5. 验证当前 RTLCraft Python DSL 顶层可生成下游 artifacts。

验证代码位于：

```text
mxfp8_accelerator/verify/
```

## 测试文件

| 文件 | 覆盖内容 |
|---|---|
| `test_format_decode.py` | E4M3/E8M0 directed decode、E4M3 RNE encode、block pack roundtrip |
| `test_block_dot.py` | 黄金模型 block dot、FP32 reference add、4096-point reference dot |
| `test_rtl_sim.py` | RTLCraft Simulator 验证 E4M3/E8M0 decode RTL、block-dot RTL directed/random case |
| `test_fp32_rtl.py` | `SignedIntToFP32RNE` 和 `FP32AdderRNE` RTL directed test |
| `test_llmt_unit.py` | LLMT 单 block debug output 和 4-block feedback accumulation |
| `test_controller.py` | stream controller 初始 issue、context/k_block 递进、顶层生成结构 |
| `test_matrix_4096_sampled.py` | 4096x4096 schedule count、first/last block count、output count |
| `test_accuracy_4096_mac.py` | random 4096-point MAC accuracy 与 DeepSeek 2% 上下文比较 |

## 格式边界验证

`test_format_decode.py` 覆盖：

- `0x00` / `0x80`：signed zero。
- `0x01` / `0x81`：±min subnormal。
- `0x07`：max subnormal。
- `0x08`：min normal。
- `0x7E` / `0xFE`：±448。
- `0x7F` / `0xFF`：NaN。
- E8M0 `0x00`、`0x7F`、`0x80`、`0xFE`、`0xFF`。

## Block-dot 验证

`test_block_dot.py` 覆盖：

- scale=1、element=1 的 32-lane dot。
- 正负交替 cancellation。
- NaN propagation。
- FP32 reference add。
- 128 个 block 组成的 4096-point dot。

`test_rtl_sim.py` 进一步用 RTLCraft Simulator 验证：

- RTL decode outputs 与 Python reference 完全一致。
- RTL block dot 的 `signed_sum`、`scale_sum`、`invalid_nan`、`exact_zero` 与 `block_dot_exact()` 一致。
- 32 个 random finite block case。

## FP32 RTL 验证

`test_fp32_rtl.py` directed case 包括：

- `0`。
- `1.0`、`-1.0`。
- `32.0`。
- subnormal/小数值路径。
- FP32 add：`1+1`、`1.5+(-0.5)`、`4096+32`、`1+2^-24`。

这些测试对比 `ref/fp32_bits.py` 中 bit-level RNE reference。

## LLMT 验证

`test_llmt_unit.py` 覆盖：

- 单 block debug output：`block_fp32` 等于黄金模型 block result。
- 4 个 block feedback accumulation：验证 LLMT pipeline 能把多个 block 结果累加为 FP32 output。

当前这不是完整 128-block exhaustive RTL 测试，但已证明多 block feedback path 可以工作。

## 4096x4096 schedule 验证

`test_matrix_4096_sampled.py` 不对完整 dense GEMM 做 RTL datapath 仿真，因为：

```text
4096 * 4096 * 4096 ≈ 68.7 billion element products
```

这在 Python AST 仿真中不现实。因此本阶段采用 schedule coverage：

```text
issues = MATRIX_DIM * COL_TILES * K_BLOCKS
       = 4096 * 256 * 128
```

并检查：

- 所有 4096 行被访问。
- 所有 256 个 16-column tile 被访问。
- 每个 output dot 有 first block 和 last block。
- output count = `4096 * 256 * 16 = 16,777,216`。

## Accuracy 验证

`test_accuracy_4096_mac.py` 构造 random 4096-element MXFP8 vector pair：

1. 每 32 个元素 quantize 成一个 MXFP8 block。
2. 用 `dot4096_mxfp8_fp32_accum()` 得到 RTL-equivalent FP32 accumulation。
3. 用 exact decoded value 再转换到 FP32 作为 reference。
4. 检查 relative error。

`run_sampled_4096.py` 当前输出：

```text
samples=64 max_rel=2.57198e-05 mean_rel=8.70301e-07 p99_rel=1.12091e-05 max_abs=3.05176e-05 max_ulp=320
```

这显著低于 DeepSeek-V3 章节 3.3.2 提到的低精度累加接近 2% 最大相对误差背景值。

## 运行方式

所有 Python 命令使用 `uv`：

```bash
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator pytest -q
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator pytest -q mxfp8_accelerator/verify/test_rtl_sim.py
uv run --directory /home/rich_tang/Documents/EDACraft/MXFP8_Accelerator pytest -q mxfp8_accelerator/verify/test_fp32_rtl.py
```

## 本阶段测试结果

```text
23 passed
```

## 未覆盖项

- 未运行外部 Verilog simulator。
- 未跑 gate-level 或 post-synthesis simulation。
- UVM/cocotb scaffold 尚未接入完整 scoreboard 和 coverage bins。
- full-rate multi-context throughput 仍需更长序列和外部 RTL 仿真闭合。
