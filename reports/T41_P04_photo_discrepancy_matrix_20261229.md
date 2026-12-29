# T41 P04 照片—模型差异矩阵

- 日期：2026-12-29
- 状态：**P04 差异矩阵完成；R01 未修改；用户验收未通过/未进行**
- 当前模型：`D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend`
- 模型大小：5,367,723 bytes
- 模型 SHA-256：`2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076`
- 本轮目标：只读对照用户原始照片10–13与六视角 Cycles 渲染，定位可由照片证明的结构差异；不在矩阵完成前修改几何。

## 1. 执行与基线核验

- Blender 5.3.1；R01 输入 SHA-256 与项目状态记录一致。
- P04 六视角图均为 768×1024、Cycles GPU/CUDA、16 samples；原六个渲染 Job 均退出码 0。
- 本轮最终只读对象清点 Job：`725ceb67af1b`，退出码 0。
- 清点脚本：`scripts/T41_P04_robot_object_inventory_r01.py`，最终提交 `db398ff67fca5a633a60b4281b8f38f289e5f125`，本地 SHA-256 `4a1992b05235816cf9424b69ee7ab0984fbbf16c3d70fbc0b7fbe9d93efcfb83`。
- 机器报告：`D:/software/blender/projects/reports/T41_P04_robot_object_inventory_r01.json`，113,268 bytes，SHA-256 `ab910c6dc9931e40b90fedabc5de02752c71c027b7bfa1407827c33a927100c8`。
- 独立机器人集合包含 150 个对象（含 1 个根 Empty），其中 149 个设备部件：142 Mesh、6 Font、1 Curve；36 种材质。没有保存或修改 Blend。

## 2. 照片与渲染证据

### 用户原始机器人照片

| 照片 | 本地文件 | 大小 | SHA-256 |
|---|---|---:|---|
| 10 正面 | `source/user_photos/02_白色自助缴费终端/10_white_terminal_front.jpg` | 219,637 B | `045796cdfc2ff6993dd4298dac3a0c2352a65f1cc09536623ed7b98586b4f6c0` |
| 11 背面 | `source/user_photos/02_白色自助缴费终端/11_white_terminal_rear.webp` | 173,692 B | `bccbec952bc2b83712e005a0c3a8a68cf5d5f37d81263c34046942a9dcaf196` |
| 12 服务侧 | `source/user_photos/02_白色自助缴费终端/12_white_terminal_side_door.webp` | 162,676 B | `e95b999c00c6008ca1d4d5ddf48e854e482f6e81c931520ad6fa5b48e60754c9` |
| 13 标识侧 | `source/user_photos/02_白色自助缴费终端/13_white_terminal_side_marking.jpg` | 311,484 B | `7e5996a8d7675a051e6b4ed131d405366a02e88d5c8ee25ceec6c9d8c54bd5bc` |

### 六视角渲染

| 视角 | 本地文件 | 大小 | SHA-256 | Job |
|---|---|---:|---|---|
| 正面 | `renders/T41_robot_only/front_r01.png` | 863,741 B | `f0396c73b446e1bb526e30503fbc5e9f23d7737e2114ab2d1d059c193300a4f2` | `ce6f4c4e1524` |
| 背面 | `renders/T41_robot_only/rear_r01.png` | 803,600 B | `7059fc27bf1ca8e0f3f2e08cabaf9a3a8775f8277a7eb1b50f49168f8c5603c3` | `d9d3ebab3899` |
| 服务侧 | `renders/T41_robot_only/service_r01.png` | 755,207 B | `0c39abc934a619f54a90c8868b236ee2ea14563de8d33258fba0ff4e7786139e` | `0106b4de4a33` |
| 标识侧 | `renders/T41_robot_only/marking_r01.png` | 839,973 B | `865d47b42689c42633336d14024028e22939928e45cb2cbed2bf20a286cdfa6c` | `0cb5da216467` |
| 三分之四 | `renders/T41_robot_only/three_quarter_r01.png` | 907,149 B | `5103e10a174340cfd48f654725a156dc3a64938cba071387f05c768fa45760c6` | `ea02c1572b67` |
| 顶部 | `renders/T41_robot_only/top_r01.png` | 695,091 B | `3ed9780e1a19626c96ae4833c90fc16233964a3f2aa17dffa6c8c791df8ad39c` | `596d5096277c` |

