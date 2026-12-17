# 麦克风阵列语音增强 · 开源能力基线报告

| 项目 | 内容 |
|---|---|
| 报告用途 | 支撑"自研麦克风阵列语音增强能力"立项决策（第一阶段：算法可行性验证） |
| 分析对象 | 团队新接入的 9 个波束成形 / 麦克风阵列仓库 |
| 报告性质 | 基线与方案评估，**不含产品代码** |
| 交付范围 | ①阵列→C/C++ 算法模块工具 ②阵列仿真数据集与原始输入模拟工具 ③效果 demo ④阵列能力与效果评估工具 ⑤完整文档 |
| 分析方式 | 静态代码审阅 + 许可证/依赖/构建配置核对 + 全仓库关键词检索 |

> **阅读约定**
> - `仓库/路径:行号` 均指本工作区内该仓库的实际文件位置，可直接核对。
> - 标注 **[假定]** 的内容为无法从仓库证据直接确认、需法务或实测闭环的结论，**不作为立项依据的硬结论**。
> - 本次环境未安装 `numpy` / `g++` / `cmake` / MATLAB，**未做运行验证**；所有"可运行性"结论来自依赖声明、构建脚本与代码结构审阅，非实测。
> - 许可证结论只陈述"仓库内是否存在许可文件及其文本"，**不做法律意见**。

---

## 0. 一页结论（TL;DR）

**能力判定：9 个仓库合起来"够做算法可行性验证的参考基线"，但远不足以支撑产品化，且许可证是当前第一约束。**

1. **可直接作为主基线使用的只有 2 个**：`pyroomacoustics`（MIT，仿真 + BF + DOA + 指标，31.5k 行 Python + C++ 后端，106 个测试）与 `beamformers`（MIT，MVDR/MWF/GEV/掩码 BF 参考实现，797 行）。这两个构成了"仿真—算法—评估"的最小闭环骨架。
2. **6 个仓库没有 LICENSE 文件**（`BeamformIt`、`beamforming`(MATLAB)、`beamforming_2`、`Beamforming-for-speech-enhancement`、`BF-design-with-DL`、`Sound_Localization_Algorithms`）。按默认版权规则属"保留所有权利"，**只能读思想、不能复制代码**。其中最尴尬的一点是：**唯一可用的 C++ 工程骨架 `BeamformIt` 恰好没有许可**。
3. **算法覆盖有明显空洞**：9 个仓库中**没有任何 GSC（Griffiths–Jim 广义旁瓣抵消）实现、没有多通道后滤波（Zelinski/McCowan）、没有语音域神经波束成形**（唯一的深度学习仓库 `BF-design-with-DL` 是 28GHz 毫米波 MIMO 预编码，与音频无关）。这三项必须自研。
4. **阵列几何支持极不均衡**：能接受"任意 3D 阵元坐标"的只有 `pyroomacoustics`（`3×M` 坐标矩阵）和 MATLAB 版 `beamforming`（`xPos/yPos/zPos` 向量）；`beamforming_2` 只支持等间距线阵（ULA）、`Beamforming-for-speech-enhancement` 只支持单圈圆阵、`beamformers` **完全不使用几何**（靠数据估导向矢量）。而"输入阵列形式与参数"正是产物①的入口，**这一层几乎必须重写**。
5. **全部实现都是离线批处理**：没有任何一个仓库提供实时流式接口、定点数实现、算力预算或内存模型。端侧实时性是端到端的新工程，不是"移植"。
6. **建议基线组合**：仿真与数据 → `pyroomacoustics`（MIT）；算法原型与数值对照 → `beamformers`（MIT）；波束图/DI/WNG/鲁棒超指向的**设计公式参考** → `beamforming_2`（无许可，仅参考公式并重写）；C++ 工程架构**借鉴** → `BeamformIt`（无许可，需法务澄清后方可谈复用）；DOA → `pyroomacoustics.doa`（MIT）；端侧能力与参数口径对标 → `usb_4_mic_array`（Apache-2.0，但固件是二进制）。
7. **优先级最高的三件前置事**：(a) 法务对 6 个无许可仓库出具"仅阅读"或授权结论（重点 `BeamformIt` 与 `FFTReal`）；(b) 明确端侧目标平台与算力/功耗预算，否则算法选型无意义；(c) 明确采样率与阵列规格（16k vs 48k、4/6/8 麦、环形 vs 线阵），它决定后续所有基线数字是否可比。

---

## 1. 范围、方法与证据说明

### 1.1 对象与快照状态

9 个仓库在本工作区**均为单提交扁平快照**（`git rev-list --count HEAD` 全为 1），因此**本地 git 历史不能用于判断维护活跃度**。维护状态一律改为"快照时点 + README/CHANGELOG/版本号线索"，并标注为推断。

| # | 工作区目录 | 上游原始项目（依据） | 快照日期 | 许可（仓库内证据） |
|---|---|---|---|---|
| 1 | `beamformers-00opc5q8` | `Enny1991/beamformers`（`README.md` Travis 徽章；`setup.py` url） | 2021-01-26 | **MIT**（`LICENSE.md`，Copyright 2017 ETH Zurich / Marco Ancona） |
| 2 | `beamforming_2-wzeuazpl` | [假定] 个人项目（`README.md` 作者邮箱 zhenyuhuang0501） | 2020-04-09 | **无 LICENSE** |
| 3 | `Beamforming-for-speech-enhancement-xea2it2v` | [假定] 个人项目（`beamformer/complexGMM_mvdr.py:5` `@author: a-kojima`） | 2019-01-19 | **无 LICENSE** |
| 4 | `beamforming-vk0sveef` | `jorgengrythe/beamforming`（`algorithm/steeringVector.m:25` "Created by Jørgen Grythe"；`Sound_Localization.../README.md` 引用该仓库） | 2021-10-25 | **无 LICENSE** |
| 5 | `BeamformIt-cxbyugzu` | `xanguera/BeamformIt`（`README.md` 项目页 xavieranguera.com/beamformit） | 2026-11-04 | **无根 LICENSE**；`external/FFTReal-2.11/license.txt` 为 WTFPL v2 |
| 6 | `BF-design-with-DL-a7pu308q` | `TianLin0509/BF-design-with-DL`（`README.md` 图片链接域名） | 2022-10-08 | **无 LICENSE** |
| 7 | `pyroomacoustics-fqbphp08` | `LCAV/pyroomacoustics`（`CHANGELOG.rst:4`；`README.rst` 徽章） | 2026-12-15 | **MIT**（`LICENSE`，EPFL-LCAV 2014-2017 + 贡献者 2018-2026；`CHANGELOG.rst:105` 声明 SPDX `MIT`） |
| 8 | `Sound_Localization_Algorithms-pjig0gbm` | [假定] 教学整理仓库（`README.md` 大量博客/仓库引用，未见明确上游） | 2019-10-27 | **无 LICENSE** |
| 9 | `usb_4_mic_array-5jbm0ex7` | `respeaker/usb_4_mic_array`（`README.md` 指向 Seeed / respeaker） | 2025-08-11 | **Apache-2.0**（`LICENSE`）；固件二进制授权另计 [假定] |

> 注：9 个仓库的 `git remote` 均被改写为 `github.com/hemidio/*` 镜像地址，**不能据此认定归属**；上游判定以文件内证据为准。

### 1.2 代码规模

| 仓库 | 代码行数（py/m/cc/cpp/h/pyx，排除 .git） | 文件数 |
|---|---|---|
| pyroomacoustics | 51,120 | 246 |
| BeamformIt | 11,507（其中 `src/*.cc`+`includes/*.h` ≈ 5,225，其余为 `external/FFTReal-2.11`） | 56 |
| beamforming (MATLAB) | 4,245 | 35 |
| beamforming_2 | 3,579 | 23 |
| usb_4_mic_array | 1,165 | 7 |
| beamformers | 1,040 | 6 |
| BF-design-with-DL | 702 | 10 |
| Beamforming-for-speech-enhancement | 563 | 8 |
| Sound_Localization_Algorithms | 508 | 8 |

---

## 2. 逐仓库画像

### 2.1 beamformers（`beamformers-00opc5q8`）— **可复用：算法原型与数值对照**

**用途与定位**
面向"多通道录音 numpy 数组"的经典波束成形库，目标是**用最直白的代码展示算法如何实现**，用于语音增强/源分离的研究原型。README 明确：多数波束成形器只需多通道混合信号 + 一段纯噪声录音，**无需提供导向矢量**（自动从数据估计）。

**核心算法与关键模块（路径级）**
| 能力 | 位置 |
|---|---|
| STFT/ISTFT 封装 | `beamformers/beamformers.py:14`、`:18` |
| 时域 MVDR / 时域 MWF | `:30` `TD_MVDR`、`:99` `TD_MWF` |
| 频域 MVDR / MSNR | `:169` `MVDR`、`:203` `MSNR` |
| 导向矢量估计（混合/噪声协方差主特征向量） | `:238` `estimate_steering_vector` |
| 协方差条件数修正 | `:316` `condition_covariance` |
| SDW-MWF（语音失真加权） | `:358` `SDW_MWF` |
| Oracle MWF | `:445` `MWF_Oracle` |
| 掩码 MVDR（IBM/IRM/WFM/PSM） | `:540` `MB_MVDR`、`:570` `MB_MVDR_oracle`、`:600` `MB_MVDR_cont` |
| 掩码 GEV | `:679` `MB_GEV`、`:709` `MB_GEV_oracle` |
| 掩码生成 | `:739` `calculate_masks` |
| 相位校正 | `:784` `phase_correction` |
| BeamformIt 外部调用封装 | `:478` `BeamformIt`（`subprocess` 调 `do_beamforming.sh`，`:486`） |

**技术要点与实现偏差（重要）**
- **不使用阵列几何**：导向矢量由每个频点协方差矩阵的主特征向量估计（`:259`–`:288`），因此天然适配任意阵形，但**代价是需要"纯噪声段"或"纯目标段"**——`:251`–`:254` 在两者都缺失时直接抛 `ValueError`。这实际上是"半 oracle"前提，真实产品里必须由 VAD/DOA/掩码网络替代。
- **`MVDR` 名实不符**：`:192` `w = mvdr_weights(mixture_stft, h)` 传入的是**混合信号**协方差，理论上是 MPDR（minimum power distortionless response）；真正的 MVDR 应使用噪声协方差（`MSNR` 在 `:227` 才是这么做的）。选型时若追求"MVDR 的名字与理论一致"，需自行改正。
- **时域实现算力不可接受**：`TD_MVDR` 逐样本滑窗（`frame_len=512`，`frame_step=1`，`:46`–`:91`），要对 `(M×frame_len)²` 矩阵求逆（`:83`），4 麦即 2048×2048 每帧。**仅可用于离线验证。**

