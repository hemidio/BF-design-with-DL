# 9 个阵列/波束成形仓库逐仓完整分析（工作第一步）

| 项目 | 内容 |
|---|---|
| 文档编号 | REPO-ANA-001 |
| 版本 | **v1.2.8**（v1.2.8：方案侧为 B5 补可复现口径；本文档仅版本对齐） |
| 日期 | 2026-12-18 |
| 作者 | 音频算法专家（算法侧） |
| 定位 | 本工程的第一步：先看清 9 个原始仓库的真实能力边界，再据此做技术路线取舍 |
| 关联文档 | [`mic-array-algorithm-plan.md`](mic-array-algorithm-plan.md)（方案，ALG-PLAN-001；**实际文件名无 `01-` 前缀**）——其第 2、4 章结论全部以本文为证据；修订说明见 `02-revision-note-v1.0.md`（v1.0 重构）、`03-fix-note-v1.2.1.md`（D-22/T-2）、`04-drift-fix-note-v1.2.2.md`（D-23/24/25/36）、`05-drift-fix-note-v1.2.3.md`（延迟/算力/DMA）、`06-fix-note-v1.2.4.md`（DOA 标注版）、`07-fix-note-v1.2.5.md`（DOA 原式版）、`08-fix-note-v1.2.6.md`（第三轮复审收口）、`09-fix-note-v1.2.7.md`（MAD 枚举/N-05） |
| 约束 | **只读分析，未改动任何仓库代码**；所有"打补丁验证可运行性"均在 `/tmp` 副本中进行（见附录 A） |

---

## 0. 阅读指南

### 0.1 分析方法

每个仓库按同一套 7 个维度分析，便于横向对比：

| 维度 | 说明 |
|---|---|
| ① 定位 | 它到底解决什么问题、面向什么场景、是否属于音频域 |
| ② 结构与关键模块 | 目录/文件 → 职责 → 规模（行数），只列有实际内容的部分 |
| ③ 算法实现内容 | 具体算法、公式要点、关键参数取值、关键代码位置 |
| ④ 依赖与可运行性 | 依赖清单 + **本机实测结果**（跑通/报错/修复方式） |
| ⑤ 可复用点 | 落到本项目 5 个交付物（仿真工具 / C 代码生成工具 / demo / 评估工具 / 文档）上的用法 |
| ⑥ 许可证与商用风险 | 精确到许可证文件与传递依赖 |
| ⑦ 结论 | 一句话：用 / 不用 / 怎么用 |

### 0.2 复用等级（全文统一）

| 等级 | 含义 | 允许的动作 |
|---|---|---|
| **A** | 直接依赖（仅限 Python 工具链） | 可直接 `pip install` / import，保留版权声明 |
| **B** | 算法结构蓝本 | 读懂结构后**独立重写** C 实现，不复制代码表达 |
| **C** | 仅公式/参数参考 | 只取公式、指标定义、参数语义；代码不落地 |
| **D** | 不使用 | 明确排除 |

### 0.3 一句话总览

9 个仓库中，**只有 `pyroomacoustics`（MIT）能作为交付物的直接依赖**；`BeamformIt`（Apache-2.0）提供最值得借鉴的**稳健 TDOA/Viterbi 结构**；`beamformers`（MIT）提供可靠的**离线 MVDR/GEV 对标实现**；其余 5 个**无许可证**仓库只能读公式；`BF-design-with-DL` 与音频无关。**没有任何一个仓库能提供"实时 / 端侧 / 定点 / 4 麦圆环"的现成实现**——这是本项目必须自研的根本原因。

---

## 1. 总览矩阵

| # | 仓库 | 语言 / 规模 | 定位 | 可运行性（实测） | 许可证 | 复用等级 | 本项目中扮演的角色 |
|---|---|---|---|---|---|---|---|
| B1 | `beamformers` | Python / 1040 行 | 经典波束成形教学级实现 | ✅ 测试通过（1 例，0.74 s） | MIT | **A + B** | 离线 MVDR/GEV 与 Oracle 上界对标 |
| B2 | `BeamformIt` | C++ / 7957 行 | 离线会议录音盲波束成形 | ✅ **已编译并跑通**（+4.9 dB，RTF 0.28） | Apache-2.0 | **B** | 稳健 TDOA + Viterbi 平滑的结构蓝本；基线 B2 |
| B3 | `pyroomacoustics` | Python+C++ / 46.3k + 3.4k 行 | 房间声学仿真 + 阵列/DOA/评估工具箱 | ✅ 全链路跑通（实测 4 项） | MIT | **A** | 仿真工具与评估工具的骨架 |
| B4 | `beamforming_2` | Python / 3579 行 | 30+ 波束算法合集（ULA） | ⚠️ 2 处 API 断裂，修补后跑通 | **无** | **C** | 算法速查 + 阵列性能指标定义 |
| B5 | `Beamforming-for-speech-enhancement` | Python / 563 行 | 6 麦圆环 DS/MVDR/CGMM-MVDR 示例 | ⚠️ 3 处 API 断裂，修补后跑通 | **无** | **C** | 圆环导向矢量公式 + CGMM mask 思路 |
| B6 | `beamforming`（MATLAB） | MATLAB / 4245 行 | 声学相机声源成像 | ⚠️ 需 MATLAB/Octave（本机无） | **无** | **C** | 波束图/导向矢量离线校核 |
| B7 | `Sound_Localization_Algorithms` | MATLAB 375 + Python 133 行 | DOA 教学资料集 | ⚠️ 需 MATLAB；部分目录无代码 | **无** | **D** | 教学参考，工程价值≈0 |
| B8 | `usb_4_mic_array` | Python / 1165 行 | ReSpeaker v2（XVF3000）调参/DFU/采集 | ⚠️ 需真机 + pyusb | Apache-2.0（**固件专有**） | **A(工具) + C(参数)** | 数据采集、B4 出厂基线、几何真值 |
| B9 | `BF-design-with-DL` | Python+MATLAB / 702 行 | 毫米波 MIMO 混合预编码（DL） | ❌ TF1.12/2.3 不可用 | **无** | **D** | **与音频无关，明确排除** |

> 5 个仓库无许可证：B4、B5、B6、B7、B9。按著作权法默认"保留所有权利"，**拷贝代码表达进入产品存在实质侵权风险**；算法思想与公式不受版权保护，可"读公式、自己写"。

### 1.1 v1.2 增补列：场假设 与 麦克风指向性假设（逐仓核实，证据到文件/行）

> 核实原则：**只看代码里实际出现的公式与配置字段**，不看 README 的自我描述。判定口径：导向矢量若只含 `exp(−j2πf·(p_i·u)/c)` 这类**平面波投影** → 远场；若含 `‖p_i − s‖` 这类**源点到阵元距离** → 近场；若无任何传播模型 → 场无关。指向性：导向矢量幅度项是否为常数 1。

| # | 仓库 | 场假设 | 证据（文件:行/字段） | 麦克风指向性假设 | 证据 |
|---|---|---|---|---|---|
| B1 | `beamformers` | **场无关**（不建模声传播，导向矢量由数据协方差主特征向量估计） | `beamformers.py:238 estimate_steering_vector`（`eig` 取主特征向量） | 无模型（隐含全向、通道一致） | 同上，无幅度项 |
| B2 | `BeamformIt` | **远场**（只用互相关时延，无距离/几何参数） | `src/tdoa.cc` 全局搜 `near/far/field/geometry` **零命中**；`includes/global.h` 无场字段 | 全向（无阵元模型） | 同上 |
| B3 | `pyroomacoustics` | **近场精确 + 远场可切**：房间用 ISM/射线追踪（球面波）；DOA 模块用单位方向矢量（远场） | `room.py`/`libroom`（ISM）；`doa/*.py` 网格为 `azimuth/elevation` 方向 | **可配置**：解析心形/超心形、实测表、球谐 | `directivities/analytic.py:77 CardioidFamily`、`measured.py:136 MeasuredDirectivity`、`harmonics.py:134` |
| B4 | `beamforming_2` | **远场**（ULA 平面波延时） | `frequency_domain_beamforming/base.py:41 steer_vector = exp(-2jπf·delay)` | 全向（无 `D`） | 同上 |
| B5 | `BForSE` | **远场**（相位 = `cos(θ−φ_m)·(D/2)`，即平面波投影） | `beamformer/delaysum.py:26-31` | 全向（导向矢量幅度恒 1） | `delaysum.py:24 np.ones(...)` |
| B6 | `beamforming`(MATLAB) | **远场**（`u=sinθcosφ, v=sinθsinφ, w=cosθ` 的平面波相位） | `algorithm/steeringVector.m:53-63` | **可配置 omni / cardioid**（但仅用于绘图，算法核未含） | `plot/plotBeampatternSpherical.m:37,202,280-282` |
| B7 | `Sound_Localization_Algorithms` | **远场 + 窄带 ULA** | `DOA.m:15 A=exp(-1i2πd(0:N-1)'sinθ)` | 全向 | 同上，幅度恒 1 |
| B8 | `usb_4_mic_array` | **远场扫描 + 仰角约束**（声场由固件黑盒处理，不透明） | `odas.cfg`：`mics.mu=(±0.032,0,0)/(0,±0.032,0)`、`direction=(0,0,1)`、`angle=(80,100)` | 全向 MEMS（配置中无阵元指向性字段） | `odas.cfg` 的 `mics` 段无 `directivity` |
| B9 | `BF-design-with-DL` | **远场**（天线导向矢量 `exp(j·π·n·sinθ)`，`D=λ/2`） | `HybridPrecoding.m:25-31`（`Kd=pi`，`Steering_Vec`） | 各向同性阵元（天线） | 同上 |

**三条对方案有直接影响的结论**：

1. **8 个仓库默认远场，只有 `pyroomacoustics` 真正支持近场**（而且它的近场是"房间波传播"层面，不是"波束成形器导向矢量"层面）→ 近场导向必须自研（方案 §14），`pyroomacoustics` 只提供**验证数据**（RIR）。
2. **只有 `pyroomacoustics` 与 B6 的绘图模块提到指向性，且只有 `pyroomacoustics` 的指向性进入声场计算** → 指向性必须是本项目的一等参数（方案 §15），可直接依赖的只有 `pyroomacoustics.directivities`（MIT）。
3. **B8 的 `angle=(80,100)` 是"仰角假设"的现成工程证据**：说明参考设备本身就假定声源在工作半空间内 —— 这与方案 §2.2"共面 UCA 上下镜像需仰角假设"完全一致，可直接引为设计依据。

---

## 2. 逐仓分析

### B1 `beamformers`（Enny1991 / UZH）

#### ① 定位
把经典波束成形（DS 之外的 MVDR、MSNR、MWF、mask-based MVDR/GEV）用最直白的 numpy 写出来，面向**离线数组处理**：输入 `(n_mics, time)` 的多通道 numpy 数组，输出增强波形。定位是"读懂算法"，不是"上产品"。

#### ② 结构与关键模块

| 文件 | 内容 | 规模 |
|---|---|---|
| `beamformers/beamformers.py` | 全部算法（单文件） | 797 行 |
| `beamformers/tests/test_beamformers.py` | 单元测试（**多数用例被注释**） | 114 行 |
| `examples/example.py` | 端到端示例（8 kHz） | 105 行 |
| `wavs/` | 4 个示例 wav（mix/nn/spk/gt） | — |

单文件内的函数分区（行号）：

| 函数 | 行 | 作用 |
|---|---|---|
| `stft` / `istft` | 14 / 18 | scipy 封装（frame 2048, step 512 默认） |
| `TD_MVDR` / `TD_MWF` | 30 / 99 | 时域逐样本 MVDR / MWF（`frame_step=1`，**无法实时**） |
| `MVDR` / `MSNR` | 169 / 203 | 频域 MVDR / 最大 SNR |
| `estimate_steering_vector` | 238 | 每频点协方差主特征向量估计导向矢量 |
| `mvdr_weights` | 294 | 求 `w = R⁻¹h / (hᴴR⁻¹h)` |
| `condition_covariance` | 316 | 对角加载（γ·tr(R)/M），借自 `fgnt/nn-gev` |
| `apply_beamforming_weights` | 326 | 频域加权（einsum） |
| `SDW_MWF` / `MWF_Oracle` | 358 / 445 | 语音失真加权 MWF / Oracle 上界 |
| `BeamformIt` | 478 | 调外部 BeamformIt 的 subprocess 包装 |
| `MB_MVDR` / `MB_GEV` | 540 / 679 | mask-based MVDR / GEV（含 oracle 与连续版） |
| `calculate_masks` | 739 | IBM/IRM/WFM/PSM oracle 掩码 |
| `get_power_spectral_density_matrix` | 759 | 用 mask 累加 PSD 矩阵 |
| `phase_correction` | 784 | 权值跨频相位对齐 |

