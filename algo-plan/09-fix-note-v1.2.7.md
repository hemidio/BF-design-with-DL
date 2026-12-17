# 补丁级变更记录（v1.2.7）：MAD 枚举裁决落地 + N-05 补 `f_max`

| 项目 | 内容 |
|---|---|
| 文档编号 | FIX-007 |
| 版本 | **v1.2.7**（补丁级） |
| 日期 | 2026-12-18 |
| 触发 | 架构师两条裁决：① MAD `near_field.mode` 原值；② N-05 `f_usable_hi` 补第三项 `f_max` |
| 原则 | 按裁决逐字对齐；不改已锁定的算力/延迟/基线结论 |

---

## 1. 裁决①：MAD 枚举 `off / nominal / grid`

### 1.1 改动清单

| 位置 | 修改前 | 修改后 |
|---|---|---|
| 方案 §1.2 YAML | `near_field: {mode: "near"}  # far_field \| near` | `near_field:` 下两行：`mode: "nominal"  # off \| nominal \| grid（远场=off；无 far_field/near 字面值，geometry.field 已删除）` + `distance_grid_m: null  # 仅 mode=grid 时填` |
| §0#7 | `array.near_field.mode=near` 走球面波导向 | `mode=nominal`（配 `nominal_range_m`）或 `grid`（配 `distance_grid_m`）；远场用 `off` |
| §3.1 R1 定义 | `array.near_field.mode=near` | `mode=nominal`（`nominal_range_m=1.0 m`） |
| §5.1 近场场景集 N1–N4 | `mode=near` | `mode=nominal` |
| §14 章标题 | 近场扩展（`= near`） | 近场扩展（`mode ∈ {nominal, grid}`） |
| §14.5 P0 | `mode=far_field` | `mode=off` |
| §11.2 行 8 | 扩展四块 | 五块（新增 `distance_grid_m`），并注明枚举取 MAD 原值 |

### 1.2 与 D-08 的衔接（冲突已在裁决下统一，并写明理由）

**表面冲突**：MAD 允许 `grid`，而 D-08 要求"产品路径只用 `nominal_range_m` 生成一张表、删多档规则"。

**统一口径（写进 §4.3 与 §14.4）**：

1. **`off`** → 纯方位一维表（远场）；
2. **`nominal`** → **一张**表，**默认产品配置**，运行时不选档；
3. **`grid`** → 按 `distance_grid_m` **显式列出的每档各一张**，表数 = `len(distance_grid_m)`；**生成器不提供默认档位、不自带"4 档"**；`grid` 默认 `null`（不启用），启用前须过 §8.2 内存预算校验；
4. **`PIPE.range_sweep_m`** 仅评估，不参与生成。

即：**`grid` 是 MAD 的"合法模式定义"，不是"产品默认生成规则"**——D-08 限制的是"默认/隐式多档生成"，不是"禁止该模式存在"。这样既满足 D-08，又不与 MAD 枚举冲突。

---

## 2. 裁决②：N-05 `f_usable_hi` 补 `f_max`

### 2.1 新定义（§2.4）

```
f_max        = audio.band_hz 上界（null 时 = 0.45·fs）   # 有效带宽上限：器件/后级/编码能用的最高频率
f_usable_hi  = min(0.9·f_alias, 0.45·fs, f_max)        # 混叠 / Nyquist / 有效带宽 三者取最严
```

同步：§2.4 第 3 段补"此段可能为空（`f_max < fs/2` 时由后滤波接管）"；§3.2 新增 `f_max` 行并给 `f_usable_hi` 注释；§5.3 表下新增各 profile 的 `f_usable_hi` 一览。

### 2.2 数值影响：R1 不变，但**发现并修正一处历史错误**

| profile | 旧值 | 新值（`f_max` 取缺省 `0.45·fs`） | 起约束项 |
|---|---|---|---|
| R1 @16k | 3.41 kHz | **3.41 kHz（不变）** | `0.9·f_alias=3.41` |
| DMA @16k | 7.2 kHz | **7.2 kHz（不变）** | `0.45·fs=7.2` |
| DMA @48k | **21.6 kHz（错）** | **15.48 kHz** | `0.9·f_alias=15.48`（旧值误把 `0.45·fs` 当作约束，漏了 `0.9·f_alias`） |

→ 按裁决"P01 的 3.41 kHz 在 `f_max ≥ 3.41 kHz` 时不变"：R1 **不变**；同时**所有 profile 补算了一览**：R2 3.41 / U1·U2 3.36 / U3 10.29 / C1 3.09 / D1 7.2 / D2 15.48 kHz。若某 profile 器件带宽 `f_max` 更低，该值随 `f_max` 下调并把注释一并改数（已写在 §3.2 与 §5.3）。

---

## 3. 其他裁决与不需动作项

| 条目 | 处理 |
|---|---|
| **M-02** | 以 **5.2762 / 9.4234** 为准（未改动；`grep 5.2755` = 0） |
| **N-14** | 无需动作（`4.7×` 已于 v1.2.3 删除，`grep` = 0） |

---

## 4. 回归检查

| # | 检查项 | 结论 |
|---|---|---|
| 1 | 近场枚举字面值 | 生效段落仅 `off/nominal/grid`；`far_field`/`mode=near` 仅出现在"无此字面值"的说明句里 |
| 2 | D-08 生成规则 | 产品默认仍为单表；`grid` 需显式档位、无默认、需预算校验；`range_sweep_m` 仍仅评估 |
| 3 | `geometry.field` | 全文 0（v1.2.6 已删，本轮核查确认） |
| 4 | `f_usable_hi` | 三处定义（§2.4/§3.2/§5.3）一致；R1 3.41 kHz 全篇一致 |
| 5 | 派生量/算力/延迟 | 9.42 / 5.28 / 5.2762 / 4.15 / `L_algo=32 ms` / hop 160 **未动** |
| 6 | 基线 B0–B5、指标、场景集 | 未动 |
| 7 | 复用/许可（00 第 7 章） | 未动 |

---

## 5. 修订记录

| 版本 | 日期 | 内容 |
|---|---|---|
| v1.2.7 | 2026-12-18 | MAD 枚举 `off/nominal/grid` 全篇对齐（含 `distance_grid_m`、YAML、生成模板、§14）；D-08 与 `grid` 的衔接口径统一并写明理由；N-05 补 `f_max`，R1 3.41 kHz 不变，修正 DMA@48k 21.6→15.48 kHz；M-02/N-14 确认无需动作 |