**代码质量与可复用度**
- 优点：单文件 797 行、命名清晰、每个函数有论文出处注释、有 `unittest`（`beamformers/tests/test_beamformers.py`，用 `wavs/*.wav` 做数值回归）。
- 缺点：函数式接口、无对象、无 CLI、无采样率/几何抽象；`.travis.yml` 仍测 Python 2.7/3.6（Travis 已停服）；版本 0.5.1 后无版本演进证据。
- **复用等级：高**（MIT；可直接作为"掩码/协方差域 BF 权重"的参考实现与单元级数值基准）。

**许可证与商用限制**
- MIT（`LICENSE.md`），**非传染性**，商用只需保留版权与许可声明。
- README 自述"部分代码借自 `fgnt/nn-gev`"（`README.md` 第 9 行）；**[假定]** 该上游为 MIT，需复核其 NOTICE/文件头，避免"MIT 外壳 + 未知来源内核"。

**依赖与运行条件**
`setup.py`：`scipy`、`numpy`、`soundfile`；测试用 `nose`（已停止维护 [假定]）。无 C 扩展、无编译步骤，纯 Python。

**维护状态**
[假定] 低活跃。版权年份 2017，快照 2021-01，CI 配置指向已废弃服务，无 CHANGELOG。

---

### 2.2 beamforming_2（`beamforming_2-wzeuazpl`）— **可复用：波束图/指向性评估的设计蓝本（非语音引擎）**

**用途与定位**
中文 README 自述"不同波束形成算法仿真，共计 30 余种"，配套教材为 Benesty/Cohen/Chen《Fundamentals of Signal Enhancement and Array Signal Processing》。本质是**阵列指向性设计与波束图分析工具箱**：给定麦数 `M`、间距 `d_mic`、指向角 `phi`，算权重并画波束图/指向性/白噪声增益。

**核心算法与关键模块（路径级）**
| 类别 | 位置 |
|---|---|
| 阵列基类（**仅 ULA**，参数 `d_mic/M/phi`，单位 cm） | `uniform_linear_arrays.py:26` `ULABase`；`parameters.py:22` `'c': 34000.0` |
| 时域固定 BF：DAS / MaximumDF / RobustSuperDirective / MinimumNorm / NullSteering | `time_domain_beamforming/fixed_beamforming.py:60/73/88/109/128` |
| 时域自适应：Wiener / MVDR / Tradeoff / MaximumSNR / LCMV | `time_domain_beamforming/adaptive_beamforming.py:73/86/99/133/152` |
| 时域差分：1/2/3 阶 MinimumNorm、Supercardioid | `time_domain_beamforming/differential_beamforming.py:16/44/74/111` |
| 频域固定：DAS / ChebyWin / MaximumDirective / RobustSuperdirective / MinimumNorm / NullSteering / Subspace | `frequency_domain_beamforming/fixed_beamforming.py:113/131/165/185/214/243/280` |
| 频域自适应：Wiener / MVDR / Tradeoff / LCMV | `frequency_domain_beamforming/adaptive_beamforming.py:106/123/139/164` |
| 差分：1/2/3 阶 Cardioid/Hypercardioid/Supercardioid/Quadrupole | `frequency_domain_beamforming/differential_beamforming.py:24/52/80/99/134/155/169/197` |
| 波束图设计（NonRobust/Robust/FreqInvariant/RLS/CLS/Toeplitz/JointMaxWNG…） | `frequency_domain_beamforming/pattern_design_beamforming.py:99/125/145/180/208/248/260/275` |
| **指标：白噪声增益 WNG / 指向性因数 DI / 前后比 FBR** | `time_domain_beamforming/fixed_beamforming.py:21/33/44` |
| 波束图可视化（polar / cartesian / heatmap）与 DI/WNG 曲线 | `frequency_domain_beamforming/base.py:81/96`；`beamforming.py:340/322`；`plot.py` |

**技术要点与局限**
- **窄带/单频假设**：核心是 `f0` 单频权重与波束图（`parameters.py:29` `freq_range_small`），信号由 `sound_field.py` 合成。**不处理真实语音文件**（无 wav 读写、无 STFT 分帧）。
- **仅 ULA**：类层级本身就是 `ULABase`（`uniform_linear_arrays.py:26`），角度范围 `0..180°`（`parameters.py:35`）。环形/平面/3D 阵需要重写基类。
- **评估价值高**：DI/WNG/FBR 是"阵列能力"的教科书指标，且实现简洁可审计，是产物④（评估工具）最省事的公式来源。
- 工程瑕疵：`__pycache__/*.pyc` 被提交入库；`frequency_domain_beamforming/tempary_not_used.py` 存在死代码；`parameters.py:54` 作者自注 `# this value is wrong` / `# TODO`（三阶差分零陷角），说明三阶差分参数不可信。

**代码质量与可复用度**
无测试、无 `requirements.txt`、无打包配置；`test.py` 只是两行调用脚本。**复用等级：中低**——公式与指标可参考，代码因无许可不可直接引入。

**许可证与商用限制**
**无 LICENSE 文件**。按默认版权规则属保留所有权利，**不可复制进产品**。若需使用，必须联系作者取得书面授权（`README.md` 留有邮箱）。

**依赖与运行条件**
`numpy`、`matplotlib`（`import` 级证据）；无音频库。运行 `beamforming_compare.py` 即可出图。

**维护状态**
[假定] 已停更。快照 2020-04，无 CI、无版本号、无 issue 管理痕迹。

---

### 2.3 Beamforming-for-speech-enhancement（`Beamforming-for-speech-enhancement-xea2it2v`）— **参考：CGMM 掩码 + 圆阵 MVDR 的最小流程**

**用途与定位**
README：仅三件事——simple delaysum、MVDR、CGMM-MVDR；跑 `*_test.py` 在 `output/` 得到增强语音。样本数据为 6 通道录音（`sample_data/20G_20GO010I_STR.CH1..CH6.wav`）。

**核心算法与关键模块（路径级）**
| 能力 | 位置 |
|---|---|
| 圆阵导向矢量（`mic_angle_vector` + `mic_diameter`，**几何写死为单圈**） | `beamformer/delaysum.py:7`、`:21`–`:33` |
| 频域 DAS 加权与合成 | `beamformer/delaysum.py:35`、`:41` |
| MVDR 权重（噪声协方差伪逆） | `beamformer/minimum_variance_distortioless_response.py` |
| CGMM 复数高斯混合 + EM 估计噪声/含噪掩码 | `beamformer/complexGMM_mvdr.py:31`–`:129`（EM 主循环 `:57`；熵判据选噪声簇 `:112`–`:121`） |
| 由 `R_x` 主特征向量取导向矢量 + MVDR | `beamformer/complexGMM_mvdr.py:131`–`:145` |
| 频谱↔波形工具 | `beamformer/util.py` |

**技术要点与局限**
- **几何能力最窄**：`delaysum` 只支持"所有麦在同一圆周上、给定半径"（`:21`–`:33`）。任意阵形必须重写。
- **全量批处理**：`complexGMM_mvdr.py:57` 的 EM 是 `iter × freq × frame` 三重循环，且先把整段音频转成 `(ch, frames, bins)`（`:32`）。**无流式、无分块、内存随文件长度线性增长。**
- 掩码来自无监督 CGMM，不需要神经网络，**这是本基线里唯一"不依赖外部噪声录音"的多通道掩码路线**，对产品有现实参考价值。
- 代码风格：`print('iter ...')` 直接打在库里（`:58`），无日志抽象；`np.linalg.pinv`/`eig` 逐频点调用（`:67`、`:135`），M 增大后代价 `O(F·M³)`。

**代码质量与可复用度**
563 行、无测试断言（`*_test.py` 只是"跑通并输出 wav"的脚本）、无 `setup.py`、`__pycache__` 入库。**复用等级：低**——流程价值 > 代码价值。

**许可证与商用限制**
**无 LICENSE 文件** → 不可复制入库/产品。仅可阅读流程。

**依赖与运行条件**
`numpy`、`scipy`、`soundfile`、`numpy.matlib`（`beamformer/util.py:11`）。`numpy.matlib` 在新版 NumPy 已弃用/移除，**在 Python 3.13 + 新 NumPy 环境下大概率直接导入失败** [假定，需实测]。

**维护状态**
[假定] 已停更。快照 2019-01，无 CI、无版本。

---

### 2.4 beamforming（MATLAB，`beamforming-vk0sveef`）— **参考：唯一"任意 3D 阵元坐标 + 声学相机"的几何模型**

**用途与定位**
README：为自定义 1D/2D/3D 阵列计算并展示波束图/阵列因子；提供 DAS 与最小方差波束图；生成多源同频入射信号；计算 DAS/MV/ MUSIC/函数波束成形的 steered response；并用 DAMAS、CLEAN-SC 反卷积提升分辨率。典型用途是**声学照相机（声源成像）**。

**核心算法与关键模块（路径级）**
| 能力 | 位置 |
|---|---|
| **任意阵元坐标的导向矢量**（`xPos/yPos/zPos`，含近/远场与 UV 空间） | `algorithm/steeringVector.m:1`、`algorithm/arrayFactor.m:1` |
| 互谱矩阵 CSM（按频率、按快拍） | `algorithm/CSM.m:1` |
| DAS / DAS 优化 / 函数波束成形 / MV / MUSIC steered response | `algorithm/steeredResponseDelayAndSum.m`、`steeredResponseDelayAndSumOptimized.m`、`steeredResponseFunctionalBeamforming.m`、`steeredResponseMinimumVariance.m`、`steeredResponseMusic.m` |
| 最小方差权重（含对角加载） | `algorithm/weightingVectorMinimumVariance.m:29`–`:35` |
| 反卷积 DAMAS / CLEAN-SC | `algorithm/deconvolutionDAMAS.m`、`algorithm/deconvolutionCleanSC.m` |
| 阵列/波束图与 steered response 可视化 | `beampattern/*.m`、`plot/plotBeampattern*.m`、`plot/plotSteeredResponseXY.m`、`plot/meshgridScan*.m` |
| 实测数据读取（44.1kHz int16） | `int16Beamforming/readInt16.m`、`data/int16/loudspeaker-anechoic-chamber.int16` |
| 声学相机仿真界面 | `acousticCameraSimulator.m:1` |

**技术要点与局限**
- **几何最通用**：`steeringVector(xPos,yPos,zPos,f,c,theta,phi)`（`algorithm/steeringVector.m:1`）接受任意阵元三维坐标，是产物①"输入阵列形式与参数"的直接公式来源。
- **算法口径是"窄带 CSM + 频率扫描"**，不是宽带语音增强；输出是空间谱/成像图，不输出增强语音。
- **不可开箱运行**：`acousticCameraSimulator.m:8` 读取 `data/arrays/AMD256.mat`，**该文件不在仓库中**（`data/` 只有 `fig/` 与 `int16/`）→ 演示脚本缺资产。
- 依赖 MATLAB 及 `pol2cart` 等（`examplesBeampattern.m:11`），闭源商业软件成本与端侧不可部署。
- 无 `run_all`/无测试；脚本相互通过 `path` 隐式依赖。

