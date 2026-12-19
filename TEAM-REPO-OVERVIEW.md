# 团队 10 仓库联合概览（只读分析）

| 项 | 内容 |
|---|---|
| 范围 | BF-design-with-DL、BeamformIt、Beamforming-for-speech-enhancement、Hearur、Sound_Localization_Algorithms、beamformers、beamforming、beamforming_2、pyroomacoustics、usb_4_mic_array |
| 方式 | 全程只读：`ls / find / cat / grep / wc` + 少量只读 Python 探测（查已装依赖版本、试 import）。未改任何代码或配置、未装依赖、未执行写类 git 操作 |
| 标注 | **[已核实]** 仓库文件逐字可查（附文件:行）；**[推断]** 由结构/依赖/环境推断，未实跑验证 |
| 行数口径 | `*.py` / `*.m` / `src/*.cc + includes/*.h`，排除 `.git` 与 `__pycache__` |
| 本机环境 | Python 3.13、numpy 2.5.3、scipy 1.18.0、soundfile 0.14.0；无 tensorflow、无 matlab/octave |

---

## 1. 一页结论

1. **10 个仓库里只有 `pyroomacoustics` 是"工具链级"仓库**：房间 ISI/射线追踪仿真 + DOA + Beamformer + STFT + 指标，MIT，106 个测试文件，CHANGELOG 记录 0.11.0（2026-12-12）。其余多为脚本、教学代码或单一用途工具。[已核实]
2. **`BF-design-with-DL` 与音频无关**：它是毫米波大规模 MIMO 混合预编码的 DL 仿真（载频 28 GHz、64 天线、3 径、以"速率"为损失），只是名字里都有 beamforming。[已核实：channel_gen_LOS.m:22、utils.py:8、train.py:24-40]
3. **音频波束形成有 4 套实现，但互补而非重复**：BeamformIt=盲 TDOA+Viterbi+DS（无几何）；beamformers=权重级 MVDR/GEV/MWF（无几何）；Beamforming-for-speech-enhancement=6 麦圆环 DS/MVDR/CGMM-MVDR；beamforming_2=30+ 种 ULA 算法与阵列指标（教学）。
4. **声源定位有 3 套**：pyroomacoustics.doa（7 种，宽带、远/近场可选）、Sound_Localization（ULA 谱估计，MATLAB/Python 教学）、BeamformIt（GCC-PHAT TDOA）。前两者互补，第三者偏"时延前端"。
5. **房间声学仿真只有 1 套**（pyroomacoustics）；`beamforming`(MATLAB) 只做同频平面波合成与阵列因子，不含房间。
6. **硬件侧只有 `usb_4_mic_array`**（XVF3000，4 麦，6 通道固件，DFU + 板载 DSP 参数 + ODAS 配置），且必须真机。
7. **`Hearur` 不是算法仓库而是契约/验收层**：MAD v1 阵列描述（50 字段）+ `mad_lint` 校验器 + 24 行验证矩阵，`core/ sim/ eval/ demo/ codegen/` 目前只有 `.gitkeep`。
8. **许可**:4 个有明确许可（pyroomacoustics MIT、beamformers MIT、usb_4_mic_array Apache-2.0、BeamformIt Apache-2.0），6 个无 LICENSE 文件（BF-design-with-DL、BForSE、Sound_Localization、beamforming(MATLAB)、beamforming_2、Hearur）。其中 BF-design 的 MATLAB 文件头另标 CC BY-NC 4.0（禁商用）。
9. **共同缺口**:没有任何仓库提供"实时 / 端侧 / 定点 / 4 麦圆环"的现成产品级实现；也没有任何一个仓库的代码能覆盖"阵列描述→代码生成"的链路。

---

## 2. 总览矩阵

| # | 仓库（目录） | 领域 | 语言 / 规模 | 主入口 | 许可 | 一句话定位 |
|---|---|---|---|---|---|---|
| B1 | pyroomacoustics | 房间声学仿真 + 阵列处理工具箱 | Python 27,960 行 + C++ 4,610 行 / 106 测试文件 | `import pyroomacoustics as pra` | MIT | 唯一全链路工具链 |
| B2 | BeamformIt | 会议录音盲 filter-and-sum BF | C++ 5,225 行（src+includes） | `cmake . && make` → `./BeamformIt -C cfg` | Apache-2.0（文本在 docs/license.txt） | 稳健 TDOA/Viterbi 前端 |
| B3 | beamformers | 离线 BF 权重实现 | Python 1,040 行 | `pip install beamformers` → `MVDR(mix, nn)` | MIT | 权重级数值对标 |
| B4 | Beamforming-for-speech-enhancement | 6 麦圆环语音增强 | Python 563 行 | `python delaysum_test.py` 等 3 个脚本 | 无 | 圆环几何 + CGMM mask 示例 |
| B5 | beamforming_2 | 30+ 波束算法仿真 | Python 3,579 行 | `python beamforming_compare.py` | 无 | ULA 算法速查 + 阵列指标 |
| B6 | beamforming（MATLAB） | 声学相机 / 声源成像 | MATLAB 4,245 行 | `examplesBeampattern.m`、`examplesSteeredResponse.m`、`acousticCameraSimulator.m` | 无 | 波束图 / 反卷积校核 |
| B7 | Sound_Localization_Algorithms | DOA 教学资料集 | MATLAB 375 + Python 133 行 | 各目录 `.m` / `3_DOA_estimation_MUSIC.py` | 无 | 谱估计教学对照 |
| B8 | usb_4_mic_array | ReSpeaker 4 麦硬件工具 | Python 1,165 行 + 固件 bin | `dfu.py`、`tuning.py`、`test/rms.py` | Apache-2.0（固件为专有二进制） | 采集 / DFU / 参数 |
| B9 | BF-design-with-DL | 毫米波 MIMO 混合预编码（DL） | Python 326 + MATLAB 376 行 | `train.py` / `train_v2.py` / `test.py` | 无（MATLAB 文件头 CC BY-NC 4.0） | **与音频无关** |
| B10 | Hearur | 阵列能力工程（规范/校验） | Python 3,288 行 + 文档 15,772 行 | `python -m mad_lint check <profile>` | 无（内部） | 契约与验收层 |

---

## 3. 逐仓分析

### B1 pyroomacoustics —— 唯一工具链级仓库