#### ③ 算法实现内容（含三处必须注意的实现细节）

1. **导向矢量**：每频点对协方差做 `np.linalg.eig`，取最大特征向量，再按 `vec*val/|val|` 归一化（第 283–291 行）。这**只对齐了符号（±π）**，跨频点的绝对相位仍是任意的。→ 不能拿它的 `h` 直接做端侧固定导向；端侧必须用几何导向矢量（由阵列定义算）。
2. **`MVDR` 名不符实**：`MVDR()` 里调用 `mvdr_weights(mixture_stft, h)`（第 192 行），即协方差取自**含目标的混合信号**，这是 **MPDR**，不是 MVDR；目标导向偏差时会自消（signal cancellation）。真正用噪声协方差的是 `MSNR()`（第 227 行 `mvdr_weights(noise_stft, h)`）。→ **我们定义 B3 基线时必须明确是 MPDR 还是 MVDR，否则指标不可比。**
3. **mask-based 部分是"秩一 GEV"**：`mb_mvdr_weights`（502）用 mask 加权累加出 `cov_noise / cov_speech`，`solve(R_n, R_s)` 得 `G`，取 `h_r = (1/tr(G))·G[:,0]`（第 526–529 行）。这是用 `R_n⁻¹R_s` 首列 + 迹归一化近似主特征向量，不是真特征分解。→ 数值上更便宜，可作为离线 teacher 的近似。

其余参数：`frame_len=2048, frame_step=512`（约 128 ms / 32 ms @16k），对角加载系数 `1e-6`，`ref_mic=0`。

#### ④ 依赖与可运行性（实测）

- 依赖：`numpy`, `scipy`, `soundfile`（`setup.py`），零编译。
- 实测环境：Python 3.13.5 + numpy 2.5.3 + scipy 1.18.0 + soundfile 0.14.0（venv）。
- 结果：`python -m unittest beamformers.tests.test_beamformers -v` → **1 test, OK, 0.743 s**。
- 关键发现：**测试只有 1 个用例是激活的**（`test_mwf`），其余全部被注释；即"有测试"不等于"有覆盖"。
- **`BeamformIt()` 包装函数不可用**：硬编码 `basedir='/Data/software/BeamformIt/'`（第 478 行），依赖 `do_beamforming.sh` 与固定输出目录，还要从 stdout 里正则解析参考通道号（第 491 行）。→ 该函数属于"作者本机脚本"，不可复用；要跑 B2 基线应直接编译 BeamformIt。
- **v1.2 补测 `examples/example.py`（8 kHz、4 通道、4 s）**：不是"装上依赖就能跑"，有三道坎：
  1. 必须在 `examples/` 目录下运行（脚本内写死 `../wavs/spk.wav`），否则 `LibsndfileError: System error`；
  2. 需要 `pip install -e .` 把 `beamformers` 装进环境（否则 `ModuleNotFoundError`）；
  3. **2 处 API 漂移**：`SDW_MWF(..., reference=None)` / `MVDR(..., reference=None)` 的形参已改名为 `target`，示例未同步 → `TypeError`。
  修完后跑到 **MSNR 全部完成，产出 7 个输出 wav**（`out_sdwmwf_a/b`、`out_mwf`、`out_mvdr_a/b`、`out_msnr_a/b`，各 64,044 B）；**`TD_MVDR`/`TD_MWF`（`frame_step=1` 逐样本实现）在本机 >15 min 未跑完**，与"无法实时"的判断一致。

#### ⑤ 可复用点（映射到交付物）

| 交付物 | 用法 | 等级 |
|---|---|---|
| 评估工具 | `MVDR/MSNR/MB_MVDR/MB_GEV/MWF_Oracle` 作为 B3/B5 基线与"上界"参考 | A |
| C 代码生成工具 | `condition_covariance` 的对角加载策略、`w=R⁻¹h/(hᴴR⁻¹h)` 的求解顺序（先解方程再归一化，避免显式求逆） | B |
| 仿真工具 | 无（不做仿真） | — |
| demo | 可作"效果对比"的离线参照 | A |
| 文档 | 算法公式来源清晰（引用了 KU Leuven 08-211、Erdogan 2016、nn-gev），便于写设计文档 | C |

#### ⑥ 许可证与商用风险
- `LICENSE.md` = **MIT**，Copyright (c) 2017 ETH Zurich (Marco Ancona)；`setup.py` 亦声明 `license='MIT'`。
- 传递依赖：`numpy`(BSD)、`scipy`(BSD)、`soundfile`(BSD)、`libsndfile`(LGPL-2.1，动态链接)。
- 内部借用：`condition_covariance` 与 MB 系列注明借自 `fgnt/nn-gev`（**MIT**），`phase_correction` 与 Erdogan 2016 论文公式一致。→ 若移植需保留上游 MIT 声明。
- 风险等级：**低**（MIT + 仅 Python 工具链）。

#### ⑦ 结论
**A/B 级**：作为离线对标与公式来源非常好用，代码结构与命名直白；但**不能作为端侧代码来源**（批量 STFT、逐频点文档级实现、无流式状态机），其 `MVDR()` 的 MPDR 行为必须显式标注，避免基线定义混乱。

---

### B2 `BeamformIt`（Xavier Anguera / ICSI）

#### ① 定位
面向**会议录音离线波束成形**（NIST RT05s/RT06s、AMI、CHiME-3）：输入是若干通道的整段音频文件（通道数、拓扑、位置全未知），用互相关估计每帧时延，再用 Viterbi 做时延轨迹平滑，最后加权延时求和输出单通道。**几乎不对阵列做几何假设**——这是它最值钱的特性。

#### ② 结构与关键模块

| 文件 | 内容 | 规模 |
|---|---|---|
| `src/BeamformIt.cc` | 主流程（读配置→算时延→平滑→求和→写文件） | 297 行 |
| `src/delaysum.cc` | 逐帧互相关、参考通道选择、自适应通道权重、求和 | 1410 行 |
| `src/tdoa.cc` | N-best 候选提取 + **两级 Viterbi 解码** | 1955 行 |
| `src/fileinout.cc`（699）/ `parse_options.cc`（343）/ `support.cc`（87） | 文件 IO / CLI 参数 / 工具 | — |
| `includes/global.h` | `Configuration` 结构（全部可调参数） | 87 行 |
| `includes/delaysum.h` / `tdoa.h` | 类接口（`DelaySum` / `TDOA`） | — |
| `external/FFTReal-2.11` | 定点/浮点 FFT（WTFPL） | — |
| `cfg-files/*.cfg` | AMI / RT06s / CHiME-3 预设 | 9 个 |

#### ③ 算法实现内容（这才是本项目最该抄的"结构"）

1. **分析窗与滚动**：`window_size = 500 ms`、`scroll_size = 250 ms`、`nbest_amount = 4`（`cfg-files/all_conf.cfg`、`do_beamforming.sh`）。
2. **时延估计**：`TDOA::xcorrelation_FFTReal`（`tdoa.h:26`）用 FFTReal 做互相关，在 `margin`（ms）范围内搜峰；`find_nbest_maximums` 取前 N 个峰作为候选。
3. **两级 Viterbi**（关键）：
   - 第一级：`segment_Nbestdelays_2best()`（`tdoa.cc:698`）对每个通道单独做 N-best 解码、跑两遍保留 2-best；
   - 第二级：`segment_Nbestdelays_multichannel(2, block_size, offset)`（`tdoa.cc:766`）把相邻通道成组联合解码，状态数 `nClass = Nbest^block_size`（第 773 行）；
   - 转移概率由 `compute_trans_prob*` 给出，权重 `trans_weight_multi = 25`、`trans_weight_nbest = 25`（`tdoa.cc:472/778`）。→ **本质是把"每帧独立估时延"变成"轨迹连续"问题**，这是它在混响/噪声下还能用的根本原因。
4. **噪声门**：`determine_noise_threshold()` + `noise_percent = 10`（互相关最低的 10% 帧视为噪声），`min_xcorr` 兜底。
5. **参考通道自适应**：`do_compute_reference=1` 时用局部互相关能量挑"最干净"的通道当参考，`refAdaptRatio` 控制切换（`global.h:82`，`delaysum.cc:280-400`）。
6. **加权求和**：`m_globalWeight[c] = 0.95·old + 0.05·(局部互相关归一化)`（`delaysum.cc:891`），`do_adapt_weights=1` 时用自适应权重，否则等权 `1/M`（第 902 行）；最后用 `0.3*M/Σw` 做整体增益归一（第 490 行）——**这正是"防爆音、保电平"的工程细节**。
7. **坏帧规避**：`do_avoid_bad_frames`、`badFramesRatio`；还有 skew 检测、残差输出、信号质量估计等多个开关（`global.h:33-44`）。

#### ④ 依赖与可运行性

- 构建：CMake ≥ 2.6（`CMakeLists.txt:6`），`FIND_LIBRARY(LIBSNDFILE sndfile ...)`（第 22 行）→ 需要 **libsndfile 开发包**；C++ 用 `-O3 -DLINUX`。
- **已实测编译通过（v1.1 更新）**：本环境安装 `gcc/g++ 14.2.0`、`make 4.4.1`、`cmake 3.31.6`、`libsndfile1-dev 1.2.2`、`pkg-config` 后，在 `/tmp/build/BeamformIt` 副本中 `cmake .. && make -j4` 成功，产出可执行文件 **232,272 字节**（仅 1 条 `CMP0115` 策略警告与若干无关 warning）。**构建零成本**，约 30 s。
- **已实测最小验证通过（v1.1 更新）**：合成 4 通道 16 kHz/16 bit/5 s 输入（UCA r=32 mm、方位 40°、每通道独立噪声、单麦 SNR 5 dB），命令
  `./BeamformIt --channels_file ./out/channels_file --show_id t1 --result_dir ./out --scroll_size 250 --window_size 500 --do_use_uem_file 0 --output_format 2`，结果：
  - 输出 `out/t1.wav`（160,044 字节，5 s 单通道），另有 `t1.del/t1.del2/t1.weat` 特征文件；
  - **TDOA 估计与真值一致**：估计 `(0, 0, 2, 2)` 采样 vs 真值 `(0, 0.18, 2.29, 2.10)`（相对参考通道；整数量化误差 ≤0.3 采样）；
  - **增强有效**：单麦 4.8 dB → BeamformIt 输出 **9.7 dB（+4.9 dB）**；同数据理想 DS 上界 11.1 dB（+6.3 dB）→ B2 距理论上限约 1.4 dB，符合"自适应加权 + 整数时延 + 坏帧规避"的预期；
  - **离线速度**：5 s/4 通道耗时 **1.375 s → RTF≈0.28**（单线程、含文件 IO），证明它可作离线基线，但**不具备实时性**（整段缓冲 + 文件级批处理）；
  - 两个使用坑：`--scroll_size/--window_size/--channels_file/--show_id/--result_dir` 为**强制参数**（缺一即 `ERROR: parameter ... has not been set`）；`channels_file` 的**第一个字段必须是 show_id**，否则报 `No information on showID ...`。
- 输入形态：文件级批处理（`channels_file` 列出 N 个 wav/sph，`show_id`、`result_dir`），**无流式 API**；输出单通道 wav/sph。
- 实测可行性依据：仓库自带 `run-files/run_chime3.sh` / `run_rt06s_*.sh`，但**评测数据不在仓库内**，无法直接复现论文结果（本次用合成数据替代）。

#### ⑤ 可复用点

| 交付物 | 用法 | 等级 |
|---|---|---|
| 评估工具 | 编译后作为基线 **B2**（"必须不劣于它"） | B |
| C 代码生成工具 | **两级 Viterbi + N-best + 噪声门 + 参考通道自适应 + 权重平滑** 这套状态机，直接翻译成流式 C（裁剪为 1 阶 Viterbi/中值+滞回） | B |
| 文档 | 参数语义（margin/window/scroll/nbest/trans_weight）可直接沿用为我们的配置项命名 | C |
| 仿真工具 | 无 | — |
| demo | 可作为"传统方法效果"的对照 | B |