**代码质量与可复用度**
注释完整（每个函数有 IN/OUT 说明）、函数粒度合理，但纯脚本、无自动化测试。**复用等级：中**——作为"几何模型 + CSM + 扫描 + 反卷积"的算法蓝本与可视化参考，**代码需按无许可处理**。

**许可证与商用限制**
**无 LICENSE 文件**。上游为 `jorgengrythe/beamforming`（[假定] 该上游同样无明确 OSS 许可，需核实）。**不可复制**；MATLAB 代码即便重写，也需注意"公式属公有领域、代码表达受版权保护"的边界。

**依赖与运行条件**
MATLAB（[假定] 需 Signal Processing / Phased Array 类工具箱，`pol2cart` 属基础库）。无 CMake/无包管理。

**维护状态**
[假定] 已停更。快照 2021-10；代码注释最后更新时间 2017–2018（`algorithm/CSM.m` "Last updated 2018-05-23"）。

---

### 2.5 BeamformIt（`BeamformIt-cxbyugzu`）— **参考：唯一可用的 C++ 工程骨架（但许可缺失）**

**用途与定位**
ICSI 为 NIST RT05s/RT06s 会议评测开发的**声学波束成形工具**，filter-and-sum 架构，README 强调"几乎不对输入做假设（通道数、拓扑、位置、单通道质量均不限）"，被 Kaldi/说话人日志生态长期当作 MDM 前端。版本 3.5 起去除绝大多数外部依赖。

**核心算法与关键模块（路径级）**
| 能力 | 位置 |
|---|---|
| 主流程 | `src/BeamformIt.cc`（297 行） |
| TDOA 计算（FFT 互相关 + n-best 峰值） | `src/tdoa.cc:1783` `xcorrelation_FFTReal`；`find_nbest_maximums`（`includes/tdoa.h:24`） |
| 双遍 Viterbi 时延连续性建模 | `src/tdoa.cc:183`、`:199`、`:270`、`:455`（"Double Viterbi acoustic Modeling"） |
| 自适应通道加权（按互相关归一化 + 平滑） | `src/delaysum.cc:285` `find_best_channel_xcorr_adapt`、`:390`–`:397` |
| 分块 sum + 动态范围归一 | `src/delaysum.cc:420`–`:490` |
| 参数/配置解析 | `src/parse_options.cc`、`cfg-files/RT06s_conf.cfg`、`cfg-files/channels` |
| 音频 I/O（libsndfile，sph/wav） | `src/fileinout.cc` |
| 通道数上限 | `includes/global.h:20` `#define MAXNUMCH 128` |
| 一键脚本 | `do_beamforming.sh` |

**技术要点与局限**
- **盲时延 + 盲加权**：不做几何建模，靠互相关找 TDOA（`src/tdoa.cc:1783`），并用互相关能量弱化差通道（`src/delaysum.cc:390`）。**优点**：适配任意/未知阵列；**缺点**：**无法指定 look direction**，波束永远指向当前主导声源，不能做"定向拾音/抑制固定干扰"的产品语义。
- **面型仍是文件批处理**：`scroll_size`/`window_size` 分块（README 参数表默认 250/500），但驱动是"读文件→算全量时延→写文件"，**没有流式 API、没有回调、没有固定帧长输出接口**。
- **配置驱动**：强依赖 `cfg` 文件与目录约定（`README.md` 的 `channels`/`source_dir`/`show_id`），工程上"很 90 年代"，需要重写成库接口。
- 外部依赖只剩 libsndfile（`CMakeLists.txt:25` `FIND_LIBRARY(LIBSNDFILE sndfile ...)`），**移植性偏好**；但用了 `external/FFTReal-2.11`。
- 数值/内存：`float` 单精度、`MAXNUMCH` 静态数组（`includes/delaysum.h:35` `m_localXcorr[MAXNUMCH][MAXNUMCH]`），通道上限编译期固定。

**代码质量与可复用度**
5.2k 行 C++（`src`+`includes`），有 Doxygen 配置（`Doxyfile`）、`docs/`、`run-files/`、CLI 帮助；**无单元测试**。整体是"能用的研究工具"，注释与日志较多（`m_log.print_this`）。**复用等级：架构借鉴价值高，代码复用价值被许可证阻断。**

**许可证与商用限制（本项目最高风险点）**
- **仓库根目录没有任何 LICENSE/COPYING 文件**（已检索 `licen|copying` 与 `GNU|General Public`）。
- `external/FFTReal-2.11/license.txt` 文本为 **WTFPL v2**，但 FFTReal 上游在多数发行版本中以 **GPL** 分发；`external/FFTReal-2.11/ffft/test/stopwatch/*` 中亦出现 GNU 字样。**[假定] 需法务确认该快照的 FFTReal 实际授权，以及 GPL 传染范围（静态链接可执行文件）。**
- 结论：**在法务给出书面结论前，BeamformIt 只能作为"架构阅读材料"，不得复制代码、不得静态链接进产品。**

**依赖与运行条件**
C++ + CMake（`CMakeLists.txt`）、libsndfile（`apt install libsndfile1-dev`）、可选 Doxygen。Linux 为主（`do_beamforming.sh` 用 bash）。无 Python 绑定（`beamformers/beamformers.py:478` 是"写临时 wav + shell 调用 + 读回"的土办法）。

**维护状态**
[假定] 维护节奏低但**有近期活动迹象**：快照 2026-11-04 的提交为"Point the README at the new BeamformIt project page"，README 明确"仿 Kaldi 哲学，不再设定新版本号"。属"低维护、长期稳定"型。

---

### 2.6 BF-design-with-DL（`BF-design-with-DL-a7pu308q`）— **不适用：领域不匹配**

**用途与定位**
论文《Beamforming Design for Large-Scale Antenna Arrays Using Deep Learning》(IEEE WCL) 的仿真代码：**毫米波大规模 MIMO 混合预编码**的深度学习设计。

**核心算法与关键模块（路径级）**
| 能力 | 位置 |
|---|---|
| 信道生成（28GHz、`Nt` 基站天线、`Nrf` 射频链、量化相移器） | `channel_gen_LOS.m:1`、`:7`–`:18` |
| BFNN 网络（输入不完美 CSI + SNR，输出模拟预编码相位） | `train.py:23`–`:40` |
| 无监督损失 = 负可达速率 | `utils.py:26`–`:31` `Rate_func` |
| 传统对比算法（MMSE 混合预编码、功率分配） | `HybridPrecoding.m`、`power_allocation.m` |

**技术要点与局限**
- 输入是**复数信道矩阵 CSI**，输出是**相移器相位**，优化目标是**香农速率**。与"多通道语音 + 阵列几何 + 语音质量"没有任何接口重叠。
- 唯一可迁移的是"**把波束成形权重参数化为可微模块，用下游任务指标做无监督损失**"这一范式（`utils.py:26`）。这在语音侧对应的是"可微 STFT + 可微 BF + SI-SDR/PESQ 代理损失"，**代码零复用**。
- 另有明显工程问题：模型输出即 loss（`train.py:40` `loss=lambda y_true, y_pred: y_pred`），属"为贴合 Keras 的取巧写法"（README 自述被多次质疑）；`tf.complex64` 与 `Lambda` 层在新版 TF 上兼容性存疑。

**代码质量与可复用度**
702 行，无测试、无环境声明文件（仅 README 说 `tensorflow-gpu=1.12.0` / 支持 `tf 2.3.0`）。**复用等级：极低**。

**许可证与商用限制**
**无 LICENSE 文件** → 不可复制。数据与权重托管在 Google Drive/百度云（`README.md`），**分发链条不受控**。

**依赖与运行条件**
TensorFlow 1.12 或 2.3、Keras、`scipy.io`、MATLAB（采样生成）。当前 TF 版本下**大概率不可直接运行** [假定]。GPU 非必需但训练慢。

**维护状态**
[假定] 已停更。快照 2022-10。

> **对项目的意义**：这是一个**反向证据**——团队现有仓库里"神经波束成形"这一能力**实际上是空白**。立项时不应把"已有 DL BF 仓库"计入能力盘点。

---

### 2.7 pyroomacoustics（`pyroomacoustics-fqbphp08`）— **核心基线：仿真 + BF + DOA + 指标**

**用途与定位**
EPFL LCAV 出品，README 自述三大组件：①2D/3D 房间与多声源/多麦场景的面向对象建模；②C++ 实现的镜像源法（ISM）与光线追踪，生成 RIR；③STFT、波束成形、测向、自适应滤波、源分离、单通道降噪的**参考实现**。定位是"加速算法从想法到评估"。

**核心算法与关键模块（路径级）**
| 能力 | 位置 |
|---|---|
| 房间建模（矩形/多面体/网格、材料、吸声、指向性） | `pyroomacoustics/room.py:809` `Room`、`:3043` `ShoeBox`、`:3240` `AnechoicRoom`、`:1264` `from_corners`、`:1371` `from_mesh`、`:1499` `extrude` |
| RIR 生成（ISM / 光线追踪 / 混合） | `room.py:2300` `image_source_model`、`:2367` `ray_tracing`、`:2459` `compute_rir`、`:2548` `simulate`；C++ 后端 `pyroomacoustics/libroom_src/rir_builder.cpp`、`geometry.cpp` |
| 多声源混合（SNR/SIR 回调） | `room.py:605` `callback_mix`、`:2548` `simulate` |
| 直达 SNR / RT60 理论值与实测 | `room.py:2710` `direct_snr`、`:2905` `rt60_theory`、`:3001` `measure_rt60`；`experimental/rt60.py:75` |
| 麦克风阵列抽象（任意 3D 坐标 `R`） | `beamforming.py:343` `MicrophoneArray`（`__init__(self, R, fs, ...)`） |
| 常用阵形快捷构造（线/圆/泊松/方/螺旋） | `beamforming.py:93` `linear_2D_array`、`:118` `circular_2D_array`、`:145` `poisson_2D_array`、`:176` `square_2D_array`、`:205` `spiral_2D_array`、`:266` `circular_microphone_array_xyplane` |
| 波束成形器（频域权重 / 时域 FIR 双通道） | `beamforming.py:571` `Beamformer`；`steering_vector_2D_from_point:701`；`far_field_weights:1071`；`rake_delay_and_sum_weights:1087`；`rake_max_sinr_weights:1122`；`rake_max_udr_weights:1166`；`rake_mvdr_filters:1422`；`rake_perceptual_filters:1278` |
| **频域权重 → FIR 系数**（最小二乘投影） | `beamforming.py:248` `fir_approximation_ls`、`:635` `filters_from_weights`、`:672` `weights_from_filters` |
| 信号处理（FD/时域两种模式） | `beamforming.py:971` `process` |
| BF 质量评估（SNR / UDR） | `beamforming.py:897` `snr`、`:938` `udr` |
| DOA：MUSIC / NormMUSIC / SRP-PHAT / TOPS / FRIDA / CSSM | `doa/music.py:9`、`doa/normmusic.py:4`、`doa/srp.py:8`、`doa/tops.py`、`doa/frida.py:17`、`doa/cssm.py:8`；统一入口 `doa/doa.py:291` `locate_sources` |
| 指标：SNR / PESQ / Itakura-Saito / MSE / 扫频回声 | `metrics.py:164/169/146/129/246` |
| 单通道降噪（后滤波素材） | `denoise/spectral_subtraction.py`、`denoise/iterative_wiener.py`、`denoise/subspace.py` |
| 自适应滤波（LMS/NLMS/RLS/子带 LMS） | `adaptive/lms.py`、`adaptive/rls.py`、`adaptive/subband_lms.py` |
| 数据集适配（含需下载/需授权语料） | `datasets/base.py`、`datasets/timit.py:15`（LDC 付费语料 URL）、`datasets/google_speech_commands.py:38` |

