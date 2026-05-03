# RTL 设计说明

## 目标

当前 RTL 设计实现一个 OCP MXFP8 风格的 LLMT 计算阵列骨架：

- 一个 MXFP8 block 包含 1 个 E8M0 scale 和 32 个 E4M3 element。
- 一个 LLMT 对一对输入/权重 block 做 32 元素向量内积。
- 16 个 LLMT 组成 32x16 计算阵列：输入 block 广播到 16 个 LLMT，每个 LLMT 接收不同权重 block。
- 顶层提供 stream/controller 结构，用于 4096x4096 矩阵遍历调度。

所有 RTL 源码均在：

```text
mxfp8_accelerator/rtl/
```

## 主要文件

| 文件 | 作用 |
|---|---|
| `params.py` | 全局常量：block size、位宽、阵列列数、4096 配置等 |
| `format_decode.py` | E4M3 和 E8M0 解码模块 |
| `block_dot.py` | 32 lane MXFP8 exact block dot |
| `fp32.py` | scaled signed integer 到 FP32 转换、FP32 add core、FP32 adder wrapper |
| `accumulator.py` | FP32 feedback accumulator |
| `llmt_unit.py` | 单个 LLMT：block dot -> FP32 -> accumulator |
| `compute_array.py` | 16 个 LLMT 组成的计算阵列 |
| `controller.py` | 4096x4096 stream issue controller |
| `top.py` | `MXFP8AcceleratorTop` 顶层连接 |

## Block 编码约定

本阶段定义并统一使用以下 packed layout：

```text
block[263:256] = E8M0 scale
block[255:0]   = 32 packed E4M3 elements
element i      = block[8*i +: 8]
```

OCP 规范不强制物理 layout，因此这里的 layout 是本项目 RTL、黄金模型、测试和 testbench scaffold 的一致约定。

## E4M3 解码

`E4M3Decode` 输出：

- `sign`
- `exp`
- `mant`
- `sig`
- `eff_exp`
- `is_zero`
- `is_nan`

有限值内部表示为：

```text
value = (-1)^sign * sig * 2^(eff_exp - 10)
```

其中：

```text
if exp == 0:
  sig = mant
  eff_exp = 1
else:
  sig = 8 + mant
  eff_exp = exp
```

特殊值：

- `exp == 0, mant == 0`：zero。
- `exp == 15, mant == 7`：NaN。
- E4M3 无 Inf。

## E8M0 解码

`E8M0Decode` 处理：

```text
finite scale byte s != 0xFF -> 2^(s - 127)
0xFF -> NaN scale
```

Block dot 中不直接生成浮点 scale，而是保留 scale byte，并通过指数加法完成缩放。

## 32 lane block dot

`MXFP8BlockDot` 实现 OCP Section 6.1 的核心：

```text
Dot(A, B) = X_A * X_B * sum_i(P_A_i * P_B_i)
```

对两个 E4M3 element：

```text
A * B = sign_ab * (sig_a * sig_b) * 2^(eff_exp_a + eff_exp_b - 20)
```

把所有 product 对齐到公共指数 `-18`：

```text
shift = eff_exp_a + eff_exp_b - 2
aligned_product = sig_a * sig_b << shift
```

然后做 32 项有符号求和。

输出：

```text
signed_sum[41:0]
scale_sum[8:0] = a_scale + b_scale
invalid_nan
exact_zero
```

对应实际 block 结果值：

```text
signed_sum * 2^(scale_sum - 272)
```

## FP32 转换与加法

`SignedIntToFP32RNE` 把：

```text
signed_sum * 2^(scale_sum - 272)
```

转换为 IEEE FP32 bits。当前覆盖：

- canonical quiet NaN。
- zero。
- normal/subnormal。
- overflow 到 Inf。
- round-to-nearest-even 的 guard/sticky/lsb 判断。

`FP32AddCore` 是组合 FP32 add core，用于 accumulator 内部反馈；`FP32AdderRNE` 是一拍 valid/ready wrapper，用于独立 directed test。

## LLMT 与 16 列阵列

`LLMTUnit` pipeline：

```text
MXFP8BlockDot -> SignedIntToFP32RNE -> FP32ContextAccumulator
```

`MXFP8ComputeArray16` 实例化 16 个 LLMT：

- `a_block` 广播给所有 LLMT。
- `w_blocks_flat` 按 264-bit slice 分配给 16 个 LLMT。
- 输出 16 个 FP32 result 和 flags。

## Stream controller

`MXFP8StreamController` 建模 4096x4096 遍历：

```text
K = 4096 elements = 128 MXFP8 blocks
N = 4096 columns = 256 groups of 16 columns
M = 4096 rows
```

输出：

- `row`
- `col_tile`
- `k_block`
- `ctx_id`
- `first_block`
- `last_block`
- `done`

## 当前 RTL 限制

- 当前 accumulator 已通过多 block LLMT RTL 仿真，但实现采用单条顺序 FP32 feedback 路径。
- controller 中已经有 context 概念，但持续 one-block-per-cycle multi-context full-rate accumulation 还需要下一阶段优化。
- 当前 UVM/cocotb 是生成 scaffold，尚未接入完整 scoreboard。