#### ⑥ 许可证与商用风险
- `docs/license.txt`：**Apache-2.0**（2015-10 由 ICSI 授权变更），要求保留 NOTICE、标注修改。
- 子模块：`external/FFTReal-2.11` = **WTFPL**（宽松，无义务）。
- 外部库：**libsndfile = LGPL-2.1**。若固件静态链接并对外分发，需满足 LGPL 的"可重新链接"义务 → **固件侧不要引入 libsndfile**，只借算法结构。
- 风险等级：**中低**（Apache-2.0 友好，唯一注意点是 libsndfile 的使用方式）。

#### ⑦ 结论
**B 级，本项目"传统路线"的最强蓝本**。它的价值不是精度（它面向 ASR 前处理，不是可懂度增强），而是**一整套被工业验证过的稳健化工程手段**；且是 C++，语义可平移到流式实现。代码本体不能直接进固件（文件批处理 + sndfile + 输出归一策略与产品不符）。

---

### B3 `pyroomacoustics`（EPFL-LCAV / R. Scheibler）

#### ① 定位
**房间声学仿真 + 阵列处理 + DOA + 评估**的综合 Python 工具箱：镜像源法/射线追踪的 RIR 仿真、麦克风阵列与波束权值、5 种 DOA 算法、自适应滤波、降噪、STFT、指标。是本项目"仿真工具 + 评估工具"的天然骨架。

#### ② 结构与关键模块（46,344 行 Python + 3,449 行 C++，106 个测试文件，GitHub Actions CI）

| 模块 | 规模 | 关键内容（可复用点用 ★ 标） |
|---|---|---|
| `room.py` | 3355 | `Room`(809) / `ShoeBox`(3043) / `AnechoicRoom`(3240)；`image_source_model`(2300)、`ray_tracing`(2367)、`compute_rir`(2459)、`simulate`(2548) ★ |
| `beamforming.py` | 1529 | `MicrophoneArray`(343)、`Beamformer`(571)：`filters_from_weights`(635，频域权→时域 FIR) ★、`steering_vector_2D`(684)、`response`(753) ★、`snr`/`udr`(897/938) ★、`far_field_weights`(1071)、`rake_mvdr_filters`(1422)、`rake_max_sinr_filters` ★ |
| `doa/` | 5483 | `MUSIC`(music.py)、`SRP`(srp.py)、`CSSM`、`TOPS`、`FRIDA`；`Grid`/`GridCircle`/`GridSphere`；`detect_peaks`；`tools_fri_doa_plane` ★ |
| `adaptive/` | 1079 | `NLMS`、`BlockLMS`、`RLS`、`BlockRLS`、`SubbandLMS`、`Powers`/`Buffer` ★（GSC 的 NLMS 内核可直接复用） |
| `denoise/` | 993 | `SpectralSub`、`IterativeWiener`、`Subspace` ★（单通道后滤波备选） |
| `transform/` | 1158 | 通用 `STFT` 类（前/逆变换、帧对齐）★ |
| `metrics.py` | 333 | `snr`(164)、`itakura_saito`(146)、`mse`、`pesq`(169)、`sweeping_echo_measure` |
| `acoustics.py` | 1260 | `Material`（吸声系数）、空气吸收、声速、混响时间换算 ★ |
| `directivities/` | 2874 | 声源/传声器指向性（含 SOFA 支持） |
| `datasets/` | 1855 | CMU Arctic / Google Speech Commands / TIMIT 的**下载器**（数据本身有各自许可） |
| `bss/` | 1536 | 盲源分离（本项目不用） |
| `libroom_src/` | 3.4k C++ | `geometry.cpp`、`rir_builder.cpp`、`libroom.cpp`（pybind11 绑定，ISM 高性能内核） |
| `tests/` | 106 文件 | 覆盖 room/doa/beamforming/adaptive/dataset 等 |

#### ③ 算法实现内容（与本项目直接相关的部分）

- **RIR 仿真**：ISM（`max_order` 控制反射阶数）+ 混合射线追踪（`set_ray_tracing`，适合高频/大房间）+ 空气吸收 + 材料吸声；`Room.simulate()` 直接产出多通道信号。
- **阵列模型**：`MicrophoneArray(R, fs)` 接受任意 `dim×M` 坐标；`Beamformer.steering_vector_2D(frequency, phi, dist)` 支持**近场/远场**（`ff` 参数）与球面衰减（`attn`）。
- **波束权值**：`far_field_weights(phi)`（DS 型）、`rake_*_filters` 家族（MVDR / maxSINR / maxUDR / one-forcing / distortionless / perceptual），`filters_from_weights(non_causal)` 把频域权转成时域 FIR（**这一步对"生成 C 滤波器系数"极有用**）。
- **阵列性能指标**：`snr()`、`udr()` 直接算阵列的 SNR 增益与期望/非期望比 → 可作为"阵列设计校核"。
- **DOA**：`locate_sources(X, num_src, freq_range)` 接收**频域张量** `M×(nfft/2+1)×S`（不是时域信号，这点容易踩坑，见下），支持 `freq_range`/`freq_hz`/`freq_bins` 三种选频方式。
- **无 STOI**：`metrics.py` 里**没有** STOI/ESTOI（全包 grep `stoi` 为 0 命中）→ 评估工具需额外引 `pystoi`。
- **PESQ 是外部二进制包装**：`metrics.pesq()` 调 `./bin/pesq`（第 169 行），**该二进制不随包分发**，需自行编译 ITU 参考实现或改用 `pesq` pip 包。

#### ④ 依赖与可运行性（实测 4 项，全部通过）

- 依赖：`numpy>=1.21`、`scipy>=1.7`、`Cython`、`pybind11`（编译期）、`matplotlib`、`sounddevice`、`samplerate`、`mir_eval`、`python-sofa`、`soxr`；`requires-python >= 3.10`；有 `Dockerfile`。
- 安装实测：PyPI 有 **cp313 manylinux wheel**（`pyroomacoustics-0.11.0-cp313-...whl`），`pip install` 成功，**无需 gcc**。注意：默认镜像源可能没有该包，需显式 `-i https://pypi.org/simple`。
- 实测 1（RIR 仿真，6×5×3 m、`max_order=12`、4 麦 r=3.2 cm 圆环）：`compute_rir()` **7 ms**，RIR 长度 3621 点；`simulate()` 产出 `(4, 35622)`。
- 实测 2（DOA，消声室、白噪源、500–3500 Hz、`GridSphere(n_points=600)`）：**方位 0°/45°/90°/180°/270° 全部误差 0.0°**。
- 实测 3（SRP-PHAT 速度）：137 帧 × 400 网格点 = **0.02 s** → 即使按 10 Hz 更新，实时余量 > 100×。
- 实测 4（强混响下的失败案例）：6×5×3 m、`Material(0.3)`、`max_order=12`、1 m 距离，SRP/MUSIC 均给出**错误峰/近似镜像解**（估 227°，真值 35°）。→ 这不是 bug，而是**小孔径阵列在混响下 DOA 的本征难点**，正是方案里要加"时间平滑 + 置信度门控"的实证依据。
- 踩坑记录：`Beamformer.far_field_weights()` 传 `3×M` 且 z 全 0 的坐标会抛 `shapes (1,2) and (3,4) not aligned`；改传 `2×M` 正常 → **建议统一用 2D 坐标建模（本项目阵列共面）**。
- 踩坑记录：`locate_sources()` 传时域信号会报 `Mismatch in FFT length`，必须传频域张量。
- **v1.2 补测（源码构建 + 仓库自带测试）**：除了 wheel，还实测了**从源码构建**，这比 wheel 更能说明"能否在 CI 里自建"：
  1. `pip install .` 首次报 **`ValueError: invalid literal for int() with base 10: 'true'`** —— `setup.py:59` 读 `DEBUG` 环境变量并 `int()`，而本环境 `DEBUG=true`（CI 常见）→ **必须 `DEBUG=0` 才能构建**；
  2. 再次失败于 `pyroomacoustics/build_rir.c: No such file`：`--no-build-isolation` 下缺 Cython；
  3. 装 `cython<3` 后仍失败：**Cython<3 生成的 C 与 CPython 3.13 C-API 不兼容**（`_PyInterpreterState_GetConfig`、`_PyLong_AsByteArray` 签名变化）；
  4. 换 **`cython>=3`** 后**构建成功**（`pyroomacoustics-0.0.0`）。
  - 随后跑仓库自带测试子集（`tests/test_anechoic_room.py`、`tests/test_build_rir.py`、`tests/doa`）：**44 passed, 2.38 s**，仅 2D 房间弃用警告与一处病态矩阵 `LinAlgWarning`。
  - 另实测一条**评估链路**（16 kHz、4 麦 UCA r=32 mm、T60=0.3 s、单麦 SNR 5 dB）：DS 波束 **ΔSNR +5.6 dB**（1 m）、+5.7 dB（0.5 m）、+5.2 dB（0.25 m）；STOI 0.499→0.593（近场导向）/0.498（远场导向，1 m）；SRP-PHAT **DOA 误差 1.0°**（1 m 与 0.5 m）。→ 落在 `AG_incoherent=6 dB` 的理论上限**以下**，量级相符。
    - **口径限定（D-36）**：6 dB 是**非相干/纯弥散场**的 `10·log10 M` 上限；而 +5.6 dB 实测于 **T60=0.3 s 的部分相干场**（直达声占主导、反射使通道间相关性升高）**且导向角已知**。因此 5.6 dB **既不是"接近上限"的证据，也不构成"超出上限"**——两类场不能直接比大小。要判"DS 是否达到上限"，须在纯弥散场（如 T60≫1 s、声源距离 ≫ 临界距离）下复测。
- **结论**：B3 是**唯一可以既用 wheel 又用源码构建、且有完整测试套件**的仓库；CI 里自建只需记住 `DEBUG=0` + `cython>=3` 两条。

#### ⑤ 可复用点

| 交付物 | 用法 | 等级 |
|---|---|---|
| 仿真工具 | **骨架**：`ShoeBox`+材料+`compute_rir`+`simulate`，外套"场景/角度/距离/SNR 网格 + manifest 生成" | A |
| 评估工具 | `snr`/`itakura_saito`；`Beamformer.snr/udr` 做阵列固有性能校核 | A |
| C 代码生成工具 | `filters_from_weights` 的思路（频域权→时域 FIR）用于生成滤波器系数；`NLMS` 实现可作 C 移植基线 | B |
| demo | 可直接产出"仿真场景 + 增强对比"的可视化 | A |
| 文档 | RIR/材料/声速等参数有严格物理定义，可直接引用 | C |

#### ⑥ 许可证与商用风险
- `LICENSE` = **MIT**（EPFL-LCAV 2014-2017 + R. Scheibler 2018-2026）。
- 传递依赖：`samplerate`（**LGPL-2.1**）、`mir_eval`(MIT)、`python-sofa`、`soxr`(LGPL)、`sounddevice`(MIT)、`matplotlib`(PSF-based)。
- 风险判断：**工具链（独立 Python 进程）使用无传染问题**；但若把工具打包进闭源产品发行，需 SBOM 复核 LGPL 组件的重新链接义务。
- `datasets/` 只是下载器，**语料本身（TIMIT 等）有各自许可，禁止打包进交付物**。

#### ⑦ 结论
**A 级，唯一可直接依赖的仓库**，也是"仿真工具 + 评估工具"两个交付物的骨架。但它**不提供流式/GSC/定点**能力，端侧代码仍须自研。

---

### B4 `beamforming_2`（zhenyuhuang0501）

#### ① 定位
按 Benesty《Fundamentals of Signal Enhancement and Array Signal Processing》实现的 **30+ 种波束成形算法合集**，ULA（均匀线阵）为主，时域/频域双实现，附带阵列性能指标与波束图绘制。工程价值在于"**算法速查 + 指标定义**"。

#### ② 结构与关键模块

