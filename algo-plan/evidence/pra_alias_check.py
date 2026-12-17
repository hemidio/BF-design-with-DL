"""A.2 #35 证据脚本：numpy 侧 4 麦 UCA(r=32 mm) DS 波束图（与 Octave #23 同口径）
运行：/tmp/venv-pra/bin/python pra_alias_check.py   （仅需 numpy）
输入：无外部数据，解析生成理想单源 CSM：R = a0 a0^H，a0 为 phi=0 的导向矢量
输出：逐频率的 -3 dB 主瓣宽度、90°/180° 归一化响应
"""
import numpy as np

c = 343.0
r = 0.032
M = 4
angs = np.deg2rad(np.arange(M) * 90.0)
mic = np.array([[r*np.cos(a), r*np.sin(a), 0.0] for a in angs]).T   # 3xM（阵列中心为原点）
ph = np.deg2rad(np.arange(-180, 180, 0.5))


def steer(phi_rad, f):
    u = np.array([np.cos(phi_rad), np.sin(phi_rad), 0.0])
    tau = -(mic.T @ u) / c                     # M
    return np.exp(-2j*np.pi*f*tau) / M         # DS 权 a/M


print('f_Hz  w3dB_deg  resp90  resp180   (R1: M=4, r=32mm, d_max=64mm, 解析 CSM, phi 网格 0.5deg)')
for f0 in [1000, 2000, 3000, 3750, 4000, 6000]:
    a0 = steer(0.0, f0)
    R = np.outer(a0, a0.conj())
    resp = np.array([abs(np.vdot(a0, steer(p, f0)))**2 for p in ph])
    resp /= resp.max()
    half = resp > 0.5                          # -3 dB（功率）
    # 从 0deg 向两侧连续扩展
    i0 = int(np.argmin(abs(ph)))
    lo = i0
    while lo > 0 and half[lo-1]:
        lo -= 1
    hi = i0
    while hi < len(ph)-1 and half[hi+1]:
        hi += 1
    w3 = np.rad2deg(ph[hi] - ph[lo])
    r90 = resp[int(np.argmin(abs(ph - np.pi/2)))]
    r180 = resp[int(np.argmin(abs(abs(ph) - np.pi)))]
    print(f'{f0:5d}  {w3:8.1f}  {r90:6.3f}  {r180:6.3f}')