照片11/12为原始 WebP；对照时通过本地解码预览，没有用网络图片替代。

## 3. 当前几何尺寸边界

- 主机箱对象 `T41_WHITE_01_cabinet_shell`：约 0.900 × 0.720 × 2.080 m。
- 机器人最高点由红色警示灯 `T41_R4_round_red_beacon` 延伸至约 Z=2.335 m。
- 设备集合整体包围盒约 1.009 × 1.267 × 2.342 m；该范围包含底部电缆环、警示灯和外伸部件，不等同于机箱尺寸。
- 上述均为当前模型几何估算，不是厂家尺寸或现场实测。**物理 1:1 尚未验收。**

## 4. 照片—模型差异矩阵

| 视角/证据 | 对应模型对象 | 对照结论 | 类型/优先级 | 后续处理 |
|---|---|---|---|---|
| 照片10 正面 ↔ `front_r01.png` | `T41_R5_front_fascia`、`T41_R5_front_fascia_trim`、`T41_R7_upper_screen_*`、`T41_R7_lower_screen_*`、`T41_R4_upper/lower_etc_*`、`T41_R4_camera_lens_*`、`T41_R16_front_speaker_grille_*`、`T41_WHITE_01_front_brand_*` | 双屏、上下交互区、ETC/读卡、二维码、摄像头、扬声器孔阵列和品牌标识均有对应结构，整体布局大体吻合。当前分辨率下未发现可明确证明的几何缺件。屏幕内容、微小印字和 QR 纹理清晰度不能由本轮缩略对照判定。 | 几何：暂不修改；纹理/细节：待近景核验 | 后续正面功能区近景再检查，不为增加细节而重建已存在结构。 |
| 照片11 背面 ↔ `rear_r01.png` | `T41_R5_rear_frame`、`T41_R5_rear_upper_door`、`T41_R5_rear_lower_door`、对应 gap/handle/hinge/hinge_pin/lock_plate、`T41_R8_hardware_fasteners` | 上下两块检修门、门缝、把手及铰链布局均有对应对象；照片与渲染的总体分割关系相符。当前未发现有照片证据支持的新增部件。门板比例和小五金的精确尺寸仍需高分辨率局部核对。 | 几何：无已确认缺口 | 暂不修改；不凭空增加锁具、螺钉或内部结构。 |
| 照片12 服务侧 ↔ `service_r01.png` | `T41_R5_service_dark_door`、`T41_R5_service_door_frame`、`T41_R5_service_central_seam`、`T41_R5_service_handle`、左右六个 fitting、`T41_R5_service_blue_strip` | 单扇深色检修门、门框、把手、边缘连接件和蓝色竖向灯带均有对应结构；几何长度/布局没有明显缺失。渲染中门板比照片偏灰，蓝色灯带亮度和饱和度不足，属于材质/发光表现，不是本轮确认的几何问题。 | 外观：PBR 待调整；几何：暂不修改 | 后续 P11 校准深色门板、蓝色 LED 发光强度；本轮不改门体几何。 |
| 照片13 标识侧 ↔ `marking_r01.png` | `T41_R5_marking_grille_dark`、`T41_R7_marking_grille_fine_mesh`、`T41_R5_marking_module_surround`、`T41_R5_marking_lower_inset`、`T41_WHITE_01_side_marking_text`、`T41_R5_marking_arrow`、`T41_R5_marking_red_reflector`、`T41_R18_power_cable_loop` | 格栅、下方传感器窗、竖排“自助缴费”文字、方向箭头和底部电缆均有对应对象，整体位置大体吻合。**唯一明确的几何差异是红色反光条长度不足**：当前对象 `T41_R5_marking_red_reflector` 尺寸约 0.036 × 0.008 × 0.273 m，世界 Z 范围约 0.5685–0.8415 m；照片中反光条约占设备可见高度的四分之一，当前模型约占 12%。照片比例估算建议将长度调整到约 0.50–0.60 m，中心高度仍保持约 0.7 m，并保留当前横向位置。渲染中的反光条颜色也比照片偏淡，属于后续材质校准。 | **几何：明确缺口，P1**；颜色：PBR 待调整 | R02 只复制 R01 并调整这一根反光条的 Z 向长度/必要的垂直范围；不改其他对象。之后单独渲染标识侧近景复核。 |
| 顶部 ↔ `top_r01.png` | `T41_WHITE_01_top_white_cap`、`T41_WHITE_01_beacon_base`、`T41_R4_round_red_beacon` | 顶盖与警示灯可见，但当前四张原始机器人照片没有可用于核对顶部的清晰正上方证据。 | 证据不足 | 不新增或修改顶部结构。 |
| 底部/线缆 | `T41_R18_power_cable_loop`、`T41_R18_power_cable_grommet_01/02` | 照片13可见底部电源线环；R01 已有电缆环和两个护线套。本轮另补充生成底视角检查图，确认现有电缆环从底部引出并形成回环；但没有设备底面实拍照片，不能据此验收底面安装细节。 | 证据不足；现有可见线缆结构已建 | 不新增照片无法证明的脚轮、支脚、锚固件或其他底部结构。底视角仅作现有线缆的辅助核验。 |