| 文件 | 内容（类） | 规模 |
|---|---|---|
| `time_domain_beamforming/fixed_beamforming.py` | `DelayAndSum`、`MaximumDF`、`RobustSuperDirective`、`MinimumNorm` | 147 行 |
| `time_domain_beamforming/adaptive_beamforming.py` | `Wiener`、`MVDR`、`Tradeoff`（含 `array_gain`/`noise_reduction_factor`/`signal_distortion_index`） | 165 行 |
| `time_domain_beamforming/differential_beamforming.py` | 一/二/三阶微分波束 | 135 行 |
| `frequency_domain_beamforming/fixed_beamforming.py` | `DelayAndSum`、`DelayAndSumChebyWin`、`MaximumDirective`、`RobustSuperdirective`、`Superdirective`、`MinimumNorm`、`Subspace`；`white_noise_gain`/`directivity`/`_array_gain_freq_response` | 312 行 |
| `frequency_domain_beamforming/adaptive_beamforming.py` | `Wiener`、`MVDR`、`Tradeoff`（`broadband_performance_dict`） | 313 行 |
| `frequency_domain_beamforming/differential_beamforming.py` | `FirstOrder/SecondOrder/ThirdOrder`（`pattern='Cardioid'/'Hypercardioid'/'Diople'`）、`CardioidSecondOrder/ThirdOrder` | 249 行 |
| `frequency_domain_beamforming/pattern_design_beamforming.py` | `LCMV`、`NullSteering`、`JointConstrainedLeastSquares`、`JointMaxWhiteNoiseGain`、`JointTradeoff`、`RegularizedLeastSquares` | 310 行 |
| `sound_field.py` | 声场模型（各向同性噪声场/点源） | — |
| `uniform_linear_arrays.py` / `parameters.py` / `descriptor.py` | 阵列几何、常量、延迟初始化代理（`LazyProperty`） | — |
| `plot.py` | 波束图绘制（**顶层 `import _tkinter`**） | — |

#### ③ 算法实现内容（值得借鉴的点）

- **阵列性能指标**（本项目评估工具可直接采用其定义）：`white_noise_gain`（WNG）、`directivity`（DF）、`front_back_ratio`（前后比）、`array_gain`、`noise_reduction_factor`、`signal_distortion_index`（SDI）——这些是"阵列固有性能"，与测试语料无关，适合做**设计校核指标**。
- **稳健超指向**：`RobustSuperDirective(d_mic, M, alpha=1, ...)`（时域）/`RobustSuperdirective`（频域）用对角加载类正则化抑制低频白噪放大 → 对我们"低频是否做超指向"的决策有直接参考。
- **微分波束**：一/二/三阶（Cardioid 系列）给出心形/超心形设计公式 → 可作为"固定小波束"的备选，端侧成本极低。
- **约束类设计**：`LCMV`、`NullSteering`、`JointMaxWhiteNoiseGain` → 概念上对应我们要的"零陷/约束"能力，但都在 ULA 假设下。

#### ④ 依赖与可运行性（实测）

- 依赖：`numpy`、`scipy`、`matplotlib`（隐含 tkinter）。
- 实测：`python test.py` 先报 `ImportError: cannot import name 'chebwin' from 'scipy.signal'`（scipy ≥ 1.13 已移除，需 `scipy.signal.windows`）；修补后报 `ModuleNotFoundError: _tkinter`（`plot.py:5` 顶层 import，无 GUI 环境必炸）；再次修补后 `test.py` 跑通（仅 Agg 警告），可生成波束图 PNG。
- 结论：**代码写于 2020 年，未随依赖演进维护**；且**算法与绘图未解耦**（算法模块 import 时就拉 tkinter），在服务器/CI 上不可直接用。
- **v1.2 复测（独立 venv，numpy 2.5.5 / scipy 1.18.1）**：共 **3 处**断裂，逐条修完后两个入口均可跑：
  1. `from scipy.signal import chebwin` → `scipy.signal.windows.chebwin`；
  2. `from scipy.linalg import pinv2` → **`pinv2` 已在 scipy≥1.9 移除**，用 `pinv` 等价替换（`time_domain_beamforming/{fixed,adaptive}_beamforming.py`）；
  3. `import _tkinter` → 装 `python3-tk`（`_tkinter` 8.6）后解决，另需 `MPLBACKEND=Agg`（无头）。
  结果：`test.py`（`Subspace` 波束图）✓；`beamforming_compare.py`（8 元 ULA `DelayAndSum` 对比）✓，仅剩 Agg 非交互警告。

#### ⑤ 可复用点

| 交付物 | 用法 | 等级 |
|---|---|---|
| 评估工具 | WNG/DF/SDI/前后比 的**指标定义**（自研实现） | C |
| C 代码生成工具 | 超指向正则化、微分波束权值公式（自研 C 实现） | C |
| 文档 | 30+ 算法一览表可作为"候选路线清单"的核对表 | C |
| 仿真工具 / demo | 不用（ULA 假设、绘图耦合） | D |

#### ⑥ 许可证与商用风险
- **无 LICENSE 文件**（已核对仓库根目录）。→ 默认保留所有权利，**不可拷贝代码进产品**。
- 代码为中文注释、Python 与绘图深度耦合，直接移植的价值本就不高。
- 风险等级：**高（法务）**；但"看公式重写"完全可行（公式来自公开教材）。

#### ⑦ 结论
**C 级**。作为"算法候选清单 + 指标定义"参考价值高；作为代码来源不可用（无许可证 + 仅 ULA + 绘图耦合 + 依赖断裂）。**建议向作者发一封授权邮件**（README 留有邮箱），成本低、可解锁这份最广的算法覆盖。

---

### B5 `Beamforming-for-speech-enhancement`（a-kojima）

#### ① 定位
**6 麦圆环阵列**的三种增强示例：delay-sum、MVDR、CGMM-MVDR。规模很小但**结构最贴近本项目**（圆环 + 16 kHz + 逐帧频域处理）；它的价值是"圆环导向矢量公式 + CGMM mask 思路 + 一份真实的 6 通道数据"。

#### ② 结构与关键模块

| 文件 | 内容 | 规模 |
|---|---|---|
| `beamformer/delaysum.py` | 圆环 DS：`get_sterring_vector(look_direction)` | 45 行 |
| `beamformer/minimum_variance_distortioless_response.py` | MVDR：`get_spatial_correlation_matrix`、`get_mvdr_beamformer` | 108 行 |
| `beamformer/complexGMM_mvdr.py` | CGMM 聚类估 mask → R_x/R_n → MVDR | 153 行 |
| `beamformer/util.py` | 分帧 STFT / 重叠相加 | 115 行 |
| `*_test.py` × 3 | 直接执行的脚本式 demo（无 main 保护） | 39 / 45 / 48 行 |
| `sample_data/` | 6 通道 wav（`20G_20GO010I_STR.CH1..CH6`） | 约 10.4 s |
| `output/` | 预置的 3 个增强结果 + `mask.png` | — |

#### ③ 算法实现内容（参数与公式）

- **阵列假设**（写死在测试脚本头部）：`SAMPLING_FREQUENCY=16000`、`FFT_LENGTH=512`、`FFT_SHIFT=256`、`MIC_ANGLE_VECTOR=[0,60,120,180,270,330]`、`MIC_DIAMETER=0.1`（半径 5 cm）、`LOOK_DIRECTION=0`。
- **导向矢量**（`delaysum.py:27-31`）：`exp(-j2πf·(D/2)·cos(θ_look−θ_m)/c)`，即**远场、共面、只解方位**的圆环模型。→ 可直接改造成我们 4 麦 r=3.2 cm 的版本（把角度表换成 [0,90,180,270]）。
- **MVDR**（`minimum_variance_distortioless_response.py:90-101`）：`inv_R = np.linalg.pinv(R)`，`b = aᴴ·inv_R·a`，`w = inv_R·a / b`；协方差来自**观测信号**（MPDR 语义），并用前后各 10 帧（`use_number_of_frames_init/final=10`）累加。
- **CGMM-MVDR**（`complexGMM_mvdr.py`）：按频点用复数高斯混合（多类）迭代估每个 T-F 点的语音/噪声归属，再分别累加 `R_x`、`R_n` 做 MVDR → **无监督 mask**。端侧算不了，但可作为离线 teacher。

#### ④ 依赖与可运行性（实测）

- 依赖：`numpy`、`soundfile`（纯 numpy 实现，无 sklearn）。
- 实测（修补 3 处现代 API 断裂后）：
  - `delaysum_test.py`、`minimum_variance_distortioless_response_test.py` **跑通**，在 `output/` 重新生成 10.4 s / 16 kHz 结果（RMS 0.123 / 0.093）；
  - `complexGMM_mvdr_test.py` 能正常进入 EM 迭代（仅有 `ComplexWarning`，因 Hermitian 矩阵行列式为实数，无害），但**纯 Python 逐频点 EM 极慢：本机 > 5 min 仍未跑完 10.4 s 音频**。→ 这本身就是一条结论：CGMM mask **只能做离线 teacher，不可能端侧**。
- 断裂点（写于 2019，面向 numpy<1.20 / scipy<1.12）：
  1. `scipy.signal.hanning` → 已移除，改 `scipy.signal.windows.hann`（`util.py:38/58/77`）；
  2. `np.int` → 已移除，改 `int`（`util.py:42/43/45/62/63/65`、`delaysum.py:33`、`mvdr.py:39/51/93`）；
  3. `np.complex` → 已移除，改 `complex`。
- 结论：**算法本身健康，只是依赖未锁定**；如果要复用，需 pin `numpy<1.24, scipy<1.12` 或做上述 3 类机械替换。
- **v1.2 复测（独立 venv，numpy 2.5.5 / scipy 1.18.1 / soundfile / matplotlib）**：断裂点比 v1.1 记录的多一处 —— `util.py` 里用的是 `import scipy.signal as sg` 然后 `sg.hanning(...)`，因此只改 `signal.hanning` 抓不到，必须改成 `sg.windows.hann(...)`。补齐后**三个脚本全部跑通**：`delaysum_test.py` / `minimum_variance_distortioless_response_test.py` 静默完成并重写 `output/enhanced_speech_{delaysum,mvdr}.wav`（332,332 B）；`complexGMM_mvdr_test.py` 打印 `iter 1/20 … 20/20` 完成，产出 `enhanced_speech_cgmm.wav`（332,588 B）与 `mask.png`（602,461 B）。→ 端到端可用，但 CGMM 的耗时仍是"离线 teacher"级别。

#### ⑤ 可复用点

| 交付物 | 用法 | 等级 |
|---|---|---|
| C 代码生成工具 | 圆环导向矢量公式（远场共面）与 MVDR 求解顺序（pinv + 归一化） | C |
| 仿真工具 | 示例数据可做"冒烟测试"输入（**但不入正式评测集**，来源不明） | C |
| demo | 三种方法的"同源对比"结构值得照搬到我们的 demo | C |
| 文档 | 6 麦 D=10 cm 与 4 麦 D=6.4 cm 的对比（孔径对增益/分辨率的影响）可写入文档 | C |

#### ⑥ 许可证与商用风险
- **无 LICENSE 文件**。→ 不可拷贝代码。
- `sample_data/` 音频来源未标注（文件名为会议语料命名风格），**版权与隐私状态不明**，只能本地冒烟测试。
- 风险等级：**高（法务）**。

#### ⑦ 结论
**C 级**。结构与参数最贴近本项目，是"读公式"的好样本；代码不可用。**其 6 麦 D=10 cm 恰好可作为"更大孔径能多拿多少"的对照实验**。

---

### B6 `beamforming`（MATLAB 声学相机）

#### ① 定位
**声源成像/声学相机**：对阵列采集做互谱矩阵（CSM）+ 扫描面聚焦，得到声源分布图，再用 DAMAS/CLEAN-SC 反卷积提高分辨率。**不是语音增强**，但它的导向矢量与波束图计算是通用阵列工具。

#### ② 结构与关键模块（4245 行 .m，42 文件）

| 文件 | 作用 | 行数 |
|---|---|---|
| `algorithm/arrayFactor.m` | 阵列因子/波束图（1D/2D/3D 阵列） | 175 |
| `algorithm/deconvolutionCleanSC.m` / `deconvolutionClean.m` | CLEAN-SC / CLEAN 反卷积 | 135 / 122 |
| `algorithm/createSignal.m` | 多源同频信号合成（验证用） | 74 |
| `algorithm/steeringVector.m` | `steeringVector(xPos,yPos,zPos,f,c,thetaScan,phiScan)`：**任意 3D 阵列**、含仰角/方位 | 71 |
| `algorithm/deconvolutionDAMAS.m` | DAMAS 迭代反卷积 | 66 |
| `algorithm/convertTimeSignalToFrequencySignal.m` | 频域转换 | 61 |
| `algorithm/steeredResponseDelayAndSumOptimized.m` | DS 扫描（优化版） | 60 |
| `algorithm/CSM.m` | 互谱矩阵 | 53 |
| `algorithm/steeredResponseMusic.m` | MUSIC 扫描 | 43 |
| `algorithm/steeredResponseDelayAndSum.m` / `steeredResponseMinimumVariance.m` / `functionalBeamforming` | 各类扫描响应 | 38 / — |
| `algorithm/weightingVectorMinimumVariance.m` | MV 权值 | — |
| `examplesBeampattern.m` / `examplesSteeredResponse.m` | 波束图/扫描示例（含 20 元圆环 r=0.6 m） | — |