**技术要点与长板**
- **唯一的"任意几何 + 宽带 + 可导出 FIR"闭环**：`Beamformer` 接受 `3×M` 坐标（`beamforming.py:346`），频域算权重，`filters_from_weights` 用最小二乘投影出**有限长 FIR**（`:635`–`:670`），再用 `process(FD=False)` 时域卷积（`:971`）。**这正是产物①"输出 C 算法模块"所需的接口形状**（系数表 + 定长卷积）。
- 仿真能力完整：房间几何/材料/吸声/指向性/多声源/直达 SNR/RT60 理论校核，且 ISM/RT 在 C++（`libroom_src/`）里，性能可接受。
- 工程质量最高：`tests/` 下 106 个 `test_*.py`，`.github/workflows/{lint,pythonpackage}.yml`，`CHANGELOG.rst` 语义化版本（0.11.0，2026-12-12），pre-commit/flake8 配置齐全。
- 指标层直接可用：`Beamformer.snr/udr`（`:897`/`:938`）可量化"BF 前后 SNR 增益"。

**技术要点与短板**
- **没有 GSC**：全仓库检索 `GSC|Griffiths|generalized sidelobe` **无匹配**。要 GSC 只能自己用 `adaptive/` 的 LMS/RLS 拼。
- **没有多通道后滤波**：`Zelinski|McCowan|postfilter` **无匹配**；`denoise/` 是单通道方案。
- **没有神经 BF**：无 torch/tf 训练代码（`tests/random/*` 里引用 `torch` 仅用于与外部库对比）。
- **不是"数据集生成器"**：它是库，批量场景编排、噪声/语料库接入、标注格式、版本化都不在范围内。
- **构建重、需联网**：`external/CMakeLists.txt` 用 `FetchContent` 从远端拉 Eigen 5.0.1 / nanoflann / pybind11 / tinybvh（`:4`–`:37`），**离线/内网构建需自建镜像与校验**（tinybvh 头文件用 SHA256 固定，`external/CMakeLists.txt:32`–`:40`）。
- 依赖里有 `sounddevice`（`requirements.txt`），在无音频设备的服务器上可能影响导入/测试 [假定]。
- PESQ 依赖外部 ITU P.862 可执行文件（`metrics.py:169` `bin="./bin/pesq"`），**且仅支持 8k/16k**（`metrics.py:199`）——若产品采样率为 48k，必须重采样并接受指标口径变化。

**代码质量与可复用度**
**复用等级：最高（MIT）**。建议作为"仿真 + 指标 + FIR 生成 + DOA"的底座；其上自研场景编排、GSC/后滤波/神经 BF、实时化与 codegen。

**许可证与商用限制**
- MIT（`LICENSE`），非传染性；`CHANGELOG.rst:105` 明示 SPDX `MIT`。
- 注意三类**非 MIT 资产**：
  1. 内置 SOFA/HRTF 数据：`pyroomacoustics/data/sofa_files.json` 逐文件标注 `license`（多为 `CC0`，但需逐条核对并保留声明）；
  2. 构建期第三方：Eigen（MPL-2.0，文件级弱传染，需保留声明）、nanoflann（BSD [假定]）、pybind11（BSD [假定]）、tinybvh（[假定] MIT）——**随二进制分发需附 NOTICE**；
  3. 数据集适配器指向的语料（TIMIT/LDC 等）**不可再分发**，只能由用户自备。
- 无专利授权条款（MIT 默认不含专利明示授权）→ 见 §6.2。

**依赖与运行条件**
Python + C++ 工具链（`pyproject.toml` / `setup.py` 调 `cmake`，`setup.py:35`）；运行时 `numpy>=1.21`、`scipy>=1.7`、`matplotlib`、`soundfile`/`samplerate`/`soxr`、`mir_eval`、`python-sofa`、`sounddevice`（`requirements.txt`）。需可联网或预置 `_deps`。

**维护状态**
**活跃**（证据：CHANGELOG 最新 0.11.0 = 2026-12-12，快照 2026-12-15 仍在修文档构建；CI 配置存在；Discord/ReadTheDocs 徽章）。这是 9 个仓库中**唯一可确认活跃**的项目。

---

### 2.8 Sound_Localization_Algorithms（`Sound_Localization_Algorithms-pjig0gbm`）— **仅教材级参考**

**用途与定位**
README：经典声源定位算法合集——波束成形、TDOA、高分辨率谱估计（MUSIC/ESPRIT/MVDR/GCC-PHAT/SRP-PHAT）。

**核心算法与关键模块（路径级）**
| 能力 | 位置 | 说明 |
|---|---|---|
| MUSIC / ESPRIT / MVDR / Min-Norm / 常规BF 对比 | `MUSIC+ESPRIT+MVDR+MinNorm+Beamforming/DOA.m:1` | ULA、BPSK 信号、单快拍统计，**纯窄带仿真** |
| MUSIC 实现 1/2 | `MUSIC_implement1/implement-2.m`、`MUSIC_implement2/doa_music.m` | 教学脚本 |
| root-MUSIC | `root-MUSIC/rootMUSIC.m` | 多项式求根 |
| 波束成形定位（十字阵 17 元、单频 500Hz、`fs=1000`） | `Beamforming/beamfoming.m:1`、`:16`–`:22` | 坐标硬编码 |
| MUSIC 的 Python 版 | `MUSIC-DOA-Estimation/{1_simulate_source_signal.py,2_simulate_recieved_signal.py,3_DOA_estimation_MUSIC.py}` | 20/39/74 行，纯仿真 |
| GCC-PHAT / SRP-PHAT | `GCC-PHAT/README.md`、`SRP-PHAT/README.md` | **只有 README 与外链，无任何实现代码** |

**技术要点与局限**
- **不是可运行工具**：无音频 I/O、无阵列抽象、无测试；参数写死在脚本头部（`DOA.m:5`–`:10`）。
- **命名与内容不符**：README 宣称 GCC-PHAT/SRP-PHAT，实际目录只有 README —— 盘点时**不能计入能力**。
- 唯一独特价值：**ESPRIT 与 root-MUSIC 在 pyroomacoustics 里没有实现**（`pyroomacoustics/doa/` 只有 music/normmusic/srp/tops/frida/cssm），这两个公式可作为自研参考。

**代码质量与可复用度**
508 行、教学级、注释中文+英文混杂。**复用等级：极低**（公式参考）。

**许可证与商用限制**
**无 LICENSE**；且 README 大量引用第三方博客/仓库（`README.md` 参考区），代码来源谱系不清晰 → **除"读论文公式"外不应使用**。

**依赖与运行条件**
MATLAB（`.m`）+ Python3（`MUSIC-DOA-Estimation/`，需 numpy/scipy/matplotlib [假定]）。

**维护状态**
[假定] 已停更。快照 2019-10。

---

### 2.9 usb_4_mic_array（`usb_4_mic_array-5jbm0ex7`）— **对标物：端侧已量产能力的"功能清单"**

**用途与定位**
ReSpeaker USB 4 麦阵列的**固件升级与参数调试仓库**。硬件内置 XMOS XVF3000，提供 AEC、VAD、DOA、Beamforming、NS、AGC、CNI、非线性回声抑制等能力，16kHz 采样。

**核心算法与关键模块（路径级）**
| 能力 | 位置 |
|---|---|
| **端侧 DSP 参数全表**（AEC/AGC/NS/回波/瞬态/VAD/DOA） | `tuning.py:18`–`:60` `PARAMETERS`（含参数 ID、偏移、类型、范围、读写属性） |
| 硬件 DOA 只读输出 | `tuning.py:60` `'DOAANGLE': (21, 0, 'int', 359, 0, 'ro', ...)` |
| RT60 估计与 AEC 路径变化检测 | `tuning.py:26` `'RT60'`、`:25` `'AECPATHCHANGE'` |
| 固件 DFU 升级 | `dfu.py`（231 行，pyusb）、`dfu_windows.py` |
| 出厂/新版固件二进制 | `1_channel_firmware.bin`、`6_channels_firmware.bin`、`MicArrayV3_firmware/*_4.0.0_*.bin` |
| 6 通道模式（ch0 处理后 + ch1-4 原始 + ch5 回放） | `README.md` 固件表 |
| ODAS 外接配置 | `odas.cfg` |
| 示例（录音/回放/KWS/能量） | `test/echo.py`、`test/player.py`、`test/kws.py`、`test/rms.py` |

**技术要点与价值**
- **算法不在仓库里**：仓库只有参数协议与二进制固件，**没有任何 BF/AEC 源码**。因此它**不能作为算法基线**，只能作为：
  1. **端侧功能与参数口径的对标物**（`tuning.py` 的参数集就是一份现成的"产品可调参数清单"）；
  2. **验收指标的参照**（MIN_NS/MIN_NN 增益下限、AGC 目标电平、HPF 截止频率等都有工程默认值）；
  3. 硬件参考设计（4 麦环形、16k）。
- `DOAANGLE` 为 `ro`（只读）且"方向依赖 build 配置"（`tuning.py:60` 注释）→ **无法自定义测向算法**，只能读硬件结果。
- 6 通道模式可同时拿到"处理后音频 + 4 路原始麦数据"（`README.md`）→ **对采数据做自研算法验证非常有用**（可用它当采集前端）。

**代码质量与可复用度**
`tuning.py`（197 行）与 `dfu.py`（231 行）结构清晰、可读性好，可作为"上位机调试协议"的实现参考。`test/` 依赖 `pocketsphinx-data` 子模块（`.gitmodules`）。**复用等级：中**（协议/参数/采集用途；算法零复用）。

**许可证与商用限制**
- 仓库 **Apache-2.0**（`LICENSE`），含专利授权条款（§3），对使用者友好；需保留 NOTICE/变更声明。
- **固件二进制是例外**：`*_firmware.bin` 由 XMOS/ReSpeaker 提供，**Apache-2.0 是否覆盖预编译固件需单独确认** [假定]。产品若基于该硬件量产，必须走 Seeed/XMOS 商务授权，不能仅凭仓库许可推断。
- `odas.cfg` 指向的 ODAS 为独立项目，其许可需单独核对 [假定]。

