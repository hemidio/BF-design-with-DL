# 补丁级变更记录（v1.2.6）：第三轮复审 D-01/D-02/D-05/D-08/D-27/D-18 收口

| 项目 | 内容 |
|---|---|
| 文档编号 | FIX-006 |
| 版本 | **v1.2.6**（补丁级） |
| 日期 | 2026-12-18 |
| 触发 | `plan-drift-reaudit-3.md`（第三轮复审）中分配的 6 条 |
| 原则 | **只收口、不加内容**：改字段名/引用/口径，不新增算法、不改已确认数值 |

---

## 1. 逐条闭合状态

### D-01 scanner 只认 MAD v1 为生效 schema —— **已闭合**

| 位置 | 修改前 | 修改后 |
|---|---|---|
| §1.2 标题下 | （无声明） | 新增唯一性声明：「只认 `MAD v1` 为生效 schema，字段名/字段号/枚举以其为准；**不引用 `ASD` 字段名，也不设别名映射**」 |
| §1.2 YAML `array` 块 | `field: "near"` + `distance_range_m: [0.3, 3.0]` | `near_field: {mode: "near"}`（MAD #51）+ `nominal_range_m: 1.0` |
| §1.2 `algorithm` 块 | `near_field: {distance_grid_m: [...], mode: "grid"}` | `near_field: {range_sweep_m: [0.3, 0.5, 1.0]}`，注明"仅评估用（来自 PIPE），不进产品生成物" |
| §11.2 行 8（扩展项） | "旧字段全部保留，缺省值等于 v1.1 行为（向后兼容）" | "**字段名一律以 MAD v1 为准，不保留 ASD/旧名别名**（`field`→`near_field.mode`、`distance_range_m`→`nominal_range_m`）" |
| §0#7 / §3.1 / §5.1 / §14 / §16 | `field=near`、`field=far`、`field=near (0.3~3 m)` | `array.near_field.mode=near` / `far_field`；R1 定义补 `nominal_range_m=1.0 m`（评估可扫 0.3~3 m） |

**证据**：`grep -c "ASD"` 三份文档均 **0**；`grep "field"` 仅剩 `near_field`；`grep "distance_range_m"` **0**。

### D-02 派生上限字段名统一 —— **已闭合**

| 位置 | 修改前 | 修改后 |
|---|---|---|
| §1.2 派生量表下 | （无） | 新增**唯一一行别名注**：「descriptor 字段一律用 MAD v1 名 —— `limits.f_dir_hz`（#43）、`limits.f_gate_hz`（#44）、`limits.f_usable_hi_hz`（#45）；正文 `f_dir`/`f_gate`/`f_usable_hi` 是**简写记号**，写入 `ma_derived.json`/契约/报告用全名；**旧名 `f_low`、`f_low_gate`、`f_low_effective` 废止**」 |
| 全文（原 17 处） | `f_low_gate` | `f_gate` |
| §3.2 R1 表三行 | `f_gate` / `f_dir` / `f_usable_hi` | 追加字段号：`limits.f_gate_hz #44` / `limits.f_dir_hz #43` / `limits.f_usable_hi_hz #45` |
| §9.3 `ma_get_derived()` | "输出派生量（f_alias/latency/内存/算力）" | "输出 `limits.f_dir_hz` / `limits.f_gate_hz` / `limits.f_usable_hi_hz`、latency、内存、算力（命名与 MAD v1 一致）" |

**证据**：`grep -c f_low_gate` = **1**（仅别名注中的"废止"句）；`grep -c "limits\.f_"` = 4（含别名注与三处字段号）。

### D-05 只认 DoaResult v1.1 —— **已闭合**

| 位置 | 修改前 | 修改后 |
|---|---|---|
| §9.2 `doa_meta` | `{azimuth, elevation, confidence, valid}` | "**即 CT-5 `DoaResult` v1.1 的投影**：`az_deg`/`el_deg`/`conf`/`valid`/`method`/`grid_step_deg` + `candidates[]` + 可选 `range_m`/`model`；**不另立字段名、不另立版本号（只有 v1.1 一版）**" |
| §13.2 接口签名 | `estimate(X, vad) -> {az, el, confidence, candidates[], estimator_id}` | `estimate(X, vad) -> CT-5 DoaResult v1.1`（字段同 v1.1） |

### D-08 产品路径只生成一张距离表 —— **已闭合**

| 位置 | 修改前 | 修改后 |
|---|---|---|
| §4.3 映射规则 | 「`field/distance_range_m`：`near` 时生成"距离分档 × 方位"的二维表（**如 4 档距离**）」 | 「`array.near_field.mode` + `nominal_range_m`：**产品路径只生成一张表**（`nominal_range_m` × 方位 × 频点）；`far_field` 退化为纯方位表。**`PIPE.range_sweep_m` 只用于仿真/评估，不参与生成（不生成多档距离表）**」 |
| §14.4 距离处理 | ① `mode="grid"` 多档（0.15/0.3/0.5/1.0 m）逐档生成、运行时选档；② `mode="nominal"` 固定 | ① **产品路径（唯一）**：`near_field.mode="near"` + `nominal_range_m` → **一张表，运行时不选档**；② **评估路径（不进生成物）**：多距离用 `PIPE.range_sweep_m` 在仿真里扫，量化"标称距离选错"的代价 |
| §14.3 后端表 MVDR 行 | "距离分档必须够密" | "**距离失配**必须评估（多距离只在评估侧扫，不生成多档产品表）" |