#### ③ 算法实现内容
- 核心是**频率域扫描**：对扫描面上每个网格点算导向矢量 `e`，`S = wᴴRw`；DS 用 `w = e/M`，MV 用 `w = R⁻¹e/(eᴴR⁻¹e)`。
- 反卷积（DAMAS / CLEAN-SC）：把"阵列点扩散函数"当作卷积核迭代去卷 → 与语音增强目标不同，**本项目不用**。
- 对本地有价值的只有：`steeringVector`（3D 任意阵列、仰角+方位双维）与 `arrayFactor`（波束图）。

#### ④ 依赖与可运行性（v1.2：已装 Octave 实跑）
- 纯 `.m`，无第三方依赖。**v1.2 实测：Debian 装 `octave 9.4.0` + `octave-signal 1.4.6` + `octave-statistics 1.7.3` + `octave-control 4.1.1` 后，两个示例脚本均跑通**（在 `/tmp/oct/beamforming` 副本中，`graphics_toolkit('qt')` + `set(0,'defaultfigurevisible','off')` + `print(...,'-dpng')`）：
  - `examplesBeampattern.m` → **6 张波束图**（PNG，62~281 KB），无错误；
  - `examplesSteeredResponse.m` → **13 张图**（含 20 元圆环、ULA、平面阵的 DS 扫描响应），无错误。
- **必须打的兼容补丁（共 4 类，均在 /tmp 副本，仓库零改动）**：
  1. **MATLAB HG2 属性语法**（`fig.Color='w'`、`ax.XLim=...`）Octave 不支持
     → `set(h,'Prop',v)` / `get(h,'Prop')`：写入 **264 处**、读取 **13 处**（自动正则改写+人工核对）；
  2. `colorbar(ax,'northoutside','direction','reverse')` → Octave 要求位置参数在最后且不支持 `direction`，改为 `colorbar(ax,'northoutside')`；
  3. `colormap(fig,cmap)` → Octave 只接受 **axes** 句柄，改为 `colormap(ax,cmap)`；
  4. `addlistener(uicontrol,'ContinuousValueChange',...)` → Octave 无此事件，用一个空实现 `octAddListener` 垫片（交互功能在批处理中不需要）。
- **算法层单独数值校核（4 麦 UCA r=32 mm、`phi` 扫描、单源 CSM）**：DS 主瓣 −3 dB 宽度 **291.5°@1 kHz / 112.5°@2 kHz / 74.0°@3 kHz / 59.0°@3.75 kHz**；**3.75 kHz 起 90° 方向出现栅瓣**（`S(90°)=0.36`），与 `f_alias=c/(2·d_min)=3.79 kHz` 一致；`steeringVector / steeredResponseDelayAndSum / steeredResponseMusic / weightingVectorMinimumVariance` 全部可调用。
- **一处语义坑（重要）**：`weightingVectorMinimumVariance` 返回的 MV 权与 `steeredResponseDelayAndSum(R,e,w)` 组合时，该函数把 `w` 当作**逐阵元复权叠加在导向矢量上**（`(w∘e)ᴴR(e∘w)`），**不是标准 `wᴴRw`**；直接用它画"MVDR 波束图"会得到近似全向的假结果。→ 只能用它取权，再自己按 `wᴴRw` 算响应。

#### ⑤ 可复用点

| 交付物 | 用法 | 等级 |
|---|---|---|
| 文档 | 3D 阵列导向矢量与波束图定义，用于"阵列设计校核"章节 | C |
| 评估工具 | 波束图/WNG 曲线（可用 Python 自研，参考其扫描定义） | C |
| C 代码生成 / demo / 仿真 | 不用（MATLAB、面向成像） | D |

#### ⑥ 许可证与商用风险
- **无 LICENSE 文件**；且 MATLAB 为商业软件（部署需 MATLAB Compiler 许可）。
- 风险等级：**中**（不用于产品即无风险；但要避免"参考其代码"变成"翻译其代码"）。

#### ⑦ 结论
**C 级，仅作离线校核参考**。反卷积部分与本项目无关，`steeringVector` 的 3D 定义可作为我们阵列建模的交叉验证。

---

### B7 `Sound_Localization_Algorithms`

#### ① 定位
"经典声源定位算法集合"的教学资料库（含中文讲解与论文 PDF）。**声明的算法与实际的代码资产严重不匹配**。

#### ② 结构与关键模块（375 行 .m + 133 行 .py）

| 目录 | 实际内容 | 判断 |
|---|---|---|
| `GCC-PHAT/` | **只有 README.md，无任何代码** | 名不副实 |
| `SRP-PHAT/` | **只有 README.md，无任何代码** | 名不副实 |
| `MUSIC-DOA-Estimation/` | `1_simulate_source_signal.py`、`2_simulate_recieved_signal.py`、`3_DOA_estimation_MUSIC.py`、`MUSIC.ipynb` | 但参数为 `fc=1e6, fs=1e7, c=3e8, d=150` → **射频/雷达场景，不是音频** |
| `MUSIC+ESPRIT+MVDR+MinNorm+Beamforming/` | `DOA.m`：ULA、BPSK 符号、`d=0.5λ` 窄带仿真 | 教科书窄带阵列，非语音 |
| `MUSIC_implement1/` `MUSIC_implement2/` `root-MUSIC/` | 若干 `.m`（`implement-2.m`、`doa_music.m`、`rootMUSIC.m`） | 窄带 MUSIC 变体 |
| `Beamforming/` | `beamfoming.m` + 3 张图 | 单文件演示 |
| `MUSIC算法讲解/` | 7 张图 + README（中文讲解） | 教学 |
| 根目录 | 对比论文 PDF | 教学 |

#### ③ 算法实现内容
标准窄带阵列信号处理：ULA 导向矢量 `a(θ)=exp(-j2πd·n·sinθ/λ)`、协方差 `R=XXᴴ/K`、特征分解、MUSIC 谱 `1/(aᴴE_nE_nᴴa)`、Root-MUSIC 多项式求根、ESPRIT 旋转不变性。**全部是窄带、远场、ULA 假设**，与"16 kHz 宽带语音 + 4 麦圆环 + 混响"差距很大。

#### ④ 依赖与可运行性（v1.2：Octave + Python 双实跑）
- **MATLAB 部分（Octave 9.4）**：5 个 `.m` **全部跑通**，无语法补丁（原样运行）：
  - `MUSIC+ESPRIT+MVDR+MinNorm+Beamforming/DOA.m` → 4 张图，OK；
  - `MUSIC_implement1/implement-2.m` → 首次报 `'awgn' undefined`（**缺通信工具箱**）；装 `octave-communications 1.2.7` 后 `pkg load communications` → 2 张图，OK；
  - `MUSIC_implement2/doa_music.m` → 1 张图，OK；
  - `root-MUSIC/rootMUSIC.m` → 无图，**打印估计结果 `45.179° / 59.965°`**，OK；
  - `Beamforming/beamfoming.m` → 3 张图，OK。
- **Python 部分**：3 个脚本按顺序（1→2→3）跑通，输出 `(5,100)` 源信号、`(10,5)` 导向矩阵、`(10,10)` 协方差、MUSIC 谱；**但参数是 `fc=1e6, fs=1e7, c=3e8, d=150`（射频/雷达）**，跑通对音频无意义。
- 结论：**"能跑"≠"有用"**——这正是本仓库被判 D 级的证据：代码可执行，但假设（窄带、远场、ULA、射频参数）与本项目不匹配。

#### ⑤ 可复用点
| 交付物 | 用法 | 等级 |
|---|---|---|
| 文档 | 中文 MUSIC 讲解 + 论文对比表，可作为团队培训材料 | C |
| 其余 | 不用 | D |

#### ⑥ 许可证与商用风险
- **无 LICENSE 文件**；根目录还带一份第三方论文 PDF（版权属原作者/期刊）。
- 风险等级：**中**（不用即无风险；PDF 不要随交付物分发）。

#### ⑦ 结论
**D 级**。它的"算法清单"看起来诱人（GCC-PHAT/SRP-PHAT/MUSIC/ESPRIT/MVDR），但**两个目录只有 README、Python 脚本是射频参数、MATLAB 是窄带 ULA**。DOA 相关能力 `pyroomacoustics` 已完整覆盖且质量更高 → **优先用 pyroomacoustics**。

---

### B8 `usb_4_mic_array`（ReSpeaker v2 / XVF3000）

#### ① 定位
USB 4 麦阵列（XVF3000 芯片）的**主机侧工具集**：DSP 参数读写（`tuning.py`）、固件升级（`dfu.py`）、ODAS 配置模板、几个采集/演示脚本。**它不是算法实现**，但提供了三样关键东西：**几何真值、出厂算法参数语义、可对照的产品级输出**。

#### ② 结构与关键模块（1165 行 Python）

| 文件 | 内容 | 价值 |
|---|---|---|
| `tuning.py` | **40 个 DSP 参数**的寄存器地址/类型/范围/读写属性（`PARAMETERS` 字典） | ★★★ 出厂算法能力清单 |
| `dfu.py` / `dfu_windows.py` | USB DFU 固件升级（pyusb） | ★ |
| `odas.cfg` | ODAS 的完整配置：**麦克风坐标、采样率、hop、SSL/SST/SSS 参数** | ★★★ 几何真值 + 参数参考 |
| `1_channel_firmware.bin` / `6_channels_firmware.bin` / `MicArrayV3_firmware/*` | 固件二进制 | 仅烧录，禁止反编译 |
| `test/kws.py` | pocketsphinx 关键词识别演示（用出厂 1ch 输出） | ★ 唤醒率评估参考 |
| `test/rms.py` / `test/echo.py` / `test/player.py` | 电平/回声/播放测试 | ★ 采集与自测 |
| `README.md` | 通道定义、固件矩阵、DFU 注意事项 | ★★★ 接口语义 |

#### ③ 关键事实提取（本项目直接可用）

**（1）阵列几何真值**（`odas.cfg` 的 `mics` 段）：

```
Mic2: (-0.032, 0.000, 0)
Mic3: ( 0.000,-0.032, 0)
Mic4: ( 0.032, 0.000, 0)
Mic5: ( 0.000, 0.032, 0)
```

→ **4 麦均匀圆环，半径 3.2 cm**；对边间距 **6.4 cm**；相邻间距 **4.53 cm**。由物理量可推出：

| 量 | 值 | 与方案假设 A1（r=3.25 cm）对比 |
|---|---|---|
| 最大通道时延（对边） | 0.064/343 = **186.6 µs ≈ 2.99 samples @16k** | 一致（方案写 3.03） |
| 相邻通道最大时延 | 0.0453/343 = **132 µs ≈ 2.11 samples** | 一致（方案写 2.14） |
| 空间混叠频率 | c/(2·0.0453) = **3.79 kHz** | 一致（方案写 3.7 kHz） |

→ **方案 A1 的假设被此仓库的配置数据证实，误差 < 2%**；后续可直接用 `r=0.032 m` 替换假设值。

**（2）采集配置**：`fS=16000`、`hopSize=128`、`nBits=16`、`nChannels=6`；`mapping: map=(2,3,4,5)` 表示 6 通道里的 2–5 路对应 4 只麦克风原始数据。

**（3）出厂算法能力边界**（`tuning.py` 的 40 个参数按族归并）：