**依赖与运行条件**
`pyusb==1.0.2`、`click==7.0`（`requirements.txt`）；需 USB 访问权限（Linux udev / Windows Zadig libusb-win32）；固件升级有"新老 flash 不可逆降级"风险（`README.md` 编程场景表）。

**维护状态**
[假定] 低活跃但在维护：快照 2025-08-11 增加了 MicArray V3.0 的 DFU 固件（4.0.0）。硬件本身是成熟量产件。

---

## 3. 开源 / 竞品能力基线汇总

### 3.1 阵列形式覆盖

| 阵列形式 | pyroomacoustics | beamforming(MATLAB) | beamforming_2 | BeamformIt | Beamforming-for-speech | beamformers | usb_4_mic | Sound_Localization |
|---|---|---|---|---|---|---|---|---|
| 任意 3D 阵元坐标 | ✅ `3×M` 矩阵 | ✅ `x/y/zPos` | ❌ | ⚠️ 不需几何（盲） | ❌ | ⚠️ 不需几何（数据估） | ❌ 固定环形 | ❌ |
| ULA 线阵 | ✅ 快捷构造 | ✅ | ✅ **仅此** | ⚠️ 盲 | ❌ | ⚠️ 数据驱动 | ❌ | ✅ |
| UCA 圆阵 | ✅ `circular_2D_array` | ✅ 示例 | ❌ | ⚠️ 盲 | ✅ **仅此** | ⚠️ 数据驱动 | ✅ 4 麦 | ❌ |
| 平面阵 / 十字阵 | ✅ | ✅ | ❌ | ⚠️ | ❌ | ⚠️ | ❌ | ✅ 十字阵硬编码 |
| 近场 / 远场模型 | ✅ 两者 | ✅ 两者 | ❌ 远场 | ❌ | ❌ | ❌ | ❌ | ❌ |
| 阵元指向性 | ✅ `directivities` | ✅ 波束图菜单 | ❌ | ❌ | ❌ | ❌ | ❌ 固件内 | ❌ |

### 3.2 算法覆盖

| 算法 | 覆盖情况 | 最佳证据 |
|---|---|---|
| Delay-and-Sum（固定/几何导向） | ✅ 多实现 | `Beamforming-for-speech/beamformer/delaysum.py:21`；`beamforming_2/frequency_domain_beamforming/fixed_beamforming.py:113`；`beamforming-vk0sveef/algorithm/steeredResponseDelayAndSum.m`；`pyroomacoustics/beamforming.py:1087` |
| Filter-and-Sum（TDOA 时延） | ✅ 仅 1 个 | `BeamformIt/src/tdoa.cc:1783` + `delaysum.cc:285` |
| MVDR / MPDR | ✅ 多实现 | `beamformers/beamformers.py:169`；`beamforming_2/.../adaptive_beamforming.py:123`；`beamforming-vk0sveef/algorithm/weightingVectorMinimumVariance.m:29`；`pyroomacoustics/beamforming.py:1422` |
| LCMV / 零陷 / 子空间 | ✅ | `beamforming_2/.../fixed_beamforming.py:243/280`、`adaptive_beamforming.py:164` |
| MWF / SDW-MWF / GEV | ✅ | `beamformers/beamformers.py:99/358/679` |
| 掩码 / CGMM 掩码 BF | ✅（2 条路线） | `beamformers/beamformers.py:540/679`（需 oracle 掩码）；`Beamforming-for-speech/beamformer/complexGMM_mvdr.py:31`（无监督 CGMM） |
| **GSC（广义旁瓣抵消）** | ❌ **完全缺失** | 全仓库检索 `GSC|Griffiths|generalized sidelobe` 无匹配 |
| **多通道后滤波（Zelinski/McCowan）** | ❌ **完全缺失** | 检索 `Zelinski|McCowan|postfilter` 无匹配；仅 `pyroomacoustics/denoise/` 单通道 |
| DOA：MUSIC / SRP-PHAT / TOPS / FRIDA / CSSM | ✅ | `pyroomacoustics/doa/*.py`；`beamforming-vk0sveef/algorithm/steeredResponseMusic.m`；`Sound_Localization/MUSIC_implement2/doa_music.m` |
| DOA：ESPRIT / root-MUSIC / GCC-PHAT | ⚠️ 仅教学脚本/仅公式 | `Sound_Localization/MUSIC+ESPRIT+MVDR+MinNorm+Beamforming/DOA.m`、`root-MUSIC/rootMUSIC.m`；GCC-PHAT 无代码 |
| 差分麦阵列（一阶/二阶/三阶指向性） | ✅ 最全 | `beamforming_2/frequency_domain_beamforming/differential_beamforming.py:24`–`:197` |
| 波束图综合（鲁棒超指向/频不变/最小二乘） | ✅ 最全 | `beamforming_2/frequency_domain_beamforming/pattern_design_beamforming.py:99`–`:275` |
| 自适应滤波（LMS/RLS） | ✅ | `pyroomacoustics/adaptive/{lms,rls,subband_lms}.py` |
| **神经波束成形（语音）** | ❌ **完全缺失**（`BF-design-with-DL` 是毫米波通信） | `BF-design-with-DL/train.py:23`（28GHz，非音频） |
| 反卷积声源成像（DAMAS/CLEAN-SC） | ✅ 仅 MATLAB | `beamforming-vk0sveef/algorithm/deconvolutionDAMAS.m`、`deconvolutionCleanSC.m` |
| 单通道降噪 | ✅ | `pyroomacoustics/denoise/*.py` |

### 3.3 场景与评估指标覆盖

| 维度 | 覆盖情况 |
|---|---|
| 场景 | 会议室远场多方（BeamformIt，`cfg-files/RT06s_conf.cfg`）；桌面/近场环形（Beamforming-for-speech 6ch 样本）；声学相机/声源成像（MATLAB）；通用 2D/3D 房间（pyroomacoustics）；阵列设计期（beamforming_2）；语音识别前端（usb_4_mic）。**没有"车载/家电/机器人"这类产品场景的现成配置** |
| 波束域指标 | **DI / WNG / FBR**（`beamforming_2/time_domain_beamforming/fixed_beamforming.py:21/33/44`）；波束图（`beamforming_2/.../base.py:82`、`beamforming-vk0sveef/plot/plotBeampattern*.m`） |
| 定位指标 | 空间谱/steered response 图（MATLAB `plot/plotSteeredResponseXY.m`、`pyroomacoustics/doa/plotters.py`）；**无角度误差统计/RMSE 的自动化评估** |
| 语音质量指标 | SNR（`pyroomacoustics/metrics.py:164`）、PESQ（`:169`，需外部二进制、仅 8k/16k）、Itakura-Saito（`:146`）、MSE（`:129`）、UDR/SNR gain（`beamforming.py:897/938`） |
| 房间声学指标 | RT60 理论/实测（`room.py:2905/3001`）、直达 SNR（`:2710`）、扫频回声（`metrics.py:246`） |
| **缺失的指标** | **STOI/ESTOI、SI-SDR、WER/CER、延迟、实时因子（RTF）、功耗/算力（MCPS）、双讲/回声场景指标** |

### 3.4 各方案长板与短板（决策用）

| 仓库 | 长板 | 短板 | 可否进产品 |
|---|---|---|---|
| **pyroomacoustics** | MIT；任意几何 + 宽带 + FIR 导出；房间仿真强；DOA 全家桶；106 测试 + CI；活跃 | 无 GSC/后滤波/神经 BF；非数据集生成器；构建需联网；PESQ 仅 8/16k | ✅ **可**（底座） |
| **beamformers** | MIT；MVDR/MWF/GEV/掩码 BF 齐全；有单测与样例 wav；代码可读 | 不用几何；需纯噪声/纯目标段；时域实现不可实时；`MVDR` 名实不符 | ✅ **可**（原型/对照） |
| **beamforming_2** | 30+ 算法权重；DI/WNG/FBR 齐备；波束图可视化 | 仅 ULA；窄带单频；无音频 I/O；无测试 | ❌ 无许可，仅参考公式 |
| **BeamformIt** | 唯一 C++ filter-and-sum 工程骨架；libsndfile-only 依赖；盲阵列自适应 | 无许可（+FFTReal 疑云）；不能指定 look direction；文件批处理；无测试 | ❌ 待法务 |
| **beamforming (MATLAB)** | 任意 3D 几何公式；CSM/扫描/DAMAS/CLEAN-SC；实测数据 | 无许可；MATLAB 闭源；演示缺资产；不输出增强语音 | ❌ 仅蓝本 |
| **Beamforming-for-speech** | CGMM 无监督掩码 + MVDR 完整流程；有 6ch 样本 | 无许可；仅圆阵；全量批处理；`numpy.matlib` 依赖过时 | ❌ 仅流程参考 |
| **usb_4_mic_array** | Apache-2.0；端侧参数清单可直接抄；6ch 可采原始数据；成熟量产 | 算法闭源；固定 4 麦 16k；DOA 只读 | ⚠️ 硬件与协议可用，算法不可 |
| **Sound_Localization** | ESPRIT/root-MUSIC 公式补齐 | 无许可；教学脚本；GCC/SRP 只有 README | ❌ |
| **BF-design-with-DL** | 可微 BF + 无监督损失范式 | 领域不匹配；无许可；TF1 依赖 | ❌ |

---

## 4. 与五项产物的映射

### 4.1 产物① 阵列形式与参数 → C/C++ 算法模块生成工具

| 环节 | 状态 | 依据 |
|---|---|---|
| 几何描述（阵元坐标/阵形） | 🟡 **可复用公式，需重写模型** | `pyroomacoustics/beamforming.py:343`（`3×M` 坐标）；`beamforming-vk0sveef/algorithm/steeringVector.m:1`（任意 xyz）；`pyroomacoustics/beamforming.py:93`–`:266`（线/圆/方/螺旋快捷构造） |
| 导向矢量/权重计算 | 🟡 **可复用（Python 侧）** | `pyroomacoustics/beamforming.py:1071/1087/1422`；`beamformers/beamformers.py:169/679` |
| **权重 → FIR 系数** | ✅ **可直接复用** | `pyroomacoustics/beamforming.py:248` `fir_approximation_ls`、`:635` `filters_from_weights` |
| **C/C++ 代码生成（系数表/结构体/定点化）** | ❌ **完全缺失** | 9 仓库均无 codegen |
| 实时帧处理 API（流式、定长、无分配） | ❌ **完全缺失** | 所有实现均整段处理；`BeamformIt` 是文件级批处理 |
| 定点/嵌入式适配、内存与算力预算 | ❌ **完全缺失** | 无一处 |
| 参数校验与错误处理 | ❌ | 例：`beamforming_2/uniform_linear_arrays.py:41` 仅 `assert` |

