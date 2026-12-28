# T41 R11 Cycles 首轮全站灯光与渲染

日期：2026-12-28

- 输入：T41_white_terminal_pbr_r10.blend
- 输出：T41_white_terminal_cycles_r11.blend
- 输出SHA-256：69e98d53953f78ec50454ef718875c75939fc3e3659c2b16307840eff618b061
- 输出大小：6,982,242 bytes
- 场景：1,586 objects；机器人集合144 objects / 138 Mesh；新增独立渲染Rig 10 objects。
- 渲染器：Cycles；NVIDIA GeForce 940MX / CUDA；OptiX因驱动过旧不可用；OpenImageDenoise降噪。
- 保存默认参数：128 samples；首轮测试视图24–32 samples。

## 首轮视图

| 视图 | 分辨率 | Samples | 文件 |
|---|---:|---:|---|
| 全站总览 | 1600×900 | 24 | 01_station_overview.png |
| 目标车道交互 | 1400×1050 | 32 | 02_target_lane_interaction.png |
| 机器人正面 | 1100×1500 | 32 | 03_robot_front_hero.png |
| 服务侧 | 1000×1400 | 32 | 04_service_side_detail.png |
| 标识侧 | 1000×1400 | 32 | 05_marking_side_detail.png |

## 首轮检查结论

- 已建立自然日光、四组面积补光、全站相机及目标车道/机器人多视角相机。
- 首轮全站和目标车道曝光偏高，需要降低光能和曝光。
- 服务侧细节相机受收费亭/周边场景遮挡，输出画面接近黑屏；需要改为独立产品近景背景。
- 该版本保留为首轮灯光检查节点，不覆盖R10。