| 族 | 参数 | 含义 |
|---|---|---|
| AEC | `AECFREEZEONOFF`、`AECNORM`、`AECPATHCHANGE`、`AECSILENCELEVEL/MODE`、`NLAEC_MODE`、`TRANSIENTONOFF`、`GAMMA_E/ETAIL/ENL`、`NLATTENONOFF`、`ECHOONOFF` | 有**非线性回声消除 + 残余回声抑制** |
| NS | `STATNOISEONOFF`、`GAMMA_NS`、`MIN_NS`、`NONSTATNOISEONOFF`、`GAMMA_NN`、`MIN_NN`、`CNIONOFF`、`FREEZEONOFF` | **平稳 + 非平稳噪声抑制**，有增益下限 |
| AGC | `AGCONOFF`、`AGCMAXGAIN`(≤60 dB)、`AGCDESIREDLEVEL`(−23 dBov)、`AGCGAIN`、`AGCTIME`(0.1 s) | 出厂就有 AGC |
| VAD/DOA | `VOICEACTIVITY`、`SPEECHDETECTED`、`DOAANGLE`(0–359, **只读**) | **只有"当前方位角"一个输出，无置信度** |
| ASR 专用 | `*_SR` 系列（`GAMMA_NS_SR`、`MIN_NS_SR`、`GAMMAVAD_SR`） | 为识别链路单独调的一套参数 |

→ 两个直接结论：
- 出厂已具备 AEC/NS/AGC/DOA，**我们的 B4 基线不是"裸麦"，而是一套成熟 DSP**，必须正面对标；
- 但**DOA 只暴露一个角度、无置信度、无多源**，我们能做的差异化就在这里（置信度、平滑、多波束）。

**（4）通道语义**（README）：6 通道固件时 `ch0 = 处理后的 ASR 通道`、`ch1–4 = 4 只麦原始数据`、`ch5 = 播放`。

#### ④ 依赖与可运行性
- `requirements.txt`：`pyusb==1.0.2`、`click==7.0`（**钉死很老的版本**，pyusb 1.0.2 在新 Python 上常需手动装 libusb 后端）。
- 必须**真机**（USB VID/PID 匹配）才能读写参数；本环境无设备 → 未实测。
- `test/kws.py` 额外需要 `pocketsphinx` + `pyaudio`。
- 结论：**只能在有硬件的台式机上验证**；在 CI 里不可自动化。这一点必须写进计划（采集与联调依赖硬件工位）。
- **v1.2 实测**：独立 venv 装 `pyusb==1.0.2 + click==7.0` 成功（在 py3.13 上可安装，无需降级 Python），`python tuning.py --help` 输出 **`No device found`** → 与"必须真机"的判断一致，且**报错位置明确（枚举不到 USB 设备），不是依赖问题**。

#### ⑤ 可复用点

| 交付物 | 用法 | 等级 |
|---|---|---|
| 仿真工具 | `odas.cfg` 的几何/采样参数作为**仿真输入的默认值** | A |
| 评估工具 | 出厂 1ch 输出作为**基线 B4**；`test/kws.py` 作为唤醒率评估的起点 | A |
| demo | 用 6ch 固件采集 4 路原始数据，做"我们 vs 出厂"的同源对比 | A |
| C 代码生成工具 | `tuning.py` 的**参数语义命名**（`GAMMA_NS`、`MIN_NS` 这类）可沿用，降低与硬件团队沟通成本 | C |
| 文档 | 固件/通道/DFU 矩阵与注意事项可直接引用 | C |

#### ⑥ 许可证与商用风险
- 仓库 `LICENSE` = **Apache-2.0**，但**只覆盖仓库内的脚本/配置**。
- `*.bin` 固件是 **XMOS/Seeed 的专有二进制**：Apache-2.0 **不覆盖**；禁止反编译、禁止把其 DSP 算法"提取"成自有实现、禁止再分发固件用于非该硬件产品。
- `tuning.py` 的寄存器地址/参数语义属于**接口约定**，可借鉴命名与取值范围，但不能据此推断算法实现。
- 风险等级：**中**（工具侧安全；固件侧有明确红线）。

#### ⑦ 结论
**A（工具）+ C（参数语义）级**。它是本项目**唯一能拿到"真实几何 + 真实采集 + 产品级对标"**的仓库，价值极高；但**绝不能把固件当算法来源**。

---

### B9 `BF-design-with-DL`

#### ① 定位
**毫米波大规模 MIMO 混合预编码**的深度学习设计（论文《Beamforming Design for Large-Scale Antenna Arrays Using Deep Learning》, IEEE WCL 2019）：用 BFNN 从估计信道 CSI 直接回归模拟波束权值。**与音频、与麦克风阵列无关**。

#### ② 结构与关键模块（702 行）

| 文件 | 内容 | 行数 |
|---|---|---|
| `channel_gen_LOS.m` | 毫米波 LOS 信道生成（MATLAB） | 242 |
| `power_allocation.m` | 功率分配（对比方案） | 63 |
| `HybridPrecoding.m` | 混合预编码对比（MATLAB） | 61 |
| `train.py` / `train_v2.py` | BFNN 训练（TF1.12 / TF2.3） | 62 / 62 |
| `test.py` / `test_v2.py` | 测试 | 58 / 58 |
| `utils.py` / `utils2.py` | `trans_Vrf`、`Rate_func`、`mat_load` | 43 / 43 |
| `train_set/example/{train,test}` | `.mat` 形式的 CSI 数据（**极小样例**） | 64 KB |
| `temp_trained.h5` | 预训练权重 | 328 KB |

#### ③ 算法实现内容
输入 `[Re(H_est); Im(H_est)]`（估计 CSI 的实虚部），输出模拟波束矩阵 `V_RF`；损失函数 = 负的可达速率（`Rate_func`），用无监督方式逼近全数字最优。天线数、载频、信道模型全是毫米波参数（GHz、ULA/UPA、Saleh-Valenzuela 信道）。

#### ④ 依赖与可运行性（v1.2：MATLAB 部分已实跑，Python 部分实测到具体失败点）
- **`.m` 部分（Octave 9.4）**：4 个文件中 **3 个跑通**：
  - `gen_samples.m` → 跑通，耗时 **29.6 s**，产出 `pcsi.mat`（1,113,582 B，`100×4×64` complex double）与 `ecsi.mat`（1,026,174 B）；**但必须先补一个仓库里不存在的 `mytoc.m`**（`channel_gen_LOS.m:231` 调用 `mytoc(t1,ITER)`，作者未提供）——即**该仓库在原版 MATLAB 下也跑不通**；
  - `HybridPrecoding.m`（函数）→ 用 `Fopt(64×4)` 调用成功，输出 `64×4`，`‖F‖=2.0`；
  - `power_allocation.m`（函数）→ 参数一致时（`G_BS=G_MS=192, K=4, Num_paths_est=3`）成功，输出 `1×3`、`sum=1.0`；**参数不一致时会在 `G_BS/(Num_paths_est·K^t)` 处得到非整数索引并报 `conversion of 21.3333 to int64_t value failed`**（MATLAB 同样会报错，属调用约束而非 Octave 差异）。
- **Python 部分（TF）**：用 `uv` 装 **CPython 3.8 + tensorflow 2.3.0 + numpy 1.18.5 + h5py 2.10.0**（还需 `protobuf==3.20.3`，否则 TF 导入即报 protobuf 版本错）。结果：
  - `import tensorflow` ✓（0.0 版本下 `libcudart.so.10.1` 缺失只是警告，CPU 可跑）；
  - `train.py` → 模型能建起来（`model.summary()` 打印正常），训练在第 1 步报 **`InvalidArgumentError: Incompatible shapes: [9] vs [64]` @ `Lambda(trans_Vrf)` 内的 `MatMul`**；
  - `test.py` → 先因**硬编码 Windows 路径** `F:\google_driver\BFNN\data sets/20db./20db.h5` 失败（任何非作者机器必错），改为 `./temp_trained.h5` 后报 **`In[0] and In[1] must have compatible batch dimensions: [10,1,64] vs [64,10,1]` @ `utils.py:28`**。
  - → **实证了 README 自己的那句话："the API batch_dot is different from tensorflow 1"**：TF1.12 的 `batch_dot` 转置语义与 TF2 不同，代码没有做兼容分支，因此**在 TF2.3 下不可运行**；TF1.12 只有 py≤3.7 的 wheel，本环境（3.13）无法安装。
- 结论：**MATLAB 生成链路可跑（并有缺失文件），Python 训练/测试链路在 TF2 下断裂**；两者都不影响本项目的技术结论（见 ⑦）。

#### ⑤ 可复用点
| 交付物 | 用法 | 等级 |
|---|---|---|
| 文档 | 仅"用 DNN 直接回归波束权值 + 以系统性能为 loss"这一方法论，可在 P2 神经波束章节引用 | C |
| 其余 | 不用 | D |

#### ⑥ 许可证与商用风险
- **无 LICENSE 文件**；且论文/代码属学术产出，商用需谨慎。
- 风险等级：低（只要不用），但**必须在总体计划里显式排除**——否则极易被误当成"神经波束成形骨架"（名字就叫 BF-design-with-DL）。

#### ⑦ 结论
**D 级，明确排除**。名字最像，内容最不相关。这是本次逐仓分析最值得写进结论的一条"防误用"。

> v1.2 补充：即便它**能跑**（`.m` 部分实测 3/4 通过），也只是**毫米波信道生成 + 混合预编码**的数值流程，与"麦克风阵列 + 语音"没有可迁移的算法结构（天线导向矢量 = 窄带远场同一公式，但信道模型、指标、优化目标全不同）。**唯一可借鉴的是方法论**：*"用 DNN 直接回归波束权值、以系统性能（速率/可懂度）作 loss"*——这一条已在方案 §12.2 的"神经波束 P2"里引用。

---

## 3. 横向对比

### 3.1 按"本项目需要的 6 项能力"打分

| 能力 | B1 beamformers | B2 BeamformIt | B3 pyroomacoustics | B4 bf_2 | B5 BForSE | B6 MATLAB | B7 SoundLoc | B8 usb | B9 BF-DL |
|---|---|---|---|---|---|---|---|---|---|
| 房间/阵列仿真 | — | — | **★★★** | ★ | — | ★ | — | — | — |
| DOA 算法 | — | **★★★**(TDOA+Viterbi) | **★★★** | — | ★ | ★ | ★(无代码) | ★(只读角度) | — |
| 增强波束（DS/MVDR/GSC） | ★★(MVDR/GEV) | ★★(加权 DS) | ★★(RAKE 系列) | ★★(30+) | ★★(DS/MVDR/CGMM) | ★(成像用) | — | ★(黑盒) | — |
| 单通道后滤波 | ★(MWF) | — | ★★(谱减/维纳) | ★(Wiener) | — | — | — | ★(黑盒 NS) | — |
| 评估指标 | — | ★(质量开关) | ★★(snr/IS) | **★★★**(WNG/DF/SDI) | — | — | — | ★(KWS demo) | — |
| 流式/端侧/定点 | — | ✔C++离线 | — | — | — | — | — | 固件(不可用) | — |

**关键结论：6 项能力没有任何一个仓库能"整包提供"；且"流式/端侧/定点"这一列全部为空**——这正是"自研 + 代码生成工具"的必要性来源。

### 3.2 能力缺口清单（必须自研）

| # | 缺口 | 现状 | 自研范围 |
|---|---|---|---|
| G1 | **流式实时框架**（帧状态机、协方差递归、权重插值、双缓冲） | 无（B2 文件批处理、B3 批处理、其余脚本） | 全新 |
| G2 | **GSC（阻塞矩阵 + 自适应抵消 + 冻结策略）** | 无完整实现（B3 只有 NLMS 内核） | 全新（借 B3 的 NLMS + B4 的约束设计思路） |
| G3 | **4 麦小圆环的专用参数集** | 无（B5 是 6 麦 D=10 cm） | 全新 |
| G4 | **定点/量化与一致性回归** | 无 | 全新 |
| G5 | **降级/看门狗机制** | 无 | 全新 |
| G6 | **评估闭环**（STOI/PESQ/唤醒率/DOA→报告） | B3 只有 snr/IS/谱失真；无 STOI | 自研 + `pystoi`/`pesq` |
| G7 | **代码生成工具** | 无 | 全新 |
| G8 | **阵列几何 → 导向矢量 → C 系数 的自动链路** | 无（B3 有 `filters_from_weights` 雏形） | 自研（借 B3 思路） |

### 3.3 依赖与运行环境现状（本机实测）