**证据**：`grep "4 档|mode=\"grid\"|distance_grid_m"` = **0**。

### D-27 统一 dBov —— **已闭合**

| 位置 | 修改前 | 修改后 |
|---|---|---|
| §9.2 `out_frame` | "电平语义固定（−23 dBov 目标）" | "**挂接与验收一律用 dBov**（目标 −23 dBov）。**本文件不使用 dBFS**；若上游给 dBFS，换算按 audio §5.1 `0 dBFS = 2^(bit−1) LSB`，在"满刻度=过载点"定义下 **`x dBFS ≡ x dBov`**（16/24/32 bit 均成立），差异只出现在未采用该定义的表；crest 由上游给，本文件不假设" |

**证据**：`grep -n dBFS` = **1**（仅上述换算句）；`dBov` 出现在 descriptor `target_dbov: -23`、`self_noise_dbov`、§9.2 与 §3 指标，全部为 dBov。

### D-18 残留 `1.40` —— **已闭合**

| 位置 | 修改前 | 修改后 |
|---|---|---|
| §13.3 末段 | "D1 的 `TDOA_max=1.40` 采样" | "D1 的 `TDOA_max=**0.93**` 采样（M=3/d=10 mm）" |

**证据**：`grep "1\.40"` = **0**；`48000×0.010/343 = 1.399`（M=4 旧值）已随几何更新为 `16000/48000` 两档 **0.93 / 2.80**，与 §5.1、§5.3、§10 一致。

---

## 2. 与现有内容的冲突 / 需架构师决策（未自行扩展）

| # | 复审项 | 情况 | 我的处理 |
|---|---|---|---|
| 1 | **N-05** `f_usable_hi` 缺 `f_max` 项 | 复审指出应含第三项（`f_max`），但**本轮未分配给我**；若加项会改变 §2.4 校验段 R1 = 3.41 kHz 的数值 | **未改**。等确认后按补丁处理，届时 §2.4/§3.2/§5.3 的 3.41 kHz 需同步 |
| 2 | **N-14** U1 的 `4.7×` | 本文件已无 `4.7×`（v1.2.3 起改为绝对分项），grep 为 0 | 无需动作，已自然闭合 |
| 3 | **M-02** `5.2755` vs `5.2762` | 总纲写 5.2755，本文件 5.2762（= 46,080+4,112+2,570 = 52,762/帧 ×100 Hz = 5.2762）；复审判定**以本文件为准** | 保持 5.2762 / 5.28，不随总纲改 |
| 4 | **01 的 D-01 改动范围** | 若 MAD 文档侧也在改 `near_field.mode` 的枚举写法（`near` vs `near_field`），本文件按 `far_field|near` 书写 | 如需与 MAD 完全逐字一致，请给枚举原值，我同步 |

---

## 3. 数值与结论：零改动

9.42（含 DOA）/ 5.28 / 4.15 / 41,472 / `(A/24)·3`@A=72 / 8.98 / 13.12 / 10.44 / 38.98 / 39.75 / 比例 1.11–4.22× / `L_algo=32 ms` / hop=160 / DMA M=3 的 `d_max=20 mm`、`f_dir=8.58 kHz`、`TDOA 0.93/2.80` / B0–B5 / 指标与场景集 **全部未变**。

---

## 4. 回归检查

| # | 检查项 | 结论 |
|---|---|---|
| 1 | schema 字段名 | 全文仅 MAD v1 名；ASD = 0；`field` 仅以 `near_field` 形式出现 |
| 2 | 派生量命名 | `limits.f_*_hz` 为唯一正式名，简写记号有一行说明 |
| 3 | 接口 | `DoaResult` v1.1 唯一；`doa_meta` 与 §13.2 一致 |
| 4 | 距离表生成 | 产品路径 1 张；多档规则已删；评估侧走 `PIPE.range_sweep_m` |
| 5 | 电平 | 全文 dBov；dBFS 仅换算句 |
| 6 | D1 的 TDOA | 0.93/2.80 全篇一致，1.40 已清零 |
| 7 | 契约/延迟/算力/基线/指标 | 未触及 |
| 8 | 无许可证/复用结论（00 第 7 章） | 未触及 |

---

## 5. 修订记录

| 版本 | 日期 | 内容 |
|---|---|---|
| v1.2.6 | 2026-12-18 | 第三轮复审收口：D-01（只认 MAD v1）、D-02（`limits.f_*_hz`）、D-05（DoaResult v1.1）、D-08（单一 `nominal_range_m` 表）、D-27（dBov 统一 + 换算）、D-18（`1.40`→`0.93`）。未改任何数值与结论；N-05 待分配。 |