**判定**：产物① 的工作量重心**不在算法**（算法公式在开源里都有），而在"**几何→权重→FIR→C 代码**"的自动化链路与端侧运行时。**建议：几何与权重层复用 pyroomacoustics；codegen 与端侧运行时 100% 自研。**

### 4.2 产物② 阵列仿真数据集与原始输入模拟工具

| 环节 | 状态 | 依据 |
|---|---|---|
| 房间/RIR 仿真（ISM、光线追踪、材料、吸声、指向性） | ✅ **可直接复用** | `pyroomacoustics/room.py:2300/2367/2459`；C++ 后端 `libroom_src/rir_builder.cpp` |
| 阵列原始多通道信号生成 | ✅ **可直接复用** | `room.py:2548` `simulate` + `beamforming.py:432` `record`；`MicrophoneArray.to_wav:461` |
| 噪声/人声混合与 SNR/SIR 控制 | 🟡 **可复用机制，需自建库** | `room.py:605` `callback_mix`；但**没有噪声库/语料库**，`datasets/timit.py:15` 指向 LDC 付费语料 |
| 场景库与随机化编排（批量任务、参数网格、复现性） | ❌ **完全缺失** | pyroomacoustics 是交互式库，无批处理/场景 DSL/数据版本管理 |
| 标注与元数据格式（真值 DOA、SNR、混响时间、阵列参数） | ❌ **完全缺失** | 需自建（可参考 `room.py` 的 `direct_snr`/`measure_rt60` 取值） |
| 常见干扰源（电视/空调/多人说话/音乐/键盘等） | ❌ **完全缺失** | 需自采或采购授权语料 |

**判定**：产物② 的**物理仿真内核直接复用 pyroomacoustics**（这是最大节省点）；**数据工厂（场景编排 + 语料/噪声库 + 标注 + 版本化）需全新建设**，且语料授权是独立采购事项。

### 4.3 产物③ Demo（算法调用壳 + 展示形式）

| 环节 | 状态 | 依据 |
|---|---|---|
| 波束图/指向性可视化 | ✅ **可复用（思路与绘图逻辑）** | `beamforming_2/plot.py`、`frequency_domain_beamforming/base.py:81/96`（polar/cartesian/heatmap）；`beamforming-vk0sveef/plot/*.m` |
| DOA/空间谱可视化 | ✅ **可复用** | `pyroomacoustics/doa/plotters.py:8/207/391` |
| RIR/频谱/波形展示 | ✅ **可复用** | `pyroomacoustics/room.py:1943` `plot_rir`；`beamforming.py:1030` `plot` |
| 声学相机式"声源成像"展示 | 🟡 **可参考（MATLAB 实现不可复制）** | `beamforming-vk0sveef/acousticCameraSimulator.m`、`plot/plotSteeredResponseXY.m` |
| 算法调用壳（统一 API、多算法切换、AB 对比） | ❌ **完全缺失** | 各仓库 API 风格互不兼容：`beamformers` 是函数、`pyroomacoustics` 是类、`BeamformIt` 是 CLI+cfg |
| 音频试听/实时切换/延迟对比 | ❌ **完全缺失** | — |

**判定**：Demo **可视化素材充足、调用壳与交互全缺**。建议 Demo 的"科学可视化"层直接借 pyroomacoustics + beamforming_2 的图型；"产品观感"层自研。

### 4.4 产物④ 阵列能力与效果评估工具

| 环节 | 状态 | 依据 |
|---|---|---|
| 波束域能力（DI / WNG / FBR / 波束宽度 / 零陷深度） | 🟡 **公式可复用，代码需重写** | `beamforming_2/time_domain_beamforming/fixed_beamforming.py:21/33/44` |
| 语音质量（SNR、PESQ、Itakura-Saito、MSE） | ✅ **可直接复用（注意采样率与外部二进制）** | `pyroomacoustics/metrics.py:129/146/164/169`；`beamforming.py:897/938` |
| 房间/场景条件（RT60、直达 SNR） | ✅ **可直接复用** | `room.py:2710/2905/3001` |
| 定位精度（角度误差、分辨力） | ❌ **缺失自动化评估** | 各仓库只出"谱图"，无 RMSE/分辨概率统计 |
| **STOI/ESTOI、SI-SDR、WER、RTF、算力/功耗** | ❌ **完全缺失** | 需接 `pystoi`/`speechmetrics` 等外部库或自研 |
| 鲁棒性评估（阵列误差、麦失配、增益失配、混响/噪声扫描） | ❌ **完全缺失** | `beamforming_2` 只有理想假设下的曲线 |
| 报告/基线库（横向对比、回归看板） | ❌ **完全缺失** | — |

**判定**：产物④ 是**"公式有、框架无"**。建议：指标公式参考 `beamforming_2` + `pyroomacoustics/metrics.py`，评估框架（指标注册、场景矩阵、报告输出、回归门禁）**全新自研**，并与产物②的数据工厂耦合。

### 4.5 产物⑤ 完整文档

| 环节 | 状态 |
|---|---|
| 可参考的现成文档 | `pyroomacoustics`：`docs/`（Sphinx）+ ReadTheDocs + CHANGELOG + notebook；`BeamformIt`：`Doxyfile` + `docs/` + README 参数表（质量很高）；`beamformers`：README + 函数级论文引用注释 |
| 可直接复用的文档 | ❌ 无（文档必须描述自有架构、自有阵列规格、自有指标口径） |
| 可复用的**写法模板** | ✅ `BeamformIt/README.md` 的"参数表 + 编译 + 运行 + 输出"结构；`pyroomacoustics/CHANGELOG.rst` 的 Keep-a-Changelog + SemVer |

**判定**：文档 **100% 自建**，但"参数表式 README + 语义化 CHANGELOG"的模板可直接照搬。

### 4.6 映射汇总

| 产物 | 可直接复用 | 需重写 | 完全缺失 |
|---|---|---|---|
| ① 阵列→C 算法工具 | 导向矢量与 BF 权重（pyroomacoustics）、权重→FIR（`fir_approximation_ls`） | 阵列几何模型（需支持产品阵形，而非 ULA/单圈）、参数校验 | C/C++ codegen、流式运行时、定点化、算力预算 |
| ② 仿真数据集工具 | 房间仿真/RIR/多通道生成/SNR 控制（pyroomacoustics） | 阵列参数与场景的联动配置 | 场景编排 DSL、噪声/语料库、标注与版本化 |
| ③ Demo | 波束图/DOA/RIR/频谱可视化（pyroomacoustics、beamforming_2 图型） | 展示层组合 | 统一算法调用壳、交互与试听、实时对比 |
| ④ 评估工具 | SNR/PESQ/IS、DI/WNG/FBR 公式、RT60/直达 SNR | 指标计算封装（采样率、参考对齐） | 评估框架、STOI/SI-SDR/WER/RTF/算力、鲁棒性扫描、基线库 |
| ⑤ 文档 | 文档模板（BeamformIt 参数表、pyroomacoustics CHANGELOG） | — | 全部自有文档内容 |

**一句话结论**：**开源基线把"算法公式"和"仿真物理"这两块给足了，把"几何→代码""数据工厂""评估框架""实时端侧"这四块完全留白了。**

---

## 5. 商业化风险

### 5.1 许可证合规（最高优先级）

| 仓库 | 许可状态 | 商用可否 | 关键动作 |
|---|---|---|---|
| pyroomacoustics | MIT（`LICENSE`） | ✅ 可 | 保留版权声明；随二进制附 Eigen(MPL-2.0)/nanoflann/pybind11/tinybvh 的 NOTICE；SOFA 数据逐文件核对（`data/sofa_files.json`） |
| beamformers | MIT（`LICENSE.md`） | ✅ 可 | 保留声明；复核"借自 `fgnt/nn-gev`"部分的来源许可 |
| usb_4_mic_array | Apache-2.0（`LICENSE`） | ⚠️ 部分 | 脚本/协议可用；**固件二进制授权需 XMOS/Seeed 书面确认** [假定] |
| BeamformIt | **无 LICENSE** | ❌ 暂不可 | 法务澄清根许可；**单独确认 `external/FFTReal-2.11` 的授权**（仓内文本为 WTFPL v2，但上游有 GPL 分发史）→ 若为 GPL，静态链接即传染 |
| beamforming (MATLAB) | 无 LICENSE | ❌ 不可 | 仅阅读；如需使用联系 `jorgengrythe` |
| beamforming_2 | 无 LICENSE | ❌ 不可 | 仅阅读；联系 zhenyuhuang0501 |
| Beamforming-for-speech | 无 LICENSE | ❌ 不可 | 仅阅读 |
| BF-design-with-DL | 无 LICENSE | ❌ 不可 | 仅阅读（且领域不匹配，无必要） |
| Sound_Localization | 无 LICENSE | ❌ 不可 | 仅阅读公式 |

**传染性条款结论**：9 个仓库的根目录**均未声明 GPL/AGPL/LGPL/SSPL**。唯一的 copyleft 线索集中在 `BeamformIt/external/FFTReal-2.11/`（仓内 `license.txt` 为 WTFPL v2，`ffft/test/stopwatch/` 中出现 GNU 字样）→ **必须由法务定性**，不能由工程侧推断。**在定性前，禁止把 `BeamformIt` 源码或其 FFTReal 编译产物链接进任何交付物。**

**实操建议**
1. 建立"**三色清单**"：绿（MIT/Apache，可进产品）/ 黄（待授权：BeamformIt、usb_4_mic 固件）/ 红（无许可：其余 6 个，只读）。
2. 引入 SCA 工具（如 `reuse`/`scancode`）对**最终二进制**做许可头与依赖树扫描，并把 `SBOM` 纳入发布门禁。
3. 代码入库前强制"来源登记"（仓库/文件/行/上游 URL/许可），避免"抄了公式顺手抄了代码"。

### 5.2 专利风险

- **本报告不做专利结论**。需要说明的事实：MVDR/GSC/MUSIC/SRP-PHAT 等基础算法来自公开文献（如 `beamformers/README.md` 与各文件注释直接引 IEEE 论文），**算法思想层面通常不构成新风险**；风险主要落在**具体实现细节、端侧产品形态与厂商专利**。
- 需要重点 FTO 检索的方向 [假定，需 IP 团队执行]：多麦阵列定向拾音与波束切换、双讲/回声消除组合方案、神经波束成形的推理部署、阵列自校准。
- **`usb_4_mic_array` 是反面提醒**：其 AEC/NS/DOA 能力在**闭源固件**里，说明该领域存在密集的工程专利与商业实现；若产品要对标其能力清单（`tuning.py:18`–`:60`），需同步做该清单的 FTO。

### 5.3 端侧算力与实时性