| 项 | 状态 | 影响 |
|---|---|---|
| Python | 3.13.5 | B4/B5 需要老版 numpy/scipy 或打补丁 |
| numpy/scipy/soundfile | 初始**均未安装**（PEP 668 限制） | 需 venv；工具链要自带依赖锁定 |
| gcc/g++/cmake/make | **已安装**（14.2.0 / 14.2.0 / 3.31.6 / 4.4.1） | B2 已可编译；B3 仍优先用 wheel |
| libsndfile | 运行库 + **开发包头文件（1.2.2）** | B2 编译已具备条件 |
| MATLAB / Octave | **Octave 9.4.0 已装**（+ signal 1.4.6 / statistics 1.7.3 / control 4.1.1 / communications 1.2.7） | B6/B7/B9 的 `.m` **已全部实跑**（B6 需 4 类兼容补丁，B7 原样可跑） |
| TF 1.12 / 2.3 | TF 2.3.0 **可在 py3.8 装**（uv 提供 CPython 3.8.20）；TF1.12 需 py≤3.7，未装 | B9 的 Python 链路**实测到具体失败点**（`batch_dot` 语义差异），结论不变（仍排除） |

---

## 4. 复用结论矩阵（映射到 5 个交付物）

| 交付物 | 直接依赖（A） | 结构蓝本（B） | 仅参考（C） |
|---|---|---|---|
| **阵列原始数据仿真工具** | `pyroomacoustics`（Room/材料/RIR/simulate）、`usb_4_mic_array/odas.cfg`（几何/采样默认值） | — | B6 的 3D 导向矢量定义（交叉验证） |
| **阵列算法 C/C++ 代码生成工具** | — | `BeamformIt`（TDOA/Viterbi/权重平滑/增益归一）、`pyroomacoustics`（NLMS、频域权→FIR、`filters_from_weights`）、`beamformers`（MVDR 求解顺序、对角加载） | B4（超指向/微分波束公式、WNG/DF 定义）、B5（圆环导向矢量公式） |
| **跑通并展示效果的 demo** | `pyroomacoustics`（仿真场景）、`usb_4_mic_array`（真实 4 通道采集） | B2（传统方法对照）、B5（三法同源对比结构） | — |
| **评估工具** | `pyroomacoustics.metrics`、`pystoi`、`pesq`、`usb_4_mic_array/test/kws.py`（唤醒率起点） | B2（信号质量开关思路）、B4（WNG/DF/SDI 指标定义） | B1（Oracle 上界） |
| **完整文档** | — | B2（参数语义：margin/window/scroll/nbest）、B8（DSP 参数族命名） | B7（中文讲解，培训用）、B9（神经波束方法论） |

---

## 5. 许可证与商用风险汇总

| 仓库 | 许可证文件 | 许可证 | 传递依赖风险 | 可用方式 | 风险 |
|---|---|---|---|---|---|
| `pyroomacoustics` | `LICENSE` | **MIT** | `samplerate`(LGPL-2.1)、`soxr`(LGPL)、`mir_eval`(MIT)、`python-sofa` | 工具链直接依赖 | 低 |
| `beamformers` | `LICENSE.md` | **MIT** | numpy/scipy/soundfile→libsndfile(LGPL-2.1) | 工具链依赖 / 公式移植 | 低 |
| `BeamformIt` | `docs/license.txt` | **Apache-2.0** + FFTReal(WTFPL) | **libsndfile(LGPL-2.1)** 必须链接 | 工具侧编译（基线）/结构重写 | 中低 |
| `usb_4_mic_array` | `LICENSE` | **Apache-2.0（仅脚本）** | pyusb(LGPL? GPL? 见下) | 工具/采集 | 中 |
| `beamforming_2` | **无** | 保留所有权利 | — | **只读** | **高** |
| `Beamforming-for-speech-enhancement` | **无** | 保留所有权利 | — | **只读** | **高** |
| `beamforming`(MATLAB) | **无** | 保留所有权利 + MATLAB 商业许可 | — | 只读/离线 | 中 |
| `Sound_Localization_Algorithms` | **无** | 保留所有权利（含第三方论文 PDF） | — | 只读 | 中 |
| `BF-design-with-DL` | **无** | 保留所有权利 | TF1.12（Apache-2.0） | 不用 | 低（但须显式排除） |

补充说明：
1. **pyusb 的许可证需在 SBOM 中确认**（历史上为 BSD 派生，但 `usb_4_mic_array` 钉在 `pyusb==1.0.2`，应核对实际随包 LICENSE），仅工具侧使用即可规避。
2. **固件二进制不受仓库 Apache-2.0 覆盖**：`*.bin` 的再分发/反编译都有独立风险。
3. **语料与音频样本**：`pyroomacoustics/datasets` 只是下载器；`Beamforming-for-speech-enhancement/sample_data` 来源不明。两者都**不可进入交付物**。
4. **对外宣传口径**：PESQ 涉及 ITU-T P.862 专利声明，`pesq` 包 MIT 但标准使用有边界；对外建议用 STOI/DNSMOS + 主观抽听。

---

## 6. 本文如何驱动方案（逐条溯源）

方案（ALG-PLAN-001）里的每个关键取舍，都能追到本文的一条证据：

| 方案结论 | 本文证据 |
|---|---|
| 主链骨架选 **DS（兜底，永远可用）**；**GSC 为默认候选、需基准验证后才定主线**（§2.5、§12） | B1：`MVDR()` 实为 MPDR（协方差取混合信号）→ 目标自消风险；B2：工业级方案用的是"加权 DS + 稳健平滑"，不是 MVDR；B4：稳健超指向需正则化才可用 |
| **DOA 以 SRP-PHAT 为稳健默认候选，GCC-PHAT 降为低成本基线**（§13） | B2：两级 Viterbi + N-best 是成熟做法（`tdoa.cc:698/766`）；B3 实测：混响下 SRP 会出镜像解（估 227° vs 真 35°）→ 必须配平滑与置信度门控 |
| **后滤波是必须项**（§2.3） | B1：弥散场下 MWF/后滤波贡献显著（Oracle 上界可量化）；B3：`denoise/` 三种方法可直接借用 |
| **不做神经波束（第一版）**（§2.2） | B9：唯一 DL 仓库是毫米波且不可运行；B5：CGMM mask 也只是离线 teacher |
| **阵列几何按 profile 建模（R1 = UCA-4 / r=32 mm / 16 kHz；混叠 3.79 kHz、TDOA 2.99 samples）**（§3.2 的 R1，已非全局假设） | B8 `odas.cfg` 的实测坐标（±32 mm）；v1.0 起这些数字只对 R1 成立 |
| **B2 基线必须编译 BeamformIt**（§5.2） | B2：**v1.1 已实装编译并跑通**（gcc14 + libsndfile-dev，+4.9 dB、RTF 0.28），见 B2 ④ 与附录 A.2 #12–#17 |
| **B4 是产品级上限基线**（§3.3） | B8：出厂已具备 AEC/NS/AGC/DOA（40 个参数），不是裸麦 |
| **仿真工具用 pyroomacoustics 封装**（§6.5） | B3：ISM 7 ms/RIR、DOA 0.02 s、wheel 可装、MIT |
| **评估工具需自带 STOI/PESQ**（§3.4） | B3：`metrics.py` 无 STOI、`pesq()` 依赖未分发的二进制 |
| **5 个仓库只能读不能抄**（§4） | 本文 §5 的许可证核对结果 |
| **`BF-design-with-DL` 显式排除**（§4.2） | B9：毫米波 CSI→波束，与音频无关且不可运行 |

---

## 附录 A：可复现的实测记录

### A.1 环境
```
Python 3.13.5 / venv at /tmp/venv-tools；另 7 个按仓库隔离的 venv（/tmp/venv-<repo>）
numpy 2.5.3, scipy 1.18.0, pyroomacoustics 0.11.0(wheel) + 源码构建(0.0.0)
gcc/g++ 14.2.0, make 4.4.1, cmake 3.31.6, libsndfile1-dev 1.2.2, pkg-config  （v1.1 起已安装）
Octave 9.4.0 + signal 1.4.6 / statistics 1.7.3 / control 4.1.1 / communications 1.2.7（v1.2 已装，B6/B7/B9 实跑）
TensorFlow：2.3 可装（py3.8 + protobuf pin，B9 于 TF2 下 `batch_dot` 断裂）；**1.12 不可装**（仅支持 py≤3.7）
评估链：pystoi 0.4.x / pesq 0.0.4（需 python3.13-dev）/ soundfile / matplotlib 均可用
注：apt 默认源(mirrors.volces.com:80)不可达，需改用 HTTPS 镜像 + 本地 HTTP 代理(127.0.0.1:18080)，见 A.5
注：本环境块与正文一致；旧句"无 MATLAB/Octave；TF 1.12/2.3 不可安装"已作废（D-24）
```

### A.2 命令与结果

