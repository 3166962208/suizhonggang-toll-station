# T41 白色机器人 P00-P02 预检与依赖审计

- 日期：2026-12-29
- 状态：**P00/P01/P02 完成；未修改 R18 源模型**
- 用户已批准继续执行机器人单体任务。

## P00：源文件与运行环境

| 项目 | 实际核验结果 |
|---|---|
| R18 源模型 | D:/software/blender/projects/models/T41_white_terminal_detail_r18.blend |
| 文件大小 | 6,997,616 bytes |
| SHA-256 | e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d |
| GitHub 状态记录 | 大小与 SHA-256 均一致 |
| Blender | 5.3.1，D:/software/blender/blender.exe |
| 已有机器人 GLB | D:/software/blender/projects/exports/T41_white_terminal_robot_r18.glb |
| GLB 大小 | 5,584,592 bytes |
| GLB SHA-256 | e5aaf8bbe8e31998e4b3ba14b3938af7b4aea44b3013ca203bed2d32e07c3e25 |
| R18 场景对象 | 1,592 objects / 928 meshes / 372 materials / 27 images |
| R18 render rig | 11 objects（展示相机/灯光），不属于机器人资产 |

Cycles 设备枚举发现 NVIDIA GeForce 940MX CUDA 设备；OptiX 初始化因驱动版本较旧失败。设备类型当前未被 Blender 默认选中，正式渲染前需显式选择 CUDA 并做短时验证；不能宣称 GPU 渲染已通过。

## P01：用户原始照片清单

当前本地来源目录与 user_photos_manifest.csv 均记录 20 张原始照片：

| 照片 | 视角/用途 | 当前覆盖 |
|---|---|---|
| 10_white_terminal_front.jpg | 正面双工位、双屏、卡口/ETC/二维码/按钮、品牌标识 | 有 |
| 11_white_terminal_rear.webp | 背面上下检修门、门缝、把手、铰链 | 有 |
| 12_white_terminal_side_door.webp | 服务侧黑色检修门、门框、蓝色竖向灯带、底座 | 有 |
| 13_white_terminal_side_marking.jpg | 标识侧格栅、竖排“自助缴费”、方向箭头、红色反光条、底部线缆 | 有 |

- 白色机器人可直接作为几何依据的照片：4 张。
- 其余 16 张属于收费站/车道环境或橙色 ATS 终端；不拿橙色 ATS 外观冒充白色机型结构。
- 用户此前提到 21 张；第 21 张未出现在当前本地来源目录或 CSV manifest。标记为“未找到”，不推断内容，也不阻塞现有 4 个方向的机器人建模。
- 11/12 两张 WebP 已通过 Blender 5.3.1 解码并生成临时预览图，原始照片未修改。

## P02：机器人集合与依赖审计

源集合：T41_WHITE_TERMINAL

| 审计项 | 结果 |
|---|---:|
| 对象总数 | 149 |
| Mesh | 142 |
| Font 对象 | 6 |
| Curve（电源线环） | 1 |
| 使用材质 | 36 |
| 被材质节点引用的图像 | 14，均 packed |
| 使用字体 | SimHei Regular，packed |
| 外部 library | 0 |
| 共享 Mesh datablock（机器人与集合外对象共用） | 0 |
| Collection/Object instances | 0 |
| 指向集合外对象的约束目标 | 0 |
| 指向集合外对象的 Modifier 对象目标 | 0 |
| 隐藏或不可见对象 | 0 |

### 必须处理的父级依赖

- 29 个机器人对象的 parent 为全站级 Empty "world"。
- "world" 的位置/旋转为零、缩放为 1；它共有 1,457 个子对象，其中 29 个属于机器人，另有 1,428 个属于全站其他内容。
- 因此 P03 不能把原 "world" Empty 一并提取，否则会把站点层级关系带入单体文件。
- P03 将创建独立根对象 T41_WHITE_01_ROOT，将 149 个机器人对象重新挂接到该根对象，并在变更父级前保存/恢复每个对象的 matrix_world；以独立机器人局部坐标归零，不改变零件之间的相对位置。

### 当前模型几何包围盒

R18 机器人集合按世界坐标计算：

- X：0.906 m
- Y：0.992 m
- Z：2.335 m

这是当前模型的几何包围盒估算，不是实物测量；缺少厂家尺寸图或现场测量，不能标注为物理 1:1。

## P00-P02 结论

源模型哈希一致、Blender 环境可用、机器人集合及贴图/字体依赖完整，具备建立独立机器人 Blend 的条件。照片资料有 20/21 张差异，但现有 4 张白色机器人照片已覆盖正面、背面、服务侧和标识侧，可继续提取与建模。

**下一任务：P03 从 R18 提取单台机器人，另存为 models/T41_white_terminal_standalone_r01.blend。原 R18 和已有 GLB 均保持只读。**