| 风险 | 证据 | 影响 |
|---|---|---|
| 无任何实时实现 | 9 仓库全部整段/批处理；`BeamformIt` 也是"读文件→写文件"（`src/fileinout.cc` 驱动） | 实时链路（分帧、重叠、延迟补偿、状态保持、无动态内存）**从零设计** |
| MVDR 复杂度 | 逐频点协方差求逆 `O(F·M³)`（`beamformers/beamformers.py:294`–`:316`；`complexGMM_mvdr.py:67`；`pyroomacoustics/beamforming.py:1422`） | 16kHz/512 点 STFT/10ms 帧移下，M=8 的逐帧求逆在低端 MCU 上不可行；需子带降维、递推协方差、或换浮点 DSP |
| 时域实现更重 | `TD_MVDR` 对 `(M·512)²` 求逆（`beamformers.py:83`） | 只能离线 |
| 无定点/无 SIMD/无内存模型 | 9 仓库均无 | 需独立做定点化、溢出分析、峰值内存预算、MCPS 实测 |
| 采样率口径不一致 | usb_4_mic 固定 16k（`README.md`）；MATLAB 实测数据 44.1k（`examplesSteeredResponse.m:17`）；PESQ 仅 8/16k（`metrics.py:199`） | **先定采样率，否则指标不可比**；48k 需重采样或改指标口径 |
| 延迟预算无参考 | 无一处给出算法延迟 | 需自定（建议按帧长+重叠+FIR 长度核算，含 `filters_from_weights` 的 `non_causal` 取舍 `beamforming.py:635`） |

### 5.4 数据依赖

| 依赖 | 证据 | 风险 |
|---|---|---|
| 需要"纯噪声段/纯目标段" | `beamformers/beamformers.py:251`–`:254` 强制要求 | 真实场景无此前提 → 必须补 VAD/掩码/DOA，否则算法不可用 |
| CGMM 需长时批数据做 EM | `Beamforming-for-speech/beamformer/complexGMM_mvdr.py:57` 全量迭代 | 冷启动与快速自适应难 |
| 仿真不能替代实测 | pyroomacoustics 的 ISM/RT 是模型，`room.py:3001` `measure_rt60` 也需真实 RIR 校核 | 必须建"真机采集 → 仿真标定 → 回灌"的闭环 |
| 语料/噪声库授权 | `datasets/timit.py:15`（LDC 付费）；`datasets/google_speech_commands.py:38`（公开数据集，需核对其条款） | 训练/评估语料与噪声库的**商用授权是独立采购项** [假定] |
| 真实阵列数据 | 仅 `Beamforming-for-speech/sample_data/*.wav`（6ch）与 `beamforming-vk0sveef/data/int16/*.int16` 两份 | 数量与场景远不够；需自采（可用 `usb_4_mic` 6 通道模式采集原始 4 麦数据） |

### 5.5 工程化缺口

| 缺口 | 证据 | 补齐动作 |
|---|---|---|
| 无统一 API/无对象模型 | `beamformers` 函数式 vs `pyroomacoustics` 类 vs `BeamformIt` CLI | 自定接口层（建议：`ArraySpec` + `BfConfig` + `process(frame)->frame`） |
| 无版本策略 | `BeamformIt` README 明示"不设新版本号"；`beamformers` 停在 0.5.1 | 自有 SemVer + 兼容矩阵 |
| 测试覆盖不均 | 仅 `pyroomacoustics`（106 测试）与 `beamformers`（1 个 unittest）有测试；其余 0 | 自建 pytest + 数值回归（以 beamformers 输出为基准） |
| 无 CI/无静态检查 | 除 `pyroomacoustics/.github/workflows/` 外均无 | 自建 lint/type/coverage/benchmark 流水线 |
| 无性能基准 | 无一处有 benchmark | 自建 RTF/MCPS/内存基准，纳入每次提交 |
| 仓库卫生 | `beamforming_2`、`Beamforming-for-speech` 提交了 `__pycache__/*.pyc`；`beamforming_2` 有 `tempary_not_used.py` 死代码与 `# this value is wrong`（`parameters.py:54`） | 若参考其公式，需逐条复核正确性 |
| 无 license header 一致性 | 无 HEADER/SPDX | 自有代码统一 SPDX 头 |

### 5.6 风险登记表（按优先级）

| # | 风险 | 等级 | 影响 | 缓解 |
|---|---|---|---|---|
| R1 | 6 个仓库无许可，含最想复用的 `BeamformIt` C++ 骨架 | **高** | 一旦误用将导致产品许可瑕疵，返工成本极高 | 立即出三色清单；法务书面结论；在结论前只读 |
| R2 | `BeamFormIt/external/FFTReal` 授权不明（WTFPL vs GPL） | **高** | 可能触发 GPL 传染，波及整个端侧二进制 | 独立法务定性；必要时替换为自研/许可清晰的 FFT |
| R3 | 端侧实时化全空白 | **高** | 算法可行性 ≠ 端侧可行性，可能到产品化才暴露 | 阶段②提前做 C 原型 + MCPS/RTF 实测 |
| R4 | 无 GSC / 后滤波 / 神经 BF | **中高** | 差异化能力缺失，只能做到"可用的经典 BF" | 立项即把这三项列为自研课题（各有明确文献与参考） |
| R5 | 算法依赖"纯噪声段"前提 | **中高** | 真实场景效果会显著低于论文数字 | 先做 VAD/DOA 联合方案，再评估 BF |
| R6 | 真实数据与噪声/语料库不足 | **中** | 指标不可信、模型过拟合仿真 | 建数据工厂 + 语料采购 + 真机采集 |
| R7 | 采样率/阵列规格未定 | **中** | 所有基线数字不可比 | 立项首周锁定 16k/48k、4/6/8 麦、阵形 |
| R8 | 评估框架缺失（尤其 STOI/SI-SDR/WER/RTF） | **中** | 无法量化"效果"与"能力"，验收无依据 | 产物④ 与②同步设计 |
| R9 | `usb_4_mic` 固件授权与专利密集 | **中** | 硬件路线受限 | 商务路径确认；或改用可编程 DSP/NPU 方案 |
| R10 | 无 SBOM/SCA | **低中** | 合规审计被动 | 发布门禁纳入 SCA |

---

## 6. 建议的技术基线组合

### 6.1 选型结论（一张表）

| 层 | 建议基线 | 许可 | 用法 |
|---|---|---|---|
| **仿真与数据内核** | `pyroomacoustics` | MIT | 直接依赖：`Room`/`ShoeBox`/`from_corners`/`from_mesh`、`compute_rir`、`simulate`、`MicrophoneArray`、`direct_snr`、`rt60_theory` |
| **阵列几何与导向矢量** | 自研 `ArraySpec`，公式参考 `beamforming-vk0sveef/algorithm/steeringVector.m` | — | 公式可自由使用，代码重写；支持 ULA/UCA/平面/任意 3D + 阵元指向性 |
| **BF 权重（原型与对照）** | `beamformers` | MIT | 直接依赖：`MVDR`/`MSNR`/`SDW_MWF`/`MB_MVDR`/`MB_GEV` 作为**数值基准**，用于验证自研实现的正确性 |
| **BF 设计（DI/WNG/鲁棒超指向/频不变）** | `beamforming_2` 的**公式** | 无许可 | 只读；按其类清单重写（`pattern_design_beamforming.py:99`–`:275` 是关键对照系） |
| **权重 → FIR → C 代码** | `pyroomacoustics/beamforming.py:248/635` + 自研 codegen | MIT + 自有 | FIR 系数生成直接用；codegen 自研 |
| **C++ 工程架构** | `BeamformIt` **架构借鉴**（分块、TDOA、自适应加权、配置化） | 无许可 | **代码不复制**；待法务澄清；若澄清失败，改用 pyroomacoustics 的 C++ 工程风格（`libroom_src/`） |
| **DOA** | `pyroomacoustics/doa` | MIT | MUSIC/SRP-PHAT/TOPS/FRIDA/CSSM 直接可用；ESPRIT/root-MUSIC 自补（公式参考 `Sound_Localization`） |
| **单通道/后滤波** | `pyroomacoustics/denoise` + `adaptive` | MIT | 单通道降噪可用；**多通道后滤波需自研** |
| **神经 BF** | 无基线 | — | 自研（建议 mask-based：复用 `beamformers` 的掩码权重接口做后端，前端用 NN 估掩码/DOA） |
| **端侧能力对标** | `usb_4_mic_array` 的 `tuning.py` 参数表 | Apache-2.0（固件另计） | 作为功能清单与默认参数基线，不复制固件 |
| **评估指标** | `pyroomacoustics/metrics.py` + `beamforming_2` 的 DI/WNG + 自研 STOI/SI-SDR/RTF | MIT/公式 | 指标层复用，框架自研 |

### 6.2 为什么这样选（理由）

1. **许可证可闭环**：唯一能"既进产品又不惹麻烦"的两块正好覆盖了最大价值区——`pyroomacoustics`（仿真+指标+FIR+DOA）与 `beamformers`（BF 权重基准）。这两个都是 MIT，且 `pyroomacoustics` 有 CI/CHANGELOG/106 测试，可作为**唯一被允许长期依赖的第三方**。
2. **仿真必须选 pyroomacoustics**：产物②的核心是"物理可信的 RIR + 任意阵列 + 可控 SNR/SIR"。9 个仓库里只有它能同时满足"任意 3D 坐标 + 房间几何/材料 + ISM/RT + 直达 SNR 校核"，并且 C++ 后端保证规模可跑。MATLAB 版 `beamforming` 虽有几何，但只有窄带 CSM，且无许可、需 MATLAB。
3. **算法核以 `beamformers` 为"金标准"**：它是 MIT、有单测、有 wav 回归数据（`wavs/mix.wav`/`nn.wav`/`spk.wav`/`gt.wav`），非常适合作为自研 C 实现的**逐位/逐 dB 对照基准**。注意两处必须修正后再作基准：`MVDR` 实为 MPDR（`:192`）、`TD_MVDR` 只能离线（`:83`）。
4. **设计类公式取 `beamforming_2`，但不取代码**：DI/WNG/FBR、鲁棒超指向、频不变波束图是"阵列能力评估"（产物④）与"波束设计"（产物①）的教科书口径。作者本人已在 `parameters.py:54` 标注三阶差分参数有误，说明该仓库**不能当作可信实现**，只能当作**公式索引**。
5. **C++ 骨架"看 `BeamformIt`，不抄 `BeamformIt`**：它是唯一展现了"通道数不定、质量不定、分块处理、带连续性约束的时延估计、自适应加权"的工程量级实现，架构极具参考价值；但许可与 FFTReal 是硬障碍。**建议把它的架构画成设计图，由自研实现落地**，并把"盲 TDOA + 自适应加权"作为**无几何先验时的兜底策略**（产品若允许用户提供几何，则优先用几何导向的 MVDR/GSC）。
6. **必须正面承认三个"没有"**：GSC、多通道后滤波、神经 BF。这三项决定了产品能否从"能用"走到"好用/有差异"，且**恰好是开源基线给不了的**。建议在立项文档里把它们写成独立的可行性课题，而不是藏在"复用开源"的措辞里。
7. **`usb_4_mic_array` 的价值是"对标"而非"复用"**：它的 `PARAMETERS` 表（`tuning.py:18`–`:60`）是一份现成的端侧可调参数清单（AEC 冻结/归一、AGC 目标电平、NS 过减因子与增益下限、VAD 阈值、HPF 截止、CNI、瞬态抑制、RT60 估计），可直接转成自研的参数设计输入与验收口径；6 通道模式（处理后 + 4 路原始）可当**数据采集前端**。
8. **`BF-design-with-DL` 在能力盘点中应计为 0**：它是毫米波通信预编码，唯一迁移价值是"可微 BF + 无监督任务损失"的方法论（`utils.py:26`）。把它算进"已有神经波束成形能力"会误导立项判断。