## 5. P04 结论与唯一下一步

1. P04 的照片—模型差异矩阵已完成；六视角渲染、原始照片哈希和模型对象清点均有记录。
2. 本轮没有修改或保存 R01；最终复核 SHA-256 仍为 `2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076`。
3. 目前只有一个有明确照片证据的几何整改项：标识侧红色反光条过短。服务侧深色门板、蓝色灯带及标识侧红色反光条颜色偏差留待 P11 材质阶段。
4. **唯一下一任务：建立 R02 独立副本，只调整 `T41_R5_marking_red_reflector` 的长度/垂直范围；保留 R01，不修改其他几何或材质。** 建模完成后将标识侧近景渲染作为独立 Job 执行。
5. 本报告不代表机器人本体用户验收通过，也不代表绝对物理尺寸 1:1 已实测通过。


## 6. P04 补充底视角检查（2026-12-29）

- 原照片—模型差异矩阵在本次补充检查前已经完成；本次没有重做或改变原矩阵结论。
- 为辅助确认照片13可见的底部电源线，额外执行脚本 `scripts/T41_P04_robot_only_bottom_render.py`，GitHub commit `f747092e6ffb1a8d7e4bf2b54ae0c5e9deb282f9`，本地脚本 SHA-256 `a3d8e57105690acb8b5d0b4442dbd1d0d783853ff5ba18df62df0a1ff56845fa`。
- Blender Job `57a5ecc1a6f0`，退出码 0；Cycles GPU/CUDA，NVIDIA GeForce 940MX，768×1024、16 samples，渲染耗时 14.93 秒。
- 输出：`D:/software/blender/projects/renders/T41_robot_only/bottom_audit_r01.png`，740,285 bytes，SHA-256 `86d0866d1e5af2cad53df3085286777094340263ed060c158c10d0adf9fa53a8`。无地面遮挡，未保存或修改 Blend。
- 观察结果：现有电缆环的底部引出及回环形态可见；这只是模型自检，没有底面实拍照片作为尺寸/构造依据，不能据此宣称底面 1:1，也不据此新增脚轮、支脚或锚固件。
- R18 与 R01 的 SHA-256 均保持不变；P04 唯一确认的几何差异仍为 `T41_R5_marking_red_reflector` 过短。唯一下一任务仍为 R02，只修改该反光条。
- 结构化报告：`reports/T41_P04_bottom_audit_r01.json`。


## 7. 当前交接状态（2026-12-29）

P04 已完成。随后项目状态已记录 R02 从 R01 独立生成，路径为 `D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend`，5,367,733 bytes，SHA-256 `7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。Workstation 元数据检查确认文件存在且大小/哈希匹配，但尚未独立重开 Blender 验证。

**当前唯一下一任务：独立重开现有 R02 并验证对象数量、目标反光条尺寸/中心位置、非目标对象相对 R01 未变化及 R01 哈希不变。不得重建 R02，也不要在该验证 Job 中渲染。**