| # | 仓库 | 命令 | 结果 |
|---|---|---|---|
| 1 | B1 | `python -m unittest beamformers.tests.test_beamformers -v` | `Ran 1 test ... OK`（0.743 s） |
| 2 | B5 | `python delaysum_test.py` | `AttributeError: scipy.signal has no attribute 'hanning'` |
| 3 | B5 | 替换 `sg.hanning→sg.windows.hann` 后重跑 | `AttributeError: np.int` |
| 4 | B5 | 再替换 `np.int→int` 后重跑 | `AttributeError: np.complex` |
| 5 | B5 | 再替换 `np.complex→complex` 后重跑 | DS 与 MVDR 两个 demo 成功（10.4 s/16 kHz）；CGMM demo 进入 EM 但 >5 min 未完成 |
| 6 | B4 | `python test.py`（MPLBACKEND=Agg） | `ImportError: cannot import name 'chebwin'` |
| 7 | B4 | 改 `scipy.signal.windows` 后重跑 | `ModuleNotFoundError: _tkinter` |
| 8 | B4 | 给 `import _tkinter` 加 try/except 后重跑 | 跑通（仅 Agg 警告） |
| 9 | B3 | `pip install pyroomacoustics`（PyPI 显式源） | 装 0.11.0 cp313 wheel 成功 |
| 10 | B3 | 6×5×3 m / order=12 / 4 麦 r=3.2 cm `compute_rir()` | 7 ms，RIR 3621 点 |
| 11 | B3 | 消声室 SRP 方位 0/45/90/180/270 | 误差 **0.0°**（600 网格） |
| 12 | B3 | 混响房间（Material 0.3 / order 12）SRP | 估 227°（真 35°）→ 强混响失效 |
| 13 | B3 | SRP 137 帧 × 400 网格 | 0.02 s |
| 14 | 自建 | 逐频点 `np.linalg.solve` K=257（M=4） | 2.7 ms/帧（Python 循环） |
| 15 | B2 | apt 装工具链 + `cmake .. && make -j4`（`/tmp/build/BeamformIt`） | **成功**，生成 `BeamformIt` 232,272 字节，仅 CMP0115 警告 |
| 16 | B2 | `./BeamformIt --channels_file out/channels_file --show_id t1 --result_dir out --scroll_size 250 --window_size 500 --do_use_uem_file 0 --output_format 2`（合成 4ch/16k/5s） | **成功**，输出 `t1.wav`；TDOA 估计 (0,0,2,2) vs 真值 (0,0.18,2.29,2.10)；SNR 4.8→9.7 dB（+4.9），理想 DS 11.1 dB；RTF≈0.28 |
| 17 | B6/B7/B9 | 运行尝试 | ~~未执行（无 MATLAB/Octave；TF1.12/2.3 不可装）~~ → **v1.2 已全部执行，见 #18–#34** |
| 18 | 环境 | `apt-get install octave octave-signal octave-statistics octave-communications fonts-freefont-otf` | Octave **9.4.0**；`pkg list` → signal 1.4.6 / statistics 1.7.3 / control 4.1.1；字体缺失导致的 `ft_text_renderer` 报错在装 `fonts-freefont-otf` 后消失 |
| 19 | B6 | `octave --eval "addpath('algorithm');addpath('plot'); examplesBeampattern"` | 首次 `error: scalar cannot be indexed with .`（`fig.Color='w'`）→ **HG2 属性语法不支持** |
| 20 | B6 | 自动改写 264 处写属性 → `set()`、13 处读属性 → `get()` | 下一步报 `colorbar: LOC specification must occur as final argument` |
| 21 | B6 | 改 `colorbar(ax,'northoutside')`、`colormap(fig,cmap)→colormap(ax,cmap)`、`addlistener→octAddListener` 垫片 | **`examplesBeampattern.m` 跑通，输出 6 张 PNG（62~281 KB）** |
| 22 | B6 | `examplesSteeredResponse.m` | **跑通，输出 13 张 PNG** |
| 23 | B6 | 数值驱动（4 麦 UCA r=32 mm，`steeringVector`+`steeredResponseDelayAndSum`+`steeredResponseMusic`） | −3 dB 主瓣 **291.5°/112.5°/74.0°** @1/2/3 kHz；**3.75 kHz 起 90° 出现栅瓣**（`S=0.36`）→ 与 `f_alias=3.79 kHz` 一致 |
| 24 | B7 | 5 个 `.m` 逐个 `source` | `DOA.m` 4 图、`doa_music.m` 1 图、`beamfoming.m` 3 图、`rootMUSIC.m` 打印 **45.179°/59.965°**；`implement-2.m` 报 `'awgn' undefined` |
| 25 | B7 | 装 `octave-communications 1.2.7` 后 `pkg load communications` 重跑 `implement-2.m` | **2 张图，OK**（→ 5/5 全部跑通） |
| 26 | B7 | 3 个 Python 脚本按 1→2→3 顺序跑 | 全部完成：`s(5,100)`、`A(10,5)`、`X(10,100)`、`S(10,10)`、DOA 真值 20/50/85/110/145° |
| 27 | B9 | `octave --eval "gen_samples"` | 报 **`'mytoc' undefined`**（仓库缺该文件）→ 补 `mytoc.m` 垫片后**成功**，29.6 s，`pcsi.mat` 1,113,582 B / `ecsi.mat` 1,026,174 B |
| 28 | B9 | `HybridPrecoding(Fopt,64,4,7)` / `power_allocation(64,4,0:63,192,192,4,4,3,7)` | 输出 `64×4`（‖F‖=2.0）/ `1×3`（sum=1.0）；**参数不一致时** `conversion of 21.3333 to int64_t value failed` |
| 29 | B9 | `uv venv --python 3.8` + `pip install tensorflow==2.3.0 numpy==1.18.5 h5py==2.10.0 protobuf==3.20.3` | 安装成功；不 pin protobuf 时 TF 导入即报版本错 |
| 30 | B9 | `python train.py` / `python test.py` | `train.py`：`InvalidArgumentError: Incompatible shapes: [9] vs [64]`；`test.py`：硬编码 `F:\google_driver\...` 路径 → 改成 `./temp_trained.h5` 后 `[10,1,64] vs [64,10,1] @ utils.py:28` → **实证 README 的 batch_dot TF1/TF2 差异** |
| 31 | 环境 | 每仓独立 venv：`/tmp/venv-{beamformers,pra,pra-src,bfse,bf2,usb,bfdl}` | 全部创建成功（含 py3.8 via uv） |
| 32 | B3 | `DEBUG=0 pip install --no-build-isolation .`（`cython>=3`） | **源码构建成功**；`pytest tests/test_anechoic_room.py tests/test_build_rir.py tests/doa` → **44 passed, 2.38 s** |
| 33 | 评估 | `pesq 0.0.4`（需 `python3.13-dev`）/ `pystoi` / `soundfile` / `matplotlib` | 全部可用；最小评估：**ΔSNR +5.6 dB**（1 m DS）、STOI 0.499→0.593、SRP DOA 误差 **1.0°**；PESQ 1.02→1.02（混响主导，不敏感） |
| 34 | B8 | `python tuning.py --help`（venv: pyusb 1.0.2 + click 7.0） | **`No device found`**（需真机，依赖本身安装正常） |
| **35** | **numpy 侧波束图复核（T-2 补齐）** | `python evidence/pra_alias_check.py`（仅需 numpy；脚本与日志随文档归档：`algo-plan/evidence/pra_alias_check.py`、`pra_alias_check.log`） | **输入**：无外部数据，解析理想单源 CSM `R=a₀a₀ᴴ`，`a₀` 为 `phi=0` 导向矢量；4 麦 UCA `r=32 mm`（`d_max=64 mm`，`c=343`），`phi` 网格 0.5°。**输出**：−3 dB 主瓣宽度 **302.0°@1 kHz / 114.0°@2 kHz / 75.0°@3 kHz / 59.0°@3.75 kHz / 56.0°@4 kHz / 37.0°@6 kHz**；90° 归一化响应 **0.694 / 0.151 / 0.035 / 0.345 / 0.489 / 0.865**；180° 响应 0.482 / 0.023 / 0.001 / 0.119 / 0.239 / 0.749。与 #23（Octave）**同口径**（同为 −3 dB 功率宽度、同为单源理想 CSM、同为 `phi` 扫描），2/3 kHz 差 ≤1.5°；1 kHz 差 10.5°（主瓣极宽、−3 dB 交点平缓所致的测量敏感度差异） |

### A.3 仓库零改动声明
- 所有修补均在 `/tmp/run/{beamformers,bfse,bf2}` 副本上完成；BeamformIt 的编译与运行在 `/tmp/build/BeamformIt` 副本中进行（独立 `build/` 目录），**9 个原始仓库 `git status` 均干净**。

### A.4 下一步建议（分析后的行动项）
1. ~~编工具链、编 BeamFormIt~~ → **已完成（v1.1）**：B2 基线可执行，实测 +4.9 dB / RTF 0.28；后续只需把它接进评估工具。
2. 用 `odas.cfg` 的 `r=0.032 m` 建立**参考 profile R1**（方案 v1.0 已落地），其余 profile 的几何待架构师给定。
3. 对 `beamforming_2` 作者发授权询问（无许可证但算法覆盖最广，DMA 立项后会成为主线公式来源）。
4. 向音频系统架构师索取**各 profile 的 array descriptor** 与标定数据（B8 的坐标来自 ReSpeaker 参考硬件，**不代表自研硬件**）。

### A.5 本次安装中遇到的网络问题（可复现记录）

| 现象 | 原因 | 解决 |
|---|---|---|
| `apt-get update` 全部失败：`Cannot initiate the connection to mirrors.volces.com:80 ... 网络不可达 / connection timed out` | 默认源为 **HTTP:80**，该端口在此沙箱不可出网 | 改 `https://mirrors.tuna.tsinghua.edu.cn/debian{,-security}` |
| 改 HTTPS 后仍失败：`Cannot initiate the connection ... (2402:f000:...:443)` | DNS 优先返回 **IPv6**，沙箱无 IPv6 出口 | 加 `-o Acquire::ForceIPv4=true` |
| 强制 IPv4 后仍 `Unable to connect` | apt 不读环境变量代理，而本环境出网需走 **HTTP 代理 127.0.0.1:18080**（curl 因读 `https_proxy` 才成功） | 写 `/etc/apt/apt.conf.d/99local-proxy`（`Acquire::http(s)::Proxy`），随后 10.2 MB 索引 1 s 拉完 |
| `/tmp/va`（旧 venv）在非沙箱调用中不存在 | 沙箱内 `/tmp` 与真实 `/tmp` 不是同一挂载 | 在真实 `/tmp` 重建 venv `/tmp/venv-tools`，且涉及构建/运行的命令统一用非沙箱执行 |

> 结论：**"不能装"不是权限或包源缺包问题，而是源协议(HTTP)、IP 族(IPv6)、代理三条网络配置项叠加**；修正后 gcc/cmake/libsndfile-dev 安装与 B2 编译均一次通过。

---

## 附录 C：修订记录

| 版本 | 日期 | 变更 | 触发 |
|---|---|---|---|
| v1.0 | 2026-12-18 | 首版：9 仓逐仓分析 | 系统架构师要求"先做完整分析" |
| **v1.1** | 2026-12-18 | ① B2 由"未编译"改为**已编译并跑通**（含命令、TDOA 对比、+4.9 dB、RTF 0.28、两个使用坑）；② 总览矩阵 B2 行、§3.3 环境表、附录 A.1/A.2/A.4 同步更新；③ 新增 A.5 网络问题可复现记录；④ 明确 B2 可用于**离线基线**但**不可实时**。其余 8 仓结论**未变**（回归见方案 v1.1 第 11 章） | 用户追问工具链为何装不上，要求在沙箱实装并验证 |
| **v1.2** | 2026-12-18 | ① **新增 §1.1"场假设与麦克风指向性假设"两列**（逐仓给证据到文件/行，9 仓全覆盖）；② **B6/B7/B9 的 `.m` 全部实跑**（Octave 9.4；B6 需 4 类兼容补丁并给出数值校核，B7 5/5 跑通，B9 3/4 跑通 + 发现仓库缺 `mytoc.m`）；③ **B1/B3/B4/B5/B8/B9 逐个独立 venv 实跑**（B1 测试+示例、B3 wheel+源码构建+44 tests、B4 3 处 API 断裂、B5 4 处断裂、B8 需真机、B9 TF2.3 具体失败点）；④ 评估工具链（pesq/pystoi/soundfile/matplotlib/pyroomacoustics）可用性 + 一次最小评估数值；⑤ §3.3 环境表与附录 A.2（新增 #18–#34）更新；⑥ 9 仓工作区**零改动**（全部在 `/tmp` 副本或独立 venv） | 用户要求补齐环境兼容性验证，"能跑的都实际跑一遍" |

| **v1.2.1** | 2026-12-18 | ① **D-22 修正**：`f_gate`（`f_low_gate`=536 Hz，保守门限）与 `f_dir`（=2.68 kHz，方向分辨力下限）在全篇分述，不再混用；② **T-2 修正**：新增 A.2 条目 **#35**（numpy 侧波束图，含命令/输入/输出/口径，与 #23 对应），归档 `evidence/pra_alias_check.py` + `.log`；数字按归档日志更正为 302.0°/114.0°/75.0°；③ 一致性扫描通过（无未编号实测数字、无 `f_gate` 残留） | 系统架构师一致性审计 D-22 / T-2 |
| **v1.2.2** | 2026-12-18 | 按计划漂移审计回写本人负责条目：**D-23**（结论溯源表：GSC→默认候选、SRP-PHAT→稳健默认、GCC→低成本基线；顺带修正同表两行已失效表述「B2 需容器补齐」「几何为全局假设」）；**D-24**（附录 A.1 环境块改为 Octave 9.4.0 / TF2.3 可装、TF1.12 不可装）；**D-25**（L10 文件名去掉不存在的 `01-` 前缀）；**D-36**（B3 评估链路 +5.6 dB 的场类型口径，与 6 dB 弥散上限不构成超限关系） | 系统架构师计划漂移审计 D-23/D-24/D-25/D-36 |
| **v1.2.3** | 2026-12-18 | 同步架构师两决策与算力统一：① D-04 决策① —— `L_algo` 只计帧长（R1=32 ms），hop 单列进端到端预算，"42 ms"写法作废；② D-18 —— DMA profile 由 M=4 改 **M=3**（`d_max=20 mm`、`f_dir=8.58 kHz`、`TDOA_max=0.93/2.80`），D1 的 "GCC 不可用" 写实；③ D-31 —— R1 算力总口径统一为 **9.42 MMAC/s（含 DOA）**，旧值 9.0/11.5 作废、5.27 仅作 DS 子项。本文档自身无算力数值，仅版本对齐 | 架构师 D-04/D-18/D-31 决策 |
| **v1.2.4** | 2026-12-18 | 架构师确认 D-04/D-18 闭合；算力总数 9.42 与拆分 5.27/4.15 锁定；方案侧 DOA 分项构成（`9·N·log2N`、`fs/hop`）标注为"反推、待总纲确认"。本文档无算力数值，仅版本对齐 | 架构师确认 |
| **v1.2.5** | 2026-12-18 | 方案侧 DOA 分项改为总纲原式 `(fs/hop)·(A/24)·3·frame_len·log2(frame_len)`（A=72→4.15 MMAC/s），DS 小计统一 5.28（先加后舍，总口径仍 9.42），新增风险 R18。本文档无算力数值，仅版本对齐 | 架构师提供 DOA 原式 |
| **v1.2.6** | 2026-12-18 | 第三轮复审收口（D-01/D-02/D-05/D-08/D-27/D-18）在方案侧完成；本文档无 schema 字段与算力数值，仅版本与关联文档索引对齐 | 第三轮复审 |
| **v1.2.7** | 2026-12-18 | 架构师裁决落地（MAD 枚举 `off/nominal/grid`、`f_usable_hi` 补 `f_max`）；本文档无 schema/派生量正文，仅版本与关联索引对齐 | 架构师裁决 |
| **v1.2.8** | 2026-12-19 | 方案侧 §5.2 为 B5 补可复现口径（oracle IRM、`[f_gate, f_usable_hi]` 频带、不注入失配、不作门槛）；本文档 B5 相关描述（B5 仅作 teacher）与之无冲突，仅版本对齐 | 架构师要求 |