### 6.3 分阶段推进建议（本阶段只做基线与方案）

| 阶段 | 目标 | 关键产出（非产品代码） | 退出条件 |
|---|---|---|---|
| **P0 合规与规格锁定** | 消除许可不确定性；锁定输入边界 | 三色许可清单与法务结论；采样率/阵形/麦数/端侧平台与算力预算；指标口径定义（采样率、PESQ 版本、STOI 版本） | 6 个无许可仓库"只读"被制度确认；`FFTReal` 定性完成；规格冻结 |
| **P1 算法可行性** | 证明"经典 BF 在目标阵列上确实有效" | 基于 `pyroomacoustics` 仿真 + `beamformers` 基准的 4 条曲线：DAS / MVDR / SDW-MWF / CGMM-MVDR；指标 SI-SDR + STOI + PESQ + DI/WNG；场景矩阵（混响 T60 × SNR × 干扰角） | 目标阵列上 SI-SDR 提升与 DI/WNG 达到预设阈值；与 `beamformers` 参考实现的数值偏差在容差内 |
| **P2 端侧可行性** | 证明"能跑在端侧" | C 原型（自研）+ MCPS/峰值内存/延迟/RTF 实测；定点 vs 浮点对比；M=4/8、帧长/帧移、子带数扫描 | 目标平台 RTF < 0.3（[假定] 需按平台定）且内存达标 |
| **P3 能力补齐** | 补齐 GSC / 多通道后滤波 / 神经 BF | 三条技术路线的方案与仿真对比报告 | 明确"哪条进产品、哪条只做预研" |
| **P4 五项产物落地** | 工具化 | ①codegen ②数据工厂 ③demo ④评估框架 ⑤文档 | 五件产物可被开发团队独立使用 |

**建议的"最小可信验证集"（P1 用）**：4 麦环形（16 kHz，半径 4–5 cm）+ 线阵（间距 4 cm）两种阵列；T60 ∈ {0.2, 0.4, 0.6} s；SNR ∈ {0, 5, 10, 15} dB；干扰 ∈ {单点人声 45°/90°、扩散噪声、电视/音乐}；每格 ≥ 20 条语句。这个矩阵用 `pyroomacoustics` 可在单机批量生成，是产物②的雏形。

---

## 7. 假定与待确认清单

| # | 事项 | 现状 | 建议责任方 |
|---|---|---|---|
| A1 | 6 个无许可仓库能否获得授权 | 仅知"无 LICENSE 文件" | 法务 + 架构 |
| A2 | `BeamformIt/external/FFTReal-2.11` 实际授权（WTFPL v2 vs GPL） | 仓内文本为 WTFPL v2，上游有 GPL 分发史 | 法务（**阻塞项**） |
| A3 | `usb_4_mic_array` 预编译固件是否受 Apache-2.0 覆盖 | 未知 | 法务 + 商务（XMOS/Seeed） |
| A4 | `beamformers` "借自 `fgnt/nn-gev`" 部分的许可 | README 未标注 | 法务 + 架构 |
| A5 | `pyroomacoustics` 构建期第三方（Eigen/nanoflann/pybind11/tinybvh）许可 | 仅从 `external/CMakeLists.txt` 看到仓库与 tag | 法务（发布前置） |
| A6 | `pyroomacoustics` 内置 SOFA 数据逐文件许可 | `data/sofa_files.json` 标注多为 CC0 | 法务（发布前置） |
| A7 | PESQ 依赖的 ITU P.862 可执行文件授权 | `metrics.py:169` 仅给路径 | 法务 |
| A8 | 各仓库"维护状态" | 本地为单提交快照，无法用 git 历史判断 | 架构（查上游 issue/commit 频率） |
| A9 | `beamforming_2`、`Beamforming-for-speech`、`Sound_Localization` 的上游归属 | README/文件头推断 | 架构 |
| A10 | 端侧平台、算力/功耗/内存预算、采样率、阵列规格 | 未定义 | 总体架构 + 音频系统架构 |
| A11 | 训练/评估语料与噪声库的商用授权 | 未采购 | 产品 + 法务 |
| A12 | 专利 FTO 结论 | 本报告不做 | IP 团队 |
| A13 | MATLAB 仓库所需工具箱清单 | 未验证（无 MATLAB 环境） | 音频算法核心（如需交叉验证） |
| A14 | 各 Python 仓库在 Python 3.13 / 新版 NumPy 下的可运行性 | 未实测（环境无 numpy） | 音频算法核心（P1 首步） |

---

## 附录 A：关键证据索引（便于复核）

**beamformers**
- `beamformers/beamformers.py:30/99/169/203/238/358/445/478/540/679/739/784` — TD_MVDR/TD_MWF/MVDR/MSNR/导向矢量估计/SDW_MWF/MWF_Oracle/BeamformIt 封装/MB_MVDR/MB_GEV/掩码/相位校正
- `beamformers/beamformers.py:192` — `MVDR` 使用混合协方差（实为 MPDR）
- `beamformers/beamformers.py:251-254` — 强制要求纯噪声/纯目标段
- `beamformers/beamformers.py:83` — 时域实现 `(M·frame_len)²` 求逆
- `LICENSE.md` — MIT；`setup.py` — 版本 0.5.1、依赖
- `beamformers/tests/test_beamformers.py` — 单测；`.travis.yml` — Python 2.7/3.6

**pyroomacoustics**
- `pyroomacoustics/room.py:605/809/1264/1371/1499/2300/2367/2459/2548/2710/2905/3001/3043/3240`
- `pyroomacoustics/beamforming.py:93/118/145/176/205/248/266/343/571/635/672/701/897/938/971/1071/1087/1122/1166/1422`
- `pyroomacoustics/doa/{music,normmusic,srp,tops,frida,cssm}.py`、`doa/doa.py:291`
- `pyroomacoustics/metrics.py:129/146/164/169/196/246`
- `pyroomacoustics/denoise/{spectral_subtraction,iterative_wiener,subspace}.py`、`adaptive/{lms,rls,subband_lms}.py`
- `pyroomacoustics/libroom_src/rir_builder.cpp`、`external/CMakeLists.txt:4-40`、`data/sofa_files.json`、`datasets/timit.py:15`
- `LICENSE`、`CHANGELOG.rst:105`、`tests/`（106 个）、`.github/workflows/{lint,pythonpackage}.yml`

**BeamformIt**
- `src/tdoa.cc:183/199/270/455/1783`、`src/delaysum.cc:285/390/420`、`src/BeamformIt.cc`、`includes/global.h:20`、`includes/delaysum.h:35`
- `CMakeLists.txt:25`、`do_beamforming.sh`、`cfg-files/RT06s_conf.cfg`、`README.md`（参数表）
- `external/FFTReal-2.11/license.txt` — WTFPL v2；根目录**无 LICENSE**

**beamforming（MATLAB）**
- `algorithm/steeringVector.m:1`、`algorithm/arrayFactor.m:1`、`algorithm/CSM.m:1`、`algorithm/weightingVectorMinimumVariance.m:29`、`algorithm/steeredResponse{DelayAndSum,MinimumVariance,Music,FunctionalBeamforming}.m`、`algorithm/deconvolution{DAMAS,CleanSC}.m`
- `acousticCameraSimulator.m:9` — 依赖缺失的 `data/arrays/AMD256.mat`
- `examplesBeampattern.m:11`、`examplesSteeredResponse.m:17`（44.1 kHz）、`int16Beamforming/readInt16.m`、`data/int16/loudspeaker-anechoic-chamber.int16`

**beamforming_2**
- `uniform_linear_arrays.py:26`（仅 ULA）、`parameters.py:22/29/32/61`
- `frequency_domain_beamforming/{fixed,adaptive,differential,pattern_design}_beamforming.py`、`time_domain_beamforming/{fixed,adaptive,differential}_beamforming.py`
- `time_domain_beamforming/fixed_beamforming.py:21/33/44`（WNG/DI/FBR）、`frequency_domain_beamforming/base.py:81/96`、`beamforming.py:322/340`

**Beamforming-for-speech-enhancement**
- `beamformer/delaysum.py:7/21/35/41`（圆阵）、`beamformer/minimum_variance_distortioless_response.py`、`beamformer/complexGMM_mvdr.py:31/57/112/131/148`、`beamformer/util.py:11`
- `sample_data/*.wav`（6 通道）

**usb_4_mic_array**
- `tuning.py:18-60`（`PARAMETERS` 全表，含 `DOAANGLE`）、`dfu.py`、`README.md`（固件/采样率/6 通道模式）、`odas.cfg`、`MicArrayV3_firmware/*.bin`、`LICENSE`（Apache-2.0）

**BF-design-with-DL**
- `train.py:23-40`、`utils.py:26-31`、`channel_gen_LOS.m:1-18`、`HybridPrecoding.m`、`power_allocation.m`

**Sound_Localization_Algorithms**
- `MUSIC+ESPRIT+MVDR+MinNorm+Beamforming/DOA.m:6-12`、`MUSIC_implement2/doa_music.m`、`root-MUSIC/rootMUSIC.m`、`Beamforming/beamfoming.m:16-22`、`GCC-PHAT/README.md`、`SRP-PHAT/README.md`（仅文档）

---

## 附录 B：本次检索用的关键否定证据

以下结论来自对本工作区 9 个仓库的全文检索（`Grep`），用于支撑"能力缺失"的判断：

| 检索关键词 | 命中 | 结论 |
|---|---|---|
| `GSC` / `Griffiths` / `generalized sidelobe` | **0** | 无 GSC 实现 |
| `Zelinski` / `McCowan` / `postfilter` | **0** | 无多通道后滤波 |
| `tensorflow` / `torch` / `keras`（音频域） | 仅 `BF-design-with-DL`（通信）与 `pyroomacoustics/tests/random/*`（测试对照） | 无语音神经 BF |
| `delay_and_sum` / `DelayAndSum` | 见 §3.2 | DAS 覆盖充分 |
| `licen`（根目录） | 仅 3 个仓库命中 | 6 个仓库无许可 |