- **定位**:为"快速构建并评测多源多麦场景"而生：房间冲激响应（ISM + 射线追踪）、STFT 引擎、以及波束形成/DOA/自适应滤波/盲分离/单通道降噪的参考实现。[已核实：README.rst 摘要段；pyroomacoustics/\_\_init\_\_.py:1-40]
- **技术栈**:Python ≥3.10（pyproject.toml `requires-python`），C++ 核心 `libroom`（ISM/RT），Cython + pybind11 + cmake 构建（pyproject `[build-system]`）；运行依赖仅 numpy/scipy；sounddevice / samplerate / mir_eval / python-sofa / soxr 为可选（requirements.txt）。
- **目录与入口**:`room.py`、`beamforming.py`、`doa/`、`simulation/`、`directivities/`、`denoise/`、`bss/`、`adaptive/`、`transform/`、`metrics.py`、`experimental/`、`datasets/`；`examples/` 30+ 脚本；`tests/` 106 个 `test_*.py`。入口示例 [examples/beamforming_delay_and_sum.py](file:///workspace/pyroomacoustics-de7djdms/examples/beamforming_delay_and_sum.py#L1-L25)、[examples/doa_algorithms.py](file:///workspace/pyroomacoustics-de7djdms/examples/doa_algorithms.py#L1-L40)。
- **关键模块**
  - 房间与仿真:`Room`(room.py:809)、`ShoeBox`(:3043)、`AnechoicRoom`(:3240)；`image_source_model()`(:2300)、`ray_tracing()`(:2367)、`simulate()`(:2548)、`rt60_theory()`(:2905)。[已核实：[room.py](file:///workspace/pyroomacoustics-de7djdms/pyroomacoustics/room.py#L2300-L2380)]
  - 阵列与 BF:`Beamformer`(beamforming.py:571)；阵列构造 `linear_2D_array`(:93)、`circular_2D_array`(:118)、`square_2D_array`(:176)、`spiral_2D_array`(:205)；权重 `far_field_weights`(:1071)、`rake_delay_and_sum_weights`(:1087)、`rake_max_sinr_filters`(:1342)、`rake_mvdr_filters`(:1422)；`filters_from_weights()` 把频域权重最小二乘投影成时域 FIR。
  - 导向矢量支持近场:`steering_vector_2D_from_point`（beamforming.py:700+）默认用真实距离 `D=distance(R,X)`；`ff=True` 才切平面波。
  - DOA:`DOA` 基类(doa/doa.py:137) + `ModeVector` 的 `mode="far"/"near"`（doa.py:32-96：near 用 `sqrt(Δx²+Δy²+Δz²)`，far 用点积投影）；算法 MUSIC / NormMUSIC / SRP / CSSM / WAVES / TOPS / FRIDA（doa/\_\_init\_\_.py:111-131）。
  - 指向性:`directivities/` 含解析心形族、实测表、球谐、直方图。
  - 指标:`metrics.py` 的 `median/mse/itakura_saito/snr/pesq/sweeping_echo_measure`；`pesq` 需外部可执行 `./bin/pesq`（metrics.py:169-181）。
- **限制**
  - 源码树不能直接 import:本机实测 `ImportError: cannot import name 'libroom'`（C++ 扩展未编译）；须走 cmake/Cython 工具链或装 PyPI wheel。[已核实：本次 import 测试]
  - PESQ 依赖外部二进制，非纯 Python。
  - 2D 房间仿真已标记 deprecated（CHANGELOG.rst "Unreleased / Deprecated"）。
  - 依赖链较重（samplerate、soxr、python-sofa 等在 requirements 中）。

### B2 BeamformIt —— 最成熟的盲 TDOA + DS 前端

- **定位**:面向会议录音（NIST RT/AMI/CHiME3）的 filter-and-sum 波束形成，对通道数、拓扑、阵元位置、通道质量几乎不做假设。[已核实：[README.md](file:///workspace/BeamformIt-hl7xz8ix/README.md#L1-L12)]
- **技术栈**:C++（main + 4 个类），cmake 构建；唯一外部库 libsndfile；FFT 用内置 FFTReal-2.11（external/）；3.5 起去掉 boost 与 libsamplerate，自己实现 `parse_options`。
- **目录与入口**:`src/{BeamformIt.cc, delaysum.cc, tdoa.cc, fileinout.cc, parse_options.cc, support.cc}`、`includes/*.h`、`cfg-files/`（RT06s / AMI / CHiME3）、`run-files/`、`do_beamforming.sh`。主入口 [src/BeamformIt.cc:37](file:///workspace/BeamformIt-hl7xz8ix/src/BeamformIt.cc#L37-L66) → `parse_options` 读参数 → `Open_Input_Channels` → 选参考通道 → 逐段 TDOA → 求和输出。
- **关键模块与算法**
  - GCC-PHAT 时延估计 + 逐段 N-best:`nbest_amount` 默认 4（parse_options.cc:42）；FFT 窗取 2 的幂（tdoa.cc:65-66）。
  - Viterbi 时延平滑：单通道 N-best Viterbi + 多通道联合 Viterbi（tdoa.cc:183 "Double Viterbi acoustic Modeling"、:455、:749）。
  - 参考通道 3 种策略（BeamformIt.cc:138-167）；基于平均互相关的选优（delaysum.cc:178-220）。
  - 自适应通道权重与逐段求和（delaysum.cc 的 `Set_Channels_Weights` / `Channels_Sum`）。
  - 输出：`.sph` 主输出、`.del/.del2` 时延、`.ovl` 重叠、`.weat` 权重、`.info`（README 输出章节）。
- **限制**
  - **几何无关**:只用时延，没有阵元坐标/近远场/导向矢量模型（global.h 的 `Configuration` 只有 `margin/delay_variance/...` 等时延参数）。因此无法做几何导向或近场校正。[已核实：[global.h](file:///workspace/BeamformIt-hl7xz8ix/includes/global.h#L24-L84)]
  - 通道上限 `MAXNUMCH=128` 编译期常量（global.h:20）。
  - 维护状态：README 最后记录版本 3.51（2014-07），此后仅 "Github 提交日志"。
  - 示例配置指向作者机器绝对路径（RT06s_conf.cfg 的 `source_dir=/vol/corpora/...`），开箱不可直接跑；仓库无单元测试。
  - 许可文本放在 `docs/license.txt`（Apache-2.0），根目录无 LICENSE 文件——合规登记时容易漏。

### B3 beamformers —— 最干净的"权重级"实现

- **定位**:把经典 BF（MVDR、MSNR、MWF、SDW-MWF、mask-based MVDR/GEV、Oracle 上界）用最短的 numpy 写法实现，输入 `(n_mics, time)`，输出增强波形；导向矢量由数据协方差估计，不需外部提供。[已核实：[README.md](file:///workspace/beamformers-0y9j4d4c/README.md#L1-L14)]
- **技术栈**:Python + numpy/scipy/soundfile；`pip install beamformers`（setup.py 版本 0.5.1，MIT）。
- **目录与入口**:`beamformers/beamformers.py`（797 行，单文件）、`beamformers/tests/`、`examples/example.py`、`wavs/`。入口 [examples/example.py](file:///workspace/beamformers-0y9j4d4c/examples/example.py#L1-L30)。
- **关键模块**
  - `stft/istft`(14/18)、`TD_MVDR`(30，`frame_step=1` 逐样本)、`TD_MWF`(99)、`MVDR`(169)、`MSNR`(203)。
  - `estimate_steering_vector`(238)：逐频点取混合（或目标）协方差主特征向量——**不建模声传播，属"场无关"**。
  - `mvdr_weights`(294)、`condition_covariance`(316，对角加载，注明借自 fgnt/nn-gev)、`apply_beamforming_weights`(326)。
  - `SDW_MWF`(358)、`MWF_Oracle`(445)、`MB_MVDR`(540)/`MB_GEV`(679) + `calculate_masks`(739，IBM/IRM/WFM/PSM) + `get_power_spectral_density_matrix`(759)。
  - `BeamformIt`(478)：对 B2 的 subprocess 包装。
- **限制**:测试几乎全被注释（当前仅有 1 个 active 用例 `test_mwf`，test_beamformers.py:93）；时域版本 `frame_step=1` 不可实时；无阵列几何接口（不能指定阵元坐标/角度）；维护停在 2017-2020 量级（travis 配置仍在）。
- **本机实测**:`import beamformers` 成功（soundfile 0.14.0 可用）。

### B4 Beamforming-for-speech-enhancement —— 6 麦圆环示例

- **定位**:6 麦圆环阵列上的 DS / MVDR / CGMM-MVDR 三条最小可运行示例，输出增强 wav。[已核实：[README.md](file:///workspace/Beamforming-for-speech-enhancement-r55ljjlp/README.md#L1-L3)]
- **技术栈**:Python + numpy/scipy/soundfile，脚本式（无 setup.py）。
- **目录与入口**:`beamformer/{delaysum.py 45, minimum_variance_distortioless_response.py 108, complexGMM_mvdr.py 153, util.py 115}`；`delaysum_test.py`、`minimum_variance_distortioless_response_test.py`、`complexGMM_mvdr_test.py`；`sample_data/` 6 通道 ×10.4 s @16 kHz；`output/` 已含 3 个增强 wav 与 `mask.png`。
- **关键模块**
  - 圆环导向矢量：`exp(-j2πf·(D/2)·cos(θ−φ_m)/c)`，`D=0.1 m`，6 麦间隔 60°（delaysum.py:21-33；测试脚本 `MIC_ANGLE_VECTOR=[0,60,120,180,270,330]`）。远场平面波、全向假设。
  - MVDR：前后向估计 SCM + `pinv` + `w=R⁻¹a/(aᴴR⁻¹a)`（mvdr.py:47-102）。
  - CGMM-MVDR：EM 迭代估计噪声/含噪 SCM 与语音 mask，再喂给 MVDR（complexGMM_mvdr.py:26-120）。
- **限制**
  - **无许可**。
  - 用了已移除的 numpy 别名：`np.complex`(mvdr.py:34)、`np.int`(mvdr.py:39,51,93；util.py:42,43,45)、`np.float`(util.py:16)。本机 numpy 2.5.3 已无这些别名 → 直接 ImportError/AttributeError。
  - `spec2wav` 固定按 60 s 预分配（util.py:79），长音频会截断。
  - 假设声源在阵列平面内、远场、全向阵元。

### B5 beamforming_2 —— ULA 算法合集（教学/速查）

- **定位**:时域/频域 × 固定/自适应/差分/波束图设计共 30+ 种波束形成的对比与出图，核心是 ULA + 波束图/指向性/白噪声增益。[已核实：[README.md](file:///workspace/beamforming_2-sojc7h0l/README.md#L1-L22)]
- **技术栈**:Python + numpy/scipy/matplotlib。注意：模块用裸 import（`from parameters import constants`），必须把仓库根加入 `sys.path`；声速常量以 **cm/s** 表示（parameters.py:19 `'c': 34000.0`）。
- **目录与入口**:`beamforming.py`（`BeamformingViewer` 调度与出图）、`frequency_domain_beamforming/`、`time_domain_beamforming/`、`uniform_linear_arrays.py`、`plot.py`、`parameters.py`、`util.py`、`pic/` 100+ 已生成图、`__pycache__` 为 cpython-37。入口 [beamforming_compare.py](file:///workspace/beamforming_2-sojc7h0l/beamforming_compare.py#L1-L13)。
- **关键模块（按类清点）**
  - 频域固定：`DelayAndSum`、`DelayAndSumChebyWin`、`MaximumDirective`、`RobustSuperdirective`、`MinimumNorm`、`NullSteering`、`Subspace`。
  - 频域自适应：`Wiener`、`MVDR`、`Tradeoff`、`LCMV`。
  - 频域差分：`FirstOrder`/`SecondOrder`/`CardioidSecondOrder`/`ThirdOrder`/`CardioidThirdOrder`/`HyperCardioidThirdOrder`/`SuperCardioidThirdOrder`/`MinimumNorm`。
  - 波束图设计：`NonRobust`、`Robust`、`FreqInvariant`、`RegularizedLeastSquares`、`ConstrainedLeastSquares`、`JointMaxWhiteNoiseGain`、`JointConstrainedLeastSquares`、`JointTradeoff`。
  - 时域：`DelayAndSum`、`MaximumDF`、`RobustSuperDirective`、`MinimumNorm`、`NullSteering`、`Wiener`、`MVDR`、`Tradeoff`、`MaximumSNR`、`LCMV`、`First/Second/ThirdOrderMinimumNorm`、`Supercadioid`。
  - 指标：`white_noise_gain` / `directivity` / `front_back_ratio`（time_domain_beamforming/fixed_beamforming.py:21-57）。
  - 导向矢量与扩散场相干：`steer_vector`（frequency_domain_beamforming/base.py:20-43，`exp(-2jπf·τ)`）、`diffuse_noise_coherence`（base.py:46-66，sinc 模型）。
- **限制**
  - **无许可**。
  - `scipy.linalg.pinv2` 已被移除：`time_domain_beamforming/fixed_beamforming.py:8,84,105,146`、`adaptive_beamforming.py:2,164`、`differential_beamforming.py:9` 会导入失败。本机 scipy 1.18.0 实测 `ImportError: cannot import name 'pinv2'`（仅时域分支受影响，频域分支用 `pinv` 可用）。
  - 仅 ULA、仅远场；常量单位 cm 与 m 混用易错（如 `d_mic` 为 cm，`c` 为 cm/s）。
  - 无测试；`test.py` 只有两行。

### B6 beamforming（MATLAB，声学相机）—— 波束图与反卷积校核

- **定位**:任意 1D/2D/3D 阵型的阵列因子与波束图计算、DS/MV 波束图、同频多源信号合成、DS/MV/MUSIC/Functional 的 steered response、以及 DAMAS / CLEAN / CLEAN-SC 反卷积。[已核实：[README.md](file:///workspace/beamforming-cpe2k1s7/README.md#L1-L6)]
- **技术栈**:MATLAB（脚本/函数，用到 `bsxfun`、`pol2cart`）。无外部工具箱声明。
- **目录与入口**:`algorithm/`（15 个函数）、`beampattern/`（DS/MV）、`plot/`（10 个绘图函数，含球面波束图与 omni/cardioid 显示）、`int16Beamforming/`（128 麦 int16 读入 + 时/频域示例）、`data/int16/`（1 段实测 `.int16` + 说明 json）、`examplesBeampattern.m`、`examplesSteeredResponse.m`、`acousticCameraSimulator.m`。
- **关键模块**
  - 远场平面波导向矢量 `e=exp(jk(ux+vy+wz))`（[steeringVector.m:52-70](file:///workspace/beamforming-cpe2k1s7/algorithm/steeringVector.m#L52-L70)）。
  - MV 带对角加载（steeredResponseMinimumVariance.m:23-33）；DS（steeredResponseDelayAndSum(+Optimized).m）；MUSIC（steeredResponseMusic.m）；Functional（mapOrder 默认 20）。
  - DAMAS：`Y = A Q` 的 Gauss-Seidel 迭代 + 负值截零（deconvolutionDAMAS.m:22-45）；CLEAN / CLEAN-SC。
  - 声学相机示例：`acousticCameraSimulator.m` 用 `data/arrays/AMD256.mat`（256 元阵列权重）在二维扫描面上成像。
- **限制**
  - **无许可**；需 MATLAB（本机无 matlab/octave）。
  - `acousticCameraSimulator.m:8` 依赖 `data/arrays/AMD256.mat`，但仓库中**没有 `data/arrays/` 目录** → 该入口不可跑。[已核实：文件清单]
  - `int16Beamforming/examplesInt16BeamformingTimeDomain.m:5,19-21` 硬编码 `/Users/` 路径且把阵元坐标留成全 0 待用户填 → 需改代码才能跑。
  - 只做窄带/单频（示例 f=800 Hz、5 kHz），非宽带语音链路。

### B7 Sound_Localization_Algorithms —— DOA 教学资料集

- **定位**:波束形成、GCC-PHAT、SRP-PHAT、MUSIC（3 种）、root-MUSIC、ESPRIT/MVDR/MinNorm 的入门实现与结图，附 1 篇 PDF 论文。[已核实：[README.md](file:///workspace/Sound_Localization_Algorithms-mityaqu7/README.md#L1-L15)]
- **技术栈**:MATLAB 375 行 + Python 133 行 + 图片/PDF；无 LICENSE。
- **内容与关键实现**
  - `Beamforming/beamfoming.m`:17 元十字阵，**近场**球面距离 `sqrt((x−xi)²+(y−yi)²+(z−zi)²)`，c=334、fs=1000、f=500（教学量级）。
  - `MUSIC+ESPRIT+MVDR+MinNorm+Beamforming/DOA.m`:ULA N=10、d=0.5λ，MUSIC/ESPRIT/MVDR/MinNorm/Classical 五合一，一次出 4 张图。
  - `MUSIC_implement2/doa_music.m`:7 元 ULA、2 信源、单快拍 1024；`MUSIC_implement1/implement-2.m`:16 元半波长 ULA 的波束域 vs 阵元域对比（C=340、fc=1000）。
  - `root-MUSIC/rootMUSIC.m`:多项式求根法，但波长用 `2π·3e8/w` → **射频口径**（rootMUSIC.m:11）。
  - `MUSIC-DOA-Estimation/*.py`:三步流程（生成源→生成阵元信号→MUSIC 谱），参数 fc=1e6、fs=1e7、c=3e8、d=150 → **射频/雷达口径**，不是音频。
- **限制**
  - `GCC-PHAT/` 与 `SRP-PHAT/` 目录**只有 README.md，没有代码**。[已核实：文件清单]
  - 无许可、无封装、无测试；各子目录物理口径不一致（c=334 / 340 / 3e8 混用），直接复用会引入量纲错误。
  - 结论：只作教学对照，不适合当音频基线。

### B8 usb_4_mic_array —— 唯一硬件侧仓库

- **定位**:ReSpeaker USB 4 Mic Array（XMOS XVF3000）的固件烧写、板载 DSP 参数调节、采集与演示。[已核实：[README.md](file:///workspace/usb_4_mic_array-eejbm665/README.md#L5-L14)]
- **技术栈**:Python（pyusb + click）操作 USB 设备；固件为二进制；另附 ODAS 配置。
- **目录与入口**:`dfu.py`（DFU 协议：DETACH/DNLOAD/UPLOAD/GETSTATUS/...）、`dfu_windows.py`、`tuning.py`（参数表读写）、`1_channel_firmware.bin` / `6_channels_firmware.bin`（各 148,992 B）+ `MicArrayV3_firmware/*_4.0.0_*.bin`、`test/{rms.py, echo.py, kws.py, player.py, respeaker.wav}`、`odas.cfg`；requirements：`pyusb==1.0.2`、`click==7.0`。
- **关键内容**
  - 固件通道语义：1 通道=ASR 处理音；6 通道=`ch0` ASR 处理音、`ch1-4` 4 麦原始、`ch5` 回放（README:36-37）。
  - 板载算法参数：AEC/AGC/HPF/CNI/STATNOISE/NONSTATNOISE/ECHO/VAD 等，以及只读 `DOAANGLE`（tuning.py:19-60，读取接口 tuning.py:126）。
  - ODAS：`map:(2,3,4,5)`、`fS=16000`（odas.cfg:10,29），即取 6 通道固件的 4 路原始麦做实时定位/跟踪。
- **限制**
  - 必须真机；`pyusb==1.0.2` 为硬钉版本。
  - `test/*.py` 依赖 `voice_engine`、`pyaudio`、`pocketsphinx`（test/REAME.md），且通过 git submodule 取 `pocketsphinx-data`（`.gitmodules`）——子模块未初始化时不可跑。
  - 固件是专有二进制，虽然仓库 LICENSE 为 Apache-2.0，但不能视为固件开源。
  - 文档与产物不一致：README:96 提到的 `6_channels_firmware_6.02dB.bin`、`6_channels_firmware_12.04dB.bin` 在仓库中不存在。

### B9 BF-design-with-DL —— 名字相同、领域不同（明确排除）

- **定位**:论文 "Beamforming Design for Large-Scale Antenna Arrays Using Deep Learning"（IEEE WCL）的仿真代码：用神经网络从**不完美 CSI** 直接输出模拟波束形成向量，最大化频谱效率。[已核实：[README.md](file:///workspace/BF-design-with-DL-ui4nlzhd/README.md#L1-L12)]
- **技术栈**:TensorFlow/Keras（README 要 tf-gpu 1.12.0；另提供 tf 2.3 版本）；MATLAB 生成信道数据。
- **结构**:`utils.py`（`Nt=64`、`trans_Vrf` 相位→复权重、`Rate_func` 速率损失、`mat_load`）、`train.py`/`test.py`、`utils2.py`/`train_v2.py`/`test_v2.py`（差异仅是 `batch_dot` 调用与 `tf.keras.callbacks` 前缀，见两文件 diff）；MATLAB `HybridPrecoding.m`、`power_allocation.m`、`channel_gen_LOS.m`、`gen_samples.m`；`train_set/example/{train,test}/{pcsi,ecsi}.mat`（实测形状 `(10, 1, 64)`，即每集仅 10 个样本）；`temp_trained.h5`。
- **关键内容**
  - BFNN：BN→Flatten→BN→Dense256→BN→Dense128→Dense(Nt)→相位→复模拟波束，损失直接用负速率（train.py:24-40；[utils.py:26-31](file:///workspace/BF-design-with-DL-ui4nlzhd/utils.py#L26-L31)）。
  - 信道：28 GHz 载频、Nt=64、Nr=4、3 径（channel_gen_LOS.m:22；gen_samples.m:8 调用 `channel_gen_LOS(20,100,3,3,1,64,4)`）。
  - 对比算法：`HybridPrecoding.m`/`power_allocation.m` 改编自 Alkhateeb 2014 代码，文件头声明 **CC BY-NC 4.0**（禁商用）。
- **限制**
  - 与音频波束形成**无任何关系**（天线阵列、毫米波信道、无时域波形）。
  - 仓库无 LICENSE；MATLAB 部分为 CC BY-NC。
  - 依赖 TF 1.12/2.3 时代 API（本机无 tensorflow，未实测）；`test.py:47` 硬编码 Windows 路径 `F:\google_driver\...`。
  - 示例数据仅 10 样本，不足以复现论文曲线（README 也说明"仅为跑通示例"）。

### B10 Hearur —— 契约/验收层（团队自建）

- **定位**:面向麦克风阵列的语音增强**工程骨架**：规范、校验工具、验证矩阵、审计记录；`core/ sim/ eval/ demo/ codegen/ third_party/` 目前只有 `.gitkeep`，**尚无 DSP 实现**。[已核实：README 目录表 + 文件清单]
- **技术栈**:Python（`mad_lint` + pytest）+ YAML profile；`requirements-dev.txt` 只有 `PyYAML>=6.0`、`pytest>=8.0`。
- **目录与入口**
  - `tools/mad_lint/`：`schema.py`(243)、`checks_mad.py`(1055)、`checks_pipe.py`(170)、`derived.py`(147)、`core.py`(211)、`cli.py`(165) —— 共 2,028 行。
  - `tests/test_mad_v1.py`(394) + `tests/fixtures/profiles/`（P01/P02/P04/P09/P11/P13 + 9 个负向用例）。
  - `docs/plan/**`：总纲 `overall-plan.md`、`audio-system-plan.md`、`algorithm-plan.md`、`SPEC/MAD-v1.md`、`MATRIX/`、`G0/`、`profiles/`、`reviews/`，md 合计 15,772 行。
  - `.github/workflows/g0-mad-v1.yml`：CI 判据 = 字段数 50（45 可写 + 5 派生）、P01/P02/P11 通过、N01–N08+P15 必须被拒、单测全绿。
  - 入口：`PYTHONPATH=tools python -m mad_lint check <profile>`；`python -m pytest tests -q`。
- **关键内容**:MAD v1（Merged Array Descriptor，`mad/1.0`，单位强制 mm/deg，50 字段含 5 个只读派生）描述"设备是什么"；PIPE v1 描述"算法怎么做"，两者分离；24 行验证矩阵 + 133 个门槛键。
- **限制**:无产品代码；无 LICENSE；文档高度自指（md5/版本链/冻结记录），新读者进入成本高；其内部"9 仓分析"的结论应与本报告交叉核对（本报告为独立取证）。

---

## 4. 重叠与互补

### 4.1 能力矩阵（✓ 有实现 / ○ 仅示例或部分 / — 无）

| 能力 | B1 pra | B2 BeamformIt | B3 beamformers | B4 BForSE | B5 bf_2 | B6 bf(MATLAB) | B7 SoundLoc | B8 usb | B9 BF-DL | B10 Hearur |
|---|---|---|---|---|---|---|---|---|---|---|
| 远场 DS / 固定波束 | ✓ | ✓ | ○(TD_MVDR) | ✓ | ✓ | ✓ | ✓ | — | — | — |
| MVDR / LCMV / 自适应 | ✓ | ○(权重自适应) | ✓ | ✓ | ✓ | ✓ | ○ | — | — | — |
| mask / CGMM 类 | — | — | ✓(oracle mask) | ✓(CGMM) | — | — | — | — | — | — |
| GCC-PHAT / TDOA | ○(experimental) | ✓ | — | — | — | — | ○(仅 README) | — | — | — |
| 子空间 DOA（MUSIC 等） | ✓(7 种) | — | — | — | — | ○(MUSIC) | ✓(ULA 教学) | ○(固件黑盒) | — | — |
| SRP-PHAT | ✓ | — | — | — | — | — | ○(仅 README) | — | — | — |
| 房间 RIR 仿真 | ✓(ISM+RT) | — | — | — | — | — | — | — | — | — |
| 反卷积 / 声成像 | ○(experimental) | — | — | — | — | ✓(DAMAS/CLEAN-SC) | — | — | — | — |
| 频域权重→时域 FIR | ✓ | — | — | — | ○ | — | — | — | — | — |
| 评估指标（PESQ/STOI 等） | ✓(PESQ 需外部 bin) | — | — | — | — | — | — | — | — | 规范层 |
| 硬件采集 / DFU / 板载 DSP | — | — | — | — | — | — | — | ✓ | — | — |
| 实时 / 端侧 / 定点 | — | — | — | — | — | — | — | ○(固件内) | — | 仅规划 |
| DL 端到端优化 | — | — | — | — | — | — | — | — | ✓(非音频) | — |
| 阵列描述 / 验收矩阵 | — | — | — | — | — | — | — | ○(几何写在 odas.cfg) | — | ✓ |

### 4.2 三组重叠

- **音频波束形成（4 套）**：B2/B3/B4/B5 + B1 的 `Beamformer`。
  - B2 强在**无先验的 TDOA 稳健性**（Viterbi 平滑、坏帧剔除、参考通道自适应），弱在**没有几何**；
  - B3 强在**权重公式与 Oracle 上界**，弱在**没有几何、没有流式**；
  - B4 强在**圆环几何 + CGMM mask**，弱在代码年代久（已不可直接跑）；
  - B5 强在**算法覆盖面（30+）与阵列指标定义**，弱在工程可用性（bare import、单位混用、pinv2 断裂）；
  - B1 强在**通用性（任意阵列坐标 + 近远场 + RIR 驱动）**，弱在它是"框架"而非"产品算法"。
- **声源定位（3 套）**：B1.doa / B7 / B2(TDOA) / B8(固件)。
  - 只有 B1 同时具备**宽带处理 + 7 种算法 + 近场可选 + SRP-PHAT**；
  - B7 是**窄带 ULA 教学**，且部分子目录是射频口径；
  - B2 是**时延域前端**，不做角度谱；
  - B8 的 DOA 是固件黑盒（`DOAANGLE` 只读）。
- **仿真（1+0.5 套）**：B1 提供房间级 RIR（ISM/RT）；B6 只提供同频平面波多源合成（无房间、无混响）。二者正交，可叠加使用。

### 4.3 建议的互补流水线

```
设备几何/契约  B10 (MAD v1)  +  B8 (真机几何/采集)
        │
        ▼
仿真数据      B1 room.py (ISM/RT, 多通道 RIR)  +  B6 (平面波多源，用于阵列因子校核)
        │
        ▼
DOA          B1 doa/ (MUSIC/NormMUSIC/SRP/CSSM/TOPS/FRIDA, far|near)
        │         └─ 稳健性对照：B2 的 GCC-PHAT + Viterbi
        ▼
波束形成     权重对标 B3 ── 圆环/CGMM B4 ── 算法选型 B5 ── 离线盲基线 B2 ── 通用框架 B1
        │
        ▼
指标/验收    B1 metrics (median/mse/SNR/PESQ) + B10 MATRIX/thresholds.yaml
```

---

## 5. 角色建议（基线 / 工具链 / 参考实现）

| 角色 | 仓库 | 依据 |
|---|---|---|
| **离线基线（首选）** | BeamformIt（B2） | 唯一"开箱即用的完整 BF 前端"：GCC-PHAT + N-best + Viterbi + 自适应权重 + 多格式输出；Apache-2.0；但需几何信息时须外挂 |
| **权重/数值标注基线** | beamformers（B3） | MIT；`mvdr_weights`/`MB_GEV`/`MWF_Oracle` 可作"正确答案"比对；本机 import 通过 |
| **工具链（可直接依赖）** | pyroomacoustics（B1） | MIT；仿真 + DOA + Beamformer + 指标 + 106 测试；注意需编译 C++ 扩展 |
| **采集与真值** | usb_4_mic_array（B8） | 唯一硬件侧；提供固件通道语义与 ODAS 几何 |
| **参考实现（只读公式）** | beamforming_2（B5）、BForSE（B4）、beamforming/MATLAB（B6） | 均无许可：读结构/公式，独立重写；不拷贝代码表达 |
| **教学对照（低价值）** | Sound_Localization（B7） | 无许可、无封装、口径混杂；仅用于确认公式 |
| **契约与验收骨架** | Hearur（B10） | MAD + lint + 验证矩阵，可把上面各仓的产物纳入统一验收 |
| **明确排除** | BF-design-with-DL（B9） | 领域为毫米波 MIMO 预编码，无音频时域信号 |

---

## 6. 可用性限制汇总

### 6.1 许可

| 仓库 | 许可证据 | 结论 |
|---|---|---|
| pyroomacoustics | `LICENSE`（MIT）、pyproject `license = "MIT"` | 可用，保留版权声明 |
| beamformers | `LICENSE.md`（MIT, ETH Zurich） | 可用 |
| usb_4_mic_array | `LICENSE`（Apache-2.0） | 代码可用；**固件 bin 为专有**，不可反编译 |
| BeamformIt | `docs/license.txt` 前 6 行（Apache-2.0）+ 内置 FFTReal 为 WTFPL | 可用；注意许可文本不在根目录 |
| BF-design-with-DL | 无 LICENSE；MATLAB 文件头 CC BY-NC 4.0 | 禁商用；且领域无关 |
| BForSE / beamforming_2 / beamforming(MATLAB) / Sound_Localization / Hearur | 无 LICENSE 文件 | 默认"保留所有权利"，只读思想与公式 |

### 6.2 平台与依赖

| 仓库 | 硬约束 | 本机实测 |
|---|---|---|
| pyroomacoustics | Python ≥3.10；cmake + C++ 工具链 + Cython/pybind11 构建 `libroom` | 源码树 `import pyroomacoustics` → `ImportError: cannot import name 'libroom'` |
| BeamformIt | Linux/macOS + cmake + libsndfile（`-dev`） | 未编译（约束内不做构建） |
| beamformers | numpy/scipy/soundfile | `import beamformers` 成功 |
| BForSE | 需 numpy<1.24（`np.complex/np.int/np.float`） | numpy 2.5.3 已无这些别名 → 不可跑 |
| beamforming_2 | 需 scipy<1.6（`scipy.linalg.pinv2`），且仓库根需在 `sys.path` | scipy 1.18.0 → `ImportError: cannot import name 'pinv2'`（时域分支） |
| beamforming(MATLAB)、Sound_Localization、BF-design 的 .m 部分 | MATLAB（或 Octave） | 无 matlab/octave |
| BF-design-with-DL | TensorFlow 1.12 / 2.3 | 无 tensorflow |
| usb_4_mic_array | 真机 XVF3000 + pyusb==1.0.2；测试脚本另需 voice_engine / pyaudio / pocketsphinx | 无硬件、未初始化 submodule |
| Hearur | PyYAML + pytest | 未安装（按要求不装依赖） |

### 6.3 维护状态（依据仓库内文档时间戳与配置，未查 git 历史）

| 仓库 | 信号 | 判断 |
|---|---|---|
| pyroomacoustics | CHANGELOG 0.11.0（2026-12-12），pyproject 支持 Py3.10–3.15 | 活跃 [已核实] |
| Hearur | 文档冻结 2026-12-19，CI 就绪 | 活跃（内部） |
| beamformers | travis 配置、0.5.1、测试多被注释 | 停滞 [推断] |
| BeamformIt | README 版本记录止于 3.51（2014-07） | 停滞 [已核实] |
| BForSE / beamforming_2 | `__pycache__` 为 cpython-36 / 37；代码含 2019–2020 注释 | 停滞 [已核实] |
| beamforming(MATLAB) | 函数头 "Last updated 2017-02-27" | 停滞 [已核实] |
| BF-design-with-DL | TF 1.12/2.3 时代；论文 2019 | 停滞 [已核实] |
| Sound_Localization | 图片+教学脚本，无版本信息 | 停滞 [推断] |
| usb_4_mic_array | 固件 4.0.0 目录存在；README 引用缺失文件 | 半停滞 [推断] |

### 6.4 数据与文档缺口

- **BF-design-with-DL**:示例训练/测试集各仅 10 个样本（实测 `(10,1,64)`），无法复现论文曲线；完整数据需从 Google Drive/百度云外取。
- **beamforming(MATLAB)**:`acousticCameraSimulator.m` 依赖的 `data/arrays/AMD256.mat` 缺失；`int16Beamforming` 示例需用户自填 128 麦坐标。
- **Sound_Localization**:`GCC-PHAT/`、`SRP-PHAT/` 只有 README，无实现；`MUSIC算法讲解/` 只有截图。
- **BeamformIt**:`cfg-files/*.cfg` 指向作者机器绝对路径；无测试；无 CI。
- **BForSE**:README 仅 3 行；`output/` 已含结果但脚本在新 numpy 下跑不通。
- **beamformers**:README 较完整，但 10 个测试里 9 个被注释。
- **usb_4_mic_array**:README 引用的两个 6.02/12.04 dB 固件文件不存在；`test/*.py` 依赖未列入 requirements 的 voice_engine。
- **Hearur**:`core/sim/eval/demo/codegen/third_party` 全为空占位；文档中大量 md5 自指与版本链，阅读成本高。

---

## 7. 推断与待证实清单

| # | 内容 | 依据 | 状态 |
|---|---|---|---|
| I-1 | pyroomacoustics 装 PyPI wheel 后可直接使用（含 libroom） | 源码树 import 失败、README 称提供预编译 wheel | **[推断]** 未安装验证 |
| I-2 | BeamformIt 在 linux+gcc+libsndfile 下可编译并跑通 | README 编译说明；Hearur 文档称已编译跑通 | **[推断]** 本次未编译 |
| I-3 | BForSE / beamforming_2 修补废弃 API 后可跑 | 断裂点已定位（np.* 别名、pinv2） | **[推断]** 未修补验证 |
| I-4 | usb 6 通道固件映射（ch0 ASR / ch1-4 raw / ch5 playback） | README:37 | **[推断]** 无硬件核对 |
| I-5 | beamforming(MATLAB) 的反卷积/Functional 结果正确 | 代码有完整注释与参考文献，但无可执行环境 | **[推断]** 未运行 |
| I-6 | 各仓维护状态 | 文档时间戳、`__pycache__` 版本、依赖版本 | **[推断]** 未查 git 历史（约束禁止） |
| I-7 | B5 的 `pic/` 下 100+ 图确实由当前代码生成 | 文件名与 `beam_label` 命名规则一致（`{beam_type}_M_{M}_d_{d}_phi_{phi}`） | **[推断]** 未重跑 |

---

## 8. 证据索引（关键文件:行）

| 结论 | 证据 |
|---|---|
| BF-design 属毫米波 MIMO，非音频 | [channel_gen_LOS.m:22](file:///workspace/BF-design-with-DL-ui4nlzhd/channel_gen_LOS.m#L22)（28 GHz）、[utils.py:8](file:///workspace/BF-design-with-DL-ui4nlzhd/utils.py#L8)（Nt=64）、[train.py:24-40](file:///workspace/BF-design-with-DL-ui4nlzhd/train.py#L24-L40)（BFNN 结构）、[HybridPrecoding.m:20-32](file:///workspace/BF-design-with-DL-ui4nlzhd/HybridPrecoding.m#L20-L32)（天线码本） |
| BeamformIt 无几何模型 | [global.h:24-84](file:///workspace/BeamformIt-hl7xz8ix/includes/global.h#L24-L84)、[tdoa.h:13-78](file:///workspace/BeamformIt-hl7xz8ix/includes/tdoa.h#L13-L78) |
| BeamformIt Viterbi / GCC-PHAT | [tdoa.cc:183](file:///workspace/BeamformIt-hl7xz8ix/src/tdoa.cc#L183-L199)、[tdoa.cc:455](file:///workspace/BeamformIt-hl7xz8ix/src/tdoa.cc#L455-L491)、[parse_options.cc:42](file:///workspace/BeamformIt-hl7xz8ix/src/parse_options.cc#L42) |
| BeamformIt 通道上限 128 | [global.h:20](file:///workspace/BeamformIt-hl7xz8ix/includes/global.h#L20) |
| BeamformIt 许可在 docs/ | [docs/license.txt:1-6](file:///workspace/BeamformIt-hl7xz8ix/docs/license.txt#L1-L6) |
| beamformers 导向矢量由协方差估计 | [beamformers.py:238-291](file:///workspace/beamformers-0y9j4d4c/beamformers/beamformers.py#L238-L291) |
| beamformers 权重与 mask | [beamformers.py:294](file:///workspace/beamformers-0y9j4d4c/beamformers/beamformers.py#L294-L320)、[:540](file:///workspace/beamformers-0y9j4d4c/beamformers/beamformers.py#L540-L570)、[:739](file:///workspace/beamformers-0y9j4d4c/beamformers/beamformers.py#L739-L760) |
| beamformers 测试覆盖率低 | [test_beamformers.py:93](file:///workspace/beamformers-0y9j4d4c/beamformers/tests/test_beamformers.py#L93)（唯一 active 用例） |
| BForSE 圆环导向矢量 | [delaysum.py:21-33](file:///workspace/Beamforming-for-speech-enhancement-r55ljjlp/beamformer/delaysum.py#L21-L33) |
| BForSE 已废弃 numpy API | [util.py:16](file:///workspace/Beamforming-for-speech-enhancement-r55ljjlp/beamformer/util.py#L16)、[util.py:42](file:///workspace/Beamforming-for-speech-enhancement-r55ljjlp/beamformer/util.py#L42)、[mvdr.py:34](file:///workspace/Beamforming-for-speech-enhancement-r55ljjlp/beamformer/minimum_variance_distortioless_response.py#L34) |
| beamforming_2 导向矢量与扩散场 | [base.py:20-66](file:///workspace/beamforming_2-sojc7h0l/frequency_domain_beamforming/base.py#L20-L66) |
| beamforming_2 pinv2 断裂 | [fixed_beamforming.py:8](file:///workspace/beamforming_2-sojc7h0l/time_domain_beamforming/fixed_beamforming.py#L8) |
| beamforming_2 声速单位 cm/s | [parameters.py:19](file:///workspace/beamforming_2-sojc7h0l/parameters.py#L19) |
| MATLAB 声学相机远场导向矢量 | [steeringVector.m:52-70](file:///workspace/beamforming-cpe2k1s7/algorithm/steeringVector.m#L52-L70) |
| MATLAB DAMAS 反卷积 | [deconvolutionDAMAS.m:22-45](file:///workspace/beamforming-cpe2k1s7/algorithm/deconvolutionDAMAS.m#L22-L45) |
| MATLAB 缺数组文件 | [acousticCameraSimulator.m:8](file:///workspace/beamforming-cpe2k1s7/acousticCameraSimulator.m#L8-L11)（`data/arrays/AMD256.mat` 不存在） |
| Sound_Localization ULA 谱估计 | [DOA.m:14-76](file:///workspace/Sound_Localization_Algorithms-mityaqu7/MUSIC+ESPRIT+MVDR+MinNorm+Beamforming/DOA.m#L14-L76) |
| Sound_Localization 射频口径 | [rootMUSIC.m:11](file:///workspace/Sound_Localization_Algorithms-mityaqu7/root-MUSIC/rootMUSIC.m#L11)、[3_DOA_estimation_MUSIC.py:8-11](file:///workspace/Sound_Localization_Algorithms-mityaqu7/MUSIC-DOA-Estimation/3_DOA_estimation_MUSIC.py#L8-L11) |
| Sound_Localization 近场示例 | [beamfoming.m:40-42](file:///workspace/Sound_Localization_Algorithms-mityaqu7/Beamforming/beamfoming.m#L40-L42) |
| Sound_Localization GCC/SRP 无代码 | [GCC-PHAT/README.md](file:///workspace/Sound_Localization_Algorithms-mityaqu7/GCC-PHAT/README.md#L1-L8)、[SRP-PHAT/README.md](file:///workspace/Sound_Localization_Algorithms-mityaqu7/SRP-PHAT/README.md#L1-L8) |
| usb 6 通道固件语义 | [README.md:36-37](file:///workspace/usb_4_mic_array-eejbm665/README.md#L36-L37) |
| usb 板载参数与 DOA | [tuning.py:19](file:///workspace/usb_4_mic_array-eejbm665/tuning.py#L19-L60)、[tuning.py:126](file:///workspace/usb_4_mic_array-eejbm665/tuning.py#L126) |
| usb ODAS 几何与通道映射 | [odas.cfg:10](file:///workspace/usb_4_mic_array-eejbm665/odas.cfg#L10-L29) |
| pyroomacoustics 房间与 BF 入口 | [room.py:2300](file:///workspace/pyroomacoustics-de7djdms/pyroomacoustics/room.py#L2300-L2380)、[beamforming.py:571](file:///workspace/pyroomacoustics-de7djdms/pyroomacoustics/beamforming.py#L571-L640) |
| pyroomacoustics DOA 近/远场 | [doa/doa.py:32-96](file:///workspace/pyroomacoustics-de7djdms/pyroomacoustics/doa/doa.py#L32-L96) |
| pyroomacoustics 算法清单 | [doa/__init__.py:111-131](file:///workspace/pyroomacoustics-de7djdms/pyroomacoustics/doa/__init__.py#L111-L131) |
| pyroomacoustics PESQ 需外部 bin | [metrics.py:169-181](file:///workspace/pyroomacoustics-de7djdms/pyroomacoustics/metrics.py#L169-L181) |
| Hearur 为规范/校验层 | [tools/mad_lint/checks_mad.py](file:///workspace/Hearur-n0w7wb4q/tools/mad_lint/checks_mad.py)、[.github/workflows/g0-mad-v1.yml](file:///workspace/Hearur-n0w7wb4q/.github/workflows/g0-mad-v1.yml#L1-L60)、[SPEC/MAD-v1.md](file:///workspace/Hearur-n0w7wb4q/docs/plan/SPEC/MAD-v1.md#L1-L40) |

---

## 9. 附：本次分析未做的事

- 未编译任何 C/C++ 工程（BeamformIt、pyroomacoustics 的 libroom）。
- 未安装任何依赖，未创建虚拟环境。
- 未运行任何仓库的测试或示例脚本（只做 import/断言级探测）。
- 未执行写类 git 操作（未 checkout / commit / 修改历史），未读取 git 历史用于判断维护状态。
- 未修改任何现有文件；本文件为新增的分析产物。
