# 黄金模型设计说明

## 目标

黄金模型用于定义 MXFP8 计算语义，并作为 RTL 仿真、accuracy test 和 4096 规模验证的参考来源。源码位于：

```text
mxfp8_accelerator/ref/
```

## 文件划分

| 文件 | 作用 |
|---|---|
| `mxfp8.py` | E4M3/E8M0 decode/encode、block pack/unpack、block quantize |
| `fp32_bits.py` | bit-level FP32 decode、RNE conversion、FP32 add、ULP 计算 |
| `golden_dot.py` | exact block dot、block FP32 result、4096-point FP32 accumulation |
| `matrix_model.py` | 4096x4096 schedule model 和 sampled output model |
| `accuracy.py` | relative/absolute/ULP error 统计 |

## E4M3 模型

E4M3 结构：

```text
sign: 1 bit
exp:  4 bits
mant: 3 bits
bias: 7
```

有限值精确表示使用 Python `Fraction`：

```text
if exp == 0:
  value = (-1)^sign * mant * 2^-9
else:
  value = (-1)^sign * (8 + mant) * 2^(exp - 10)
```

特殊值：

- `0x00` / `0x80`：±zero，dot 中按 0 处理。
- `0x01`：min subnormal = `2^-9`。
- `0x07`：max subnormal = `7/512`。
- `0x08`：min normal = `2^-6`。
- `0x7E` / `0xFE`：±448。
- `0x7F` / `0xFF`：NaN。

## E4M3 RNE 编码

`encode_e4m3_rne_saturate()` 使用 finite codebook 搜索最近 E4M3 数值：

1. 计算输入值到每个 finite E4M3 code 的距离。
2. 距离更小者胜出。
3. tie 时选择 LSB 为 even 的 encoding。
4. overflow 饱和到 ±max finite。
5. NaN 输入编码为 canonical NaN。

该实现优先保证 bit-level correctness，适合作为测试 oracle。

## E8M0 模型

E8M0 scale byte：

```text
s != 0xFF -> 2^(s - 127)
s == 0xFF -> NaN
```

E8M0 无 zero scale。全零 block 在 quantize 时使用一个确定 finite scale，并把 element 编为 zero。

## MXFP8 block pack/unpack

黄金模型与 RTL 使用同一 packed layout：

```text
scale = block >> 256
element_i = (block >> (8*i)) & 0xFF
```

主要 API：

- `pack_block(scale_bits, elements)`
- `unpack_block(block)`
- `decode_block_exact(block)`
- `quantize_block(values, scale=None)`

## Exact block dot

`golden_dot.py` 中的 `block_dot_exact()` 直接复用 RTL 的数学形式：

```text
signed_sum = sum_i signed((sig_a * sig_b) << (eff_exp_a + eff_exp_b - 2))
scale_sum = a_scale + b_scale
value = signed_sum * 2^(scale_sum - 272)
```

返回对象：

```text
BlockDotExact(
  signed_sum,
  scale_sum,
  invalid_nan,
  exact_zero,
)
```

## FP32 bit-level reference

`fp32_bits.py` 提供：

- `fraction_to_fp32_bits()`：Fraction -> IEEE FP32 bits，round-to-nearest-even。
- `fp32_add_rne_bits()`：FP32 bit-level add。
- `signed_int_scaled_to_fp32_bits()`：与 RTL `SignedIntToFP32RNE` 对齐。
- `ulp_distance()`：ULP error。

这里避免用 Python double 直接作为最终 oracle，因为 Python float 是 double precision，不能代表硬件 FP32 RNE 细节。

## 4096-point MAC 黄金参考

4096-point dot 由 128 个 MXFP8 block dot 组成：

```text
for b in range(128):
  partial = block_dot_fp32_bits(a_blocks[b], b_blocks[b])
  acc = fp32_add_rne_bits(acc, partial)
```

对应 API：

- `dot4096_mxfp8_fp32_accum()`
- `dot4096_reference_value()`

## 4096x4096 schedule model

`matrix_model.py` 定义：

```text
MATRIX_DIM = 4096
MX_BLOCK_SIZE = 32
ARRAY_COLS = 16
K_BLOCKS = 128
COL_TILES = 256
```

`iter_4096_schedule()` 遍历：

```text
col_tile -> row_group/context -> k_block -> ctx
```

用于验证 controller 的全规模遍历计数、first/last block 标志和 output count。
