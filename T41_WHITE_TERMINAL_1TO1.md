# T41 白色自助缴费机器人 1:1 还原

> 当前有效范围（2026-12-29 最新确认）：**只做一台白色自助缴费机器人本体，持续完善直到用户认可。** 不以单车道为目标，不制作车辆、收费亭、道路、雨棚或整站场景。先核对照片和几何，再完成材质与独立展示。物理尺寸没有厂家图纸/现场实测时不得宣称 1:1 实测通过。
>
> 本文后续旧的车道位置、驾驶员窗口和全站集成记录保留作历史参考；如与本段当前范围冲突，以本段为准。

## 1. 当前工作对象与场景范围

- **当前交付物只有一台白色自助缴费机器人本体。**
- 不把车道、收费亭、收费岛、道路、雨棚、车辆或其他站点设备纳入当前建模与验收。
- 从 R18 全站 Blend 中安全提取机器人集合及必要依赖，另存为独立 robot-only Blend；原始全站文件只读保留。
- 允许设置中性摄影棚背景、相机和灯光用于展示，但这些辅助对象不得混入机器人资产几何或 GLB 设备部件。
- 橙色 ATS 和其他设备不属于本阶段范围。

## 2. 白色机器人外观基准

- 以项目中用户提供的真实机器人照片为唯一外观与配色依据。
- 不自行设计、不改色、不擅自增加照片中没有的灯带、装饰或功能结构。
- 保留照片中的白色机箱、深灰/银灰操作面板、屏幕颜色、扫描/读卡区域、标识和 logo 的原有关系。
- 所有结构按实物照片逐项核对；照片没有展示的部位不得凭空编造，需标记为待确认。
- 不使用网络图片、AI 生成图片或其他设备照片替代用户提供的原始参考。

## 3. 单体模型朝向与坐标

- 当前阶段不验收机器人在车道中的安装位置、与车辆的距离或驾驶员窗口交互。
- 独立模型应明确标记正面、背面、服务侧和标识侧；朝向以用户提供的机器人照片为准。
- 提取为独立文件时优先保留现有模型的几何相对关系，不因旧车道坐标要求而随意旋转或缩放。
- 如需重置原点或标准化导出轴向，必须单独记录变换并验证模型外观不变。

## 4. 第一阶段：先完成几何和结构还原

当前尚未达到实物 1:1 还原，禁止把现有基础模型描述为精修完成。先按照片逐项检查、补齐：

1. 机箱整体长宽高比例、外壳轮廓、顶部与底座结构。
2. 正面外壳与操作面板的分层、凹槽、边框、圆角、倒角及面板厚度。
3. 上下屏幕的尺寸、位置、边框、玻璃面和安装凹位。
4. 投卡口/读卡口、卡槽、读卡模块及其周围结构。
5. 二维码扫描区域、扫描窗口、相机/识别模块及周围边框。
6. 按钮、指示灯、摄像头、扬声器孔、散热孔等照片中可见的细节。
7. 机箱侧面、背面、检修门、门缝、把手、锁具、螺钉、接缝和底座。
8. 照片中可辨识的文字、logo、标识及其准确位置、比例和颜色。

要求：
- 不用简单方块代替有明确形状的功能组件。
- 不为追求对象数量而拆分无意义几何；结构清楚、可编辑、便于后续维护即可。
- 对尺寸、形状和细节逐项对照照片，不跳过难点。
- **几何结构未通过用户检查前，不开始最终材质、滤镜、灯光和渲染优化。**

### 尺寸与“1:1”验收边界

照片可用于确定外观比例和细节，但不能自动提供真实物理尺寸。若项目资料中没有明确长宽高或可作为比例尺的已知尺寸：
- 先完成照片比例下的高保真结构还原；
- 把缺少实测依据的绝对尺寸标为“待测/暂定”；
- 不得把未经尺寸核实的模型宣称为物理尺寸 1:1 已验收。

## 5. 第二阶段：外观材质与整体视觉

只有第一阶段几何结构通过检查后才开展：
- 按实物照片还原白色机箱、灰色面板、屏幕玻璃、金属件和塑料件的材质分区；
- 调整材质粗糙度、反射、透明度和屏幕表现；
- 优化整体环境光、主光源、阴影、曝光、色彩管理和后期调色；
- 保持设备原始颜色，不用滤镜把设备调成偏蓝、偏黄或灰暗色。

渲染效果不能掩盖几何缺陷，也不能代替 1:1 结构验收。

## 6. 验收标准

### 几何阶段
- 整体轮廓和各部件比例与实物照片一致；
- 正面所有可见功能组件完整，位置、大小和间距合理；
- 侧面、背面及底座按已有参考还原；
- 没有明显缺失、错位、穿插或用简单几何敷衍的部位；
- 设备颜色分区忠实于原始照片；
- 绝对尺寸有依据，或明确标注尚待实测。

### 独立资产交付阶段
- 工作 Blend 中只有一台机器人资产及必要依赖；
- 相机、灯光和中性展示地面与机器人资产分组管理；
- GLB 只导出机器人，不带入车道、车辆、收费亭、道路、雨棚、摄影棚地面、相机或灯光；
- 正面、背面、左右侧、顶部和底部均可独立检查。

## 7. 执行顺序与文件保护

1. T40 原始来源是 `D:/software/blender/projects/T40_delivery.zip` 中的 `T40/suizhong_port_T40.glb`；交付包没有原生 `.blend`。
2. 已将完整交付包解压到 `D:/software/blender/projects/_T40_source/T40/`，并用 Blender 5.3.1 导入 GLB，生成可编辑派生基线 `T40_imported_base.blend`。它不是原生建模源文件。
3. 派生基线 SHA-256：`21d84bda80f86497a2caa4925a0c22b9db33b7c28377ece5762d8bce16a3aabd`。原始 GLB、ZIP、T38 基线均保持不变。
4. 每次修改必须从独立工作副本开始，输出新版本，不覆盖 T40 派生基线。
5. Blender 脚本先提交 GitHub，再从对应 commit 下载到本地执行；不建立本地 Git 工作副本，不把本地 Blend、用户原始照片或私人素材上传公开仓库。
6. 每批完成后验证模型可重新打开、非目标对象未改变、源基线哈希不变，并保留真实渲染和校验值。
7. 几何结构未通过用户检查前，不进入最终材质、灯光、滤镜和渲染优化。

## 8. T41 R1 执行结果（2026-12-28）

状态：尚未通过 1:1 验收。

- 已提交可复现脚本：`scripts/T41_white_terminal_geometry_r1.py`，commit `aed1922ede1b109f0139d4f91851a8fafcd543db`。
- 新建完整场景工作副本：`D:/software/blender/projects/models/T41_white_terminal_geometry_r1.blend`。
- 输出 SHA-256：`23d25900683756eafacd559981b01d8b4bf418a8571007e43dcaf4bfbda201a9`；文件大小 2,177,578 bytes。
- 场景重新打开验证通过：1,981 个对象、1,335 个 Mesh、403 个材质；白色机器人集中在 `T41_WHITE_TERMINAL` 集合，共 87 个 Mesh。
- 本批只调整白色机器人的整体朝向：绕 Z 轴旋转 +90°，使正面法线由世界 -Y 改为 +X；其他场景对象变换未改变。
- T40 派生基线执行前后 SHA-256 一致；未修改原始 T40 GLB、ZIP 或 T38 基线。
- 当前整机外轮廓包围尺寸（含外伸把手、灯、面板等）约 0.992 × 1.0295 × 2.38 m；机箱壳体原模型尺寸约 0.90 × 0.72 × 2.08 m（旋转后 X/Y 轴互换）。这些仍是照片比例估算，不是实测尺寸。
- 本批只纠正朝向，没有补齐全部细节；不能称为 1:1 完成或精修完成。

### 目标车道选择（用户已授权助手自行决定）

- 机器人当前位于 `island_04`，相邻车道推断为 `island_04` 与 `island_05` 之间，车道中心 X≈-2.525 m。
- 车辆行驶方向暂按 +Y 推断（依据场景车辆的车头灯/尾灯位置）；若车辆沿 +Y 行驶，司机左侧为 -X，机器人位于该车道左侧。
- 机器人正面现朝 +X，面向相邻车道；按 1.86 m 车辆宽度估算，机器人最外侧操作面至司机窗口约 1.046 m。此距离不是实测，必须结合目标车道和实际停车位置复核。
- 用户已明确表示车道由助手自行选择，不需要再次确认。本项目选用当前机器人所在位置对应的 island_04 与 island_05 之间车道，避免为换车道而重复搬移设备。
- 当前选择仍基于场景坐标推断，不代表已完成车辆窗口高度、停车位置和交互距离验收。

### R1 渲染

输出目录：`D:/software/blender/projects/renders/T41_r1/`

- `01_front_driver_side.png`
- `02_back.png`
- `03_approach_side_marking.png`
- `04_service_side.png`
- `05_driver_eye_alignment.png`
- `T41_geometry_r1_audit.json`

## 9. T41 R2 执行结果（2026-12-28）

状态：照片驱动的几何修正已完成一批；整体 1:1 仍未验收。

- 已提交可复现脚本：`scripts/T41_white_terminal_geometry_r2.py`，commit `b71d6bc3c9657790817a8efcb6895b442b4c8712`。
- 从 R1 独立派生完整场景工作副本：`D:/software/blender/projects/models/T41_white_terminal_geometry_r2.blend`。
- 输出 SHA-256：`6c0d15d4844af9a8f20a7f3d6b8ae78e3cf33e18c9910b5a34a155804ad392fb`；文件大小 2,189,082 bytes。
- Blender 5.3.1 重新打开验证通过：场景 1,994 objects、1,348 Mesh；目标机器人 100 Mesh；临时渲染集合和临时 World 均已清理。
- 服务侧按照片 `12_white_terminal_side_door.webp` 修正：删除错误的白色双开门和外露铰链，改为单扇深色嵌入式检修门、白色外框、紧凑拉手及四颗小紧固件；保留原照片可见的蓝色竖向灯条。
- 正面按照片 `10_white_terminal_front.jpg` 修正：投卡口黄色边框、黑色卡槽；上下屏幕和两组操作面板各补四颗角部紧固件。
- 侧面“自助缴费”标识板调整为深石墨色，更接近实物照片。
- 当前机器人 Mesh 从 87 增至 100；本批只修改目标设备。非目标对象变换未改变；R1 输入文件 SHA-256 前后不变；T40 派生基线仍保留。
- R2 渲染目录：`D:/software/blender/projects/renders/T41_r2/`，包括正面、服务侧门、侧面标识、背面和正面近景五张图，以及 `T41_geometry_r2_audit.json`。
- 当前车道已由助手自行选定：沿用现有机器人所在的 island_04 与 island_05 之间车道；用户无需再确认或挑选。

### R2 当前未完成项

- 正面右侧品牌图形和“辽宁交投”字样仍需与照片精确核对；现有图形仍偏简化。
- 右侧散热孔目前仍为简单横向槽，实物照片显示为重复的斜向箭头/人字形通风孔，需要按照片重建。
- 屏幕 UI、功能标签、二维码区域、摄像头和顶部警示灯还需逐项核对尺寸、位置及凹凸层次。
- 缺少厂家尺寸图/现场实测，不能宣称绝对物理尺寸 1:1 已验收。

## 10. T41 R3 执行结果（2026-12-28）

状态：正面品牌和散热孔完成一批照片驱动修正；整体 1:1 仍未验收。

- 已提交可复现脚本：`scripts/T41_white_terminal_geometry_r3.py`，commit `c3ddd671d391af149759cc7f53b59fee3edc6866`。
- 从 R2 独立派生完整场景工作副本：`D:/software/blender/projects/models/T41_white_terminal_geometry_r3.blend`。
- 输出 SHA-256：`c7e6c90bdaa70d59e8babe3c946db87bc408e10cc650649a4a6645bb9422b8b6`；文件大小 2,217,843 bytes。
- Blender 5.3.1 重新打开验证通过：场景 1,992 objects、1,346 Mesh、405 materials；目标机器人 98 Mesh；品牌图片已打包进 Blend，临时渲染集合已清理。
- 正面两组原有横向散热槽已替换为照片中的斜向箭头/人字形通风孔：每组 6 列 × 3 行，共 18 个；两组共 36 个 chevron、72 根斜向槽条。
- 原来两个矩形 logo 和单独文字平面已移除，改用用户正面实物照片 `10_white_terminal_front.jpg` 中裁切出的蓝/青色 logo 与“辽宁交投”字样作为透明贴图；贴图已嵌入 Blend。源照片 SHA-256：`045796cdfc2ff6993dd4298dac3a0c2352a65f1cc09536623ed7b98586b4f6c0`，未上传公开仓库。
- 非目标对象变换未改变；R2 输入文件 SHA-256 前后不变；T40 派生基线未覆盖。
- R3 渲染目录：`D:/software/blender/projects/renders/T41_r3/`，包括正面、服务侧门、侧面标识、背面、正面近景，以及品牌贴图检查 PNG 和 `T41_geometry_r3_audit.json`。
- 当前车道仍沿用助手自行选定的 island_04 与 island_05 之间车道；不需要用户再次选车道。

### R3 后仍未完成

- 上下操作区的屏幕玻璃、面板凹位、ETC 读卡模块、二维码扫描窗、求助按钮及标签仍需逐项与照片核对。
- 顶部摄像头、红色警示灯、底座包边及后部检修门五金仍需进一步核对。
- 绝对尺寸仍缺厂家尺寸图或现场测量，不得宣称物理尺寸 1:1 已验收。

## 11. T41 R4 执行结果（2026-12-28）

状态：正面功能区完成一轮照片驱动几何重建；整体 1:1 仍未验收。

- 已提交可复现脚本：`scripts/T41_white_terminal_geometry_r4.py`，commit `dd1fb7f6081f17474ef9da828f758826bd5bd0a8`。
- 从 R3 独立派生完整场景工作副本：`D:/software/blender/projects/models/T41_white_terminal_geometry_r4.blend`。
- 输出 SHA-256：`10a95f01667ecf983cf038d52f20275e7e6fe455a47c2e1b0523c80553a92e34`；文件大小 7,296,049 bytes。
- Blender 5.3.1 重新打开验证通过：场景 2,024 objects、1,372 Mesh、404 materials；目标机器人 124 Mesh；6 个中文标签对象；中文字体文件已打包；临时渲染集合不存在。
- 正面主面板扩至 0.66m，右侧白色立柱收窄至 0.24m，重新匹配照片中的主面板/白色侧柱比例。
- 上下屏幕按照片位置调整，增加银灰外圈、圆角深色屏幕边框、内嵌玻璃和“临时车牌”黑色胶囊标签；标签中的三道上箭头也按照片建模。
- 上下两组操作区重新组织为浅银灰外框、深灰底板、左侧投卡区/黄色卡口、中间窄型竖向 ETC 读卡模块、右侧二维码模块；补充圆形感应区、读卡器小显示屏、二维码边框、圆形指示按钮和“投卡”竖向标签。
- 摄像头外壳缩小并改为同心圆镜头结构；顶部红色警示灯改为圆柱形；机箱主面板、顶盖和底座增加小倒角。
- R4 目标机器人 Mesh 从 98 增至 124；非目标对象变换未改变；R3 输入文件哈希前后不变；T40 派生基线未覆盖。
- R4 渲染目录：`D:/software/blender/projects/renders/T41_r4/`，包含正面整体、正面功能区近景、右侧白色立柱三张检查图及 `T41_geometry_r4_audit.json`。
- 当前车道继续沿用助手自行选定的 island_04 与 island_05 之间车道；没有复制机器人到其他车道。

### R4 后仍未完成

- 需要继续核对后部上下检修门的凹槽、门缝、铰链、锁具和紧固件。
- 服务侧单扇检修门的边框、拉手、蓝色灯条比例，以及另一侧标识/箭头仍需逐项核对。
- 底座包边、安装脚、顶部盖板/警示灯安装结构及整机外轮廓还需照片复核。
- 正面操作区虽已重建，但仍需对照照片检查卡槽、ETC 读卡器、二维码和屏幕的细节比例；本轮不是用户验收。
- 绝对尺寸仍缺厂家尺寸图或现场测量，不得宣称物理尺寸 1:1 已验收。

## 12. 下一轮几何审查重点

只针对这一台白色机器人，不复制到其他车道：

1. 正面：R4 已重建上下屏幕边框/玻璃/标签及两组投卡、ETC、二维码功能区；R5 继续逐项对照照片复核尺寸、层次、标签和安装关系，不能因本轮已重建就跳过验收。
2. 背面：复核上下检修门分缝、把手、锁具、铰链、螺钉和门板凹槽。
3. 服务侧：已按照片改为单扇深色检修门；继续核对门板边框、拉手和蓝色灯条比例。另一侧复核“自助缴费”标识和方向箭头。
4. 底座与顶部：复核底座包边、安装脚/紧固件、顶部盖板、圆柱警示灯及整机外轮廓。
5. 对所有没有照片依据的结构标记为待确认，不凭空添加。

已目视核对原始正面照片 `10_white_terminal_front.jpg`、背面照片 `11_white_terminal_rear.webp`、服务侧门照片 `12_white_terminal_side_door.webp` 和侧面标识照片 `13_white_terminal_side_marking.jpg`。正面品牌字样可辨认为“辽宁交投”。当前源照片包共 20 张，用户此前提及 21 张，仍需查找缺少的 1 张。

目标车道已由用户授权助手自行选择，当前沿用机器人原位置对应的 island_04 与 island_05 之间车道；后续不再向用户询问选择哪条车道。

## T41 R5 几何修正（2026-12-28）

- 当前候选模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r5.blend`，7,330,638 bytes，SHA-256 `1b918522002f1abf4b17342d5597d22958789a5543863830b4b3ba2d0206fce9`。
- 脚本 `scripts/T41_white_terminal_geometry_r5.py`，commit `e1c554255e6816dd15aeb449bba37a27b6801560`。首次本地 Job `ac994d4e0d57` 已保存模型，但渲染集合成员检查报错；修正脚本后使用 review-only 重新打开同一模型并生成五张检查图（Job `070542896495`，退出码0）；独立重开检查 Job `211acb730ce2` 退出码0。
- 场景 2047 objects / 1395 Mesh，目标集合153 objects / 147 Mesh；R4输入哈希不变，非目标对象名称、变换、数据名称和隐藏渲染标记在保存前一致；未保存临时渲染集合。所有车道和大棚保持不变，本轮未复制机器人或清理非目标车道设备。
- 依据用户照片10–13：正面连续灰色面板与右上弧形边缘、内嵌屏幕与镂空框、投卡槽凹位、背部上下门比例与缝隙、侧面门框/蓝灯条/连接件、另一侧顶部格栅模块，纠正红色警示灯轴向（实测模型顶灯包围盒Z 2.505–2.665m）。WebP照片11/12经本地浏览器解码预览，不上传原始照片。
- 本地检查图及审计：`D:/software/blender/projects/renders/T41_r5/`（01_front、02_rear、03_service、04_marking、05_three_quarter PNG；T41_geometry_r5_audit.json）。Workbench几何检查图不代表贴图、材质和最终灯光效果。
- 仍未通过1:1验收：尺寸为照片比例估计，格栅数量暂定，内部机构未知；需复核正面纹理及设备交互位置、各视角形态与真实照片，且后续应清理非目标车道重复设备而保留全部车道/棚体。不能因批次完成宣称实物复刻完成。
- 用户已表示不再要求在聊天中展示中间图，后续不重复尝试无效图片展示；本地留存真实检查图。不将此视为用户验收通过。


## T41 R6 目标车道清理与驾驶员窗口对齐（2026-12-28）

- R6脚本：`scripts/T41_white_terminal_geometry_r6.py`，最新提交 `9e5d4069803e873c608331be476e152c94017720`。从R5独立派生，未覆盖R5；本地执行Job `f47532e52818` 退出码0，独立重开验证Job `8369cd7de414` 退出码0，最终诊断重渲染Job `4a539e4a66ab` 退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r6.blend`，6,997,001 bytes，SHA-256 `ddc77e2551a11018a3b8efbf76dea478540a94382bf81a1cbf54cfceeee42c26`。R5输入哈希保持不变。
- 设备盘点后清理非目标车道冗余设备：移除ATS 02–05（264对象）、栏杆机01–03及06–09（126对象）、护栏02–05（72对象），合计462对象。保留目标车道相关的ATS 01、栏杆机04/05、护栏01；白色机器人仍为153对象/147 Mesh。所有9座收费亭、全部车道、道路、收费岛和雨棚保持完整。
- 将`vehicle_01`移入目标车道并与机器人交互面校准，车头方向由头灯/尾灯坐标确认是+Y，驾驶员侧为-X。车辆模型平移约(-5.3925,+12.947,0)m；车窗中心与机器人正面中心纵向误差小于0.001m，车窗至机器人正面间距1.055m，下屏与车窗高度重叠0.254m，车辆完整落在3.86m目标车道范围内，距收费亭模型边界约1.323m。以上均为现有模型几何测量，不是现场实测。
- R6场景共1,585对象；除明确移除的设备组和移动的`vehicle_01`外，其余对象变换/数据/集合归属签名未改变。重新打开R6文件并完成诊断渲染，验证通过。
- 检查图：`D:/software/blender/projects/renders/T41_r6/`（`01_target_lane_interaction.png`、`02_driver_window_top_alignment.png`、`03_full_station_overview.png`及`T41_R6_audit.json`）。本地检查页：`D:/software/blender/projects/deliverables/T41_R6_review.html`。
- 当前仍未通过机器人实物1:1验收：绝对尺寸缺少厂家尺寸图/现场测量，部分格栅数量和内部结构仍待确认。R6未开始最终PBR材质、灯光或Cycles精修；下一步继续对照片10–13逐项补齐几何差异，不提前进入最终渲染。


## T41 R7 正面屏幕与标识侧格栅修正（2026-12-28）

- R7脚本：`scripts/T41_white_terminal_geometry_r7.py`，GitHub commit `fe707161f26d4f56751b524e5247fa35c44a76f9`。从R6独立派生；本地构建Job `ba9942a938be`退出码0，独立重新打开及复核渲染Job `4655fc9af7ab`退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r7.blend`，6,929,924 bytes，SHA-256 `c849c02f9a1e3355b2b6ba7213011c52b1aaf3126eb9462d1ba46573e463c690`。R6输入SHA保持不变。
- 根据用户照片10放大正面上下显示屏：玻璃面均调整为0.450m × 0.320m，重新调整UI网格以保持原图材质，几何断言确认UI位于玻璃范围内。
- 根据照片13，将标识侧原13条水平散热片替换为单一细网格Mesh（16条竖向、22条横向），保留原黑色背板、文字贴图、红色反光条和箭头；在下部浅色模块增加银灰边框及暗色感应窗。
- R7场景1,575 objects；机器人集合143 objects / 137 Mesh。除机器人集合外的对象名称、变换、数据名称、隐藏标记和集合归属签名保持不变。R6模型未被覆盖。
- 四视角纹理检查渲染：`D:/software/blender/projects/renders/T41_r7/`（01_front、02_rear、03_service、04_marking PNG及`T41_R7_audit.json`）；本地对照页：`D:/software/blender/projects/deliverables/T41_R7_review.html`。
- 本批仅为照片驱动的几何调整和Workbench纹理检查，不是最终PBR或Cycles渲染；机器人绝对尺寸仍未取得厂家图纸/现场实测，1:1验收未通过。


## T41 R8 背面与服务侧五金细节（2026-12-28）

- R8脚本：`scripts/T41_white_terminal_geometry_r8.py`，GitHub commit `f6dedc019b7b920cc8014e083bfa428a5f90e961`。从R7独立派生；本地构建Job `e6d73f5a6133`退出码0，独立重新打开及复核渲染Job `a5a490b4be95`退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r8.blend`，6,936,832 bytes，SHA-256 `1933ea72e0d74a51d4834bc1977258a1296f37256174584b3dd6091b7c173109`。R7输入SHA保持不变。
- 根据照片11/12，在背面四处铰链叶片增加8个紧固件，在上下门锁板增加4个紧固件，在服务侧拉手固定板增加2个紧固件；14个紧固件合并为单一Mesh，避免产生大量零散对象。
- 服务侧蓝色灯条保持原1.62m高度，宽度由0.017m调整为0.024m，保留原蓝色发光材质和位置方向。
- R8场景1,576 objects；机器人集合144 objects / 138 Mesh。除机器人集合外的场景对象签名保持不变，R7模型未被覆盖。
- 背面/服务侧检查渲染：`D:/software/blender/projects/renders/T41_r8/`（01_rear_hardware、02_service_hardware PNG及`T41_R8_audit.json`）；本地对照页：`D:/software/blender/projects/deliverables/T41_R8_review.html`。
- 本批为可见五金几何补充，不代表实物1:1验收；螺钉尺寸仍按照片比例估算，未开始最终PBR、灯光或Cycles精修。


## T41 R9 四视角几何总审查（2026-12-28）

- 审查脚本：`scripts/T41_white_terminal_geometry_r9_audit.py`，GitHub commit `169770b0c611306e189d560263fffcc5d1b3855d`；本地执行Job `c3cc983a7d79`退出码0。R9只读R8模型，未修改或另存模型。
- 审查基线：`models/T41_white_terminal_geometry_r8.blend`，SHA-256 `1933ea72e0d74a51d4834bc1977258a1296f37256174584b3dd6091b7c173109`；1,576 scene objects，机器人集合144 objects / 138 Mesh。
- 四视角对照照片10–13：正面屏幕/操作区、背面上下门/铰链、服务侧深色门/蓝色灯条/五金、标识侧散热网格/文字/反光条/箭头均已建立。审查结论为主要可见外部几何可以进入PBR材质阶段。
- 机器人模型外部包络（含顶部警示灯）约0.847 × 0.992 × 2.335m；柜体外壳0.720 × 0.900 × 2.080m。屏幕玻璃各0.450 × 0.320m；背面上/下门分别0.713 × 1.070m、0.713 × 0.696m；服务门0.530 × 1.781m；蓝色灯条0.024 × 1.620m。
- R6目标车道设备清理和车辆位置保持：车窗至机器人正面1.055m，纵向中心偏差小于0.001mm，车道宽3.860m，车辆在车道内，距收费亭模型边界1.323m；9座收费亭完整保留。
- 审计报告：`reports/T41_R9_geometry_audit.md`，commit `0446b9d91f5dde223a14aa126e4c6b9b7ec539f2`。本地JSON、Markdown及四视角检查图位于`renders/T41_r9/`和`deliverables/T41_R9_*`。
- 重要边界：主要可见外部几何可进入PBR阶段，但绝对尺寸无厂家图纸/现场测量，内部机构不可见，因此物理1:1验收仍未通过。R9未开始PBR或Cycles。


## T41 R10 白色机器人PBR材质阶段（2026-12-28）

- R10脚本：`scripts/T41_white_terminal_pbr_r10.py`，GitHub commit `6b4e52367d49bee4389c4ef714eeca58457dcd65`。从R8独立派生；本地构建Job `716eed1f00af`退出码0，独立重新打开及材质复核Job `ce4ddef0ec25`退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_pbr_r10.blend`，6,949,010 bytes，SHA-256 `aed927c9c5062a0ccddf0a82f0d2fa7ee57d7755107f9214585067ff6b98d04c`。R8输入哈希保持不变；场景1,576 objects，机器人集合144 objects / 138 Mesh，非目标对象和材质槽未改变。
- 机器人专属PBR材质：白色粉末喷涂金属、白色工程塑料、石墨面板、拉丝/阳极氧化铝、低粗糙度屏幕玻璃、发光屏幕UI、蓝色LED、红色半透明警示灯、独立红色反光条、橡胶底座。品牌/二维码/中文贴图保留原图像。
- 屏幕UI平面向玻璃后方移动8mm，确保玻璃反射层位于UI前方。白色喷涂金属增加极弱微表面纹理。
- CUDA测试成功：NVIDIA GeForce 940MX可用CUDA；OptiX因驱动过旧不可用。R10保存默认Cycles参数为GPU/CUDA、128 samples、OpenImageDenoise。两张材质测试图使用48 samples、900×1200，路径`D:/software/blender/projects/renders/T41_r10_material_test/`。
- 本地材质测试：`01_front_pbr_test.png`、`02_service_pbr_test.png`；审计记录`T41_R10_material_audit.json`。GitHub审计报告：`reports/T41_R10_pbr_material_audit.md`，commit `0e02f6a8321c9d9f2f71602b129b42470a2403bd`。
- R10是PBR材质节点检查，不是最终灯光/全站渲染。R11继续校准白色外壳曝光、红色警示灯饱和度、屏幕玻璃反射，并建立收费站Cycles灯光与最终相机。物理1:1仍未验收。


## T41 R11 Cycles首轮全站灯光（2026-12-28）

- R11脚本：`scripts/T41_white_terminal_cycles_r11.py`，commit `e1d915c4d99627ab19e5c4159193582eb2ae5f38`。从R10独立派生，模型`T41_white_terminal_cycles_r11.blend`，6,982,242 bytes，SHA-256 `69e98d53953f78ec50454ef718875c75939fc3e3659c2b16307840eff618b061`。
- 建立独立渲染Rig：1个Sun、4个Area软箱、5个相机；全站、目标车道、机器人正面、服务侧和标识侧五个Cycles视图。场景1,586 objects，机器人集合144 objects / 138 Mesh。
- 使用GeForce 940MX CUDA GPU和OpenImageDenoise；保存默认128 samples，首轮渲染24–32 samples。
- 首轮检查发现全站曝光偏高，服务侧细节相机被收费亭/周边场景遮挡，输出接近黑屏。保留R11为首轮灯光节点，不覆盖。

## T41 R12 Cycles灯光平衡与隔离细节（2026-12-28）

- R12脚本：`scripts/T41_white_terminal_cycles_r12.py`，commit `c4fd9c1e9eac7f98daa9eea7fb316be904ec3117`。从R11独立派生，输入哈希保持不变。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_cycles_r12.blend`，6,982,241 bytes，SHA-256 `185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0`。
- 灯光调整：Sun 1.35；Key 1600W；Fill 800W；Rim 1000W；Lane 600W；World strength 0.28；Exposure -0.55。
- 全站和目标车道视图保留完整站点；机器人正面、服务侧和标识侧采用隔离式产品近景，临时中性地面仅用于渲染，渲染后清理，不写入模型。
- R12五张Cycles检查图：`D:/software/blender/projects/renders/T41_r12_cycles/`；HTML：`D:/software/blender/projects/deliverables/T41_R12_cycles_review.html`。
- R12保存默认Cycles参数GPU/CUDA、128 samples、OpenImageDenoise；本批输出分辨率1280×720至1280×960，16–24 samples。R12已修正首轮过曝和服务侧遮挡。
- 物理1:1仍未验收；站点其他设备仍沿用原材质，机器人是本轮重点PBR对象。


## T41 R13 高分辨率 Cycles 与 GLB 导出（2026-12-29）

- 脚本：scripts/T41_white_terminal_final_r13.py，GitHub commit f5b0f75cc63bcde161fc892a3e638d1ad27c4eb4；从 R12 独立派生，R12 输入 SHA-256 185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0，执行后输入保持不变。
- 输出 Blender：models/T41_white_terminal_final_r13.blend，6,983,425 bytes，SHA-256 da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd。
- 场景 1,586 objects；白色机器人集合 144 objects / 138 Mesh；非目标场景几何签名保持不变。Cycles/CUDA（NVIDIA GeForce 940MX）/OpenImageDenoise。
- 输出三张高分辨率图：全站 1600×900、目标车道 1600×1200、机器人正面 1200×1600，均 32 samples。
- 完整站点 GLB：16,722,068 bytes，SHA-256 25706f9f7de2b71385ad478addacaccc0c6baf14ffe30b189986f36e2b206e36；1,574 nodes、930 meshes、370 materials、27 textures、25 images。
- 白色机器人 GLB：6,088,164 bytes，SHA-256 7de9355c7c1010b52541d709410da9bde24b839ca82b326677318b4d713b1428；144 nodes、144 meshes、34 materials、15 textures、14 images。
- 两个 GLB 均未导出 camera/light，随后由 Blender 5.3.1 分别重新导入成功。

## T41 R14 曝光修正、浏览器交互和成果包（2026-12-29）

- 脚本：scripts/T41_white_terminal_final_r14.py，GitHub commit 96450eaf2b9120e794cc51862829df6bd5c552a1；R13 输入 SHA-256 da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd，输入保持不变。
- 输出模型：models/T41_white_terminal_final_r14.blend，6,983,262 bytes，SHA-256 bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34。R14 只修正程序化天空、灯光能量及曝光，不改动场景几何。
- R14 渲染：全站 1600×900 / 24 samples；目标车道 1600×1200 / 32 samples；机器人正面 1200×1600 / 32 samples。Cycles/CUDA/OIDN。
- 交互查看器：deliverables/T41_R14_viewer.html；附 Node.js 本地静态服务和 Windows 启动脚本。通过 Chrome Headless 对完整站点和机器人两种模式生成截图；HTML、GLB、PNG 请求均 HTTP 200。机器人视图使用 glTF 自动包围盒定位并调整至正面相机角度。
- 成果包：D:/software/blender/projects/delivery/T41_R14_delivery.zip，19,845,978 bytes，SHA-256 94e5e0b6fdde10f2c50aa63ee7544ecd7829541af49ef1e1ca01c0dc39a232cd。ZIP 解压验证 21 个文件，20 项 SHA-256 校验全部通过。
- 验证 JSON：reports/T41_R14_validation.json，SHA-256 6feada3af37c7443afc4a954c1a3e85e29f9c1f805f8e61e6f8c3fcf0f3117c6；校验清单：reports/T41_R14_SHA256SUMS.txt。二进制模型、渲染图及 ZIP 保存在本地交付包，GitHub 保存脚本、HTML、报告和校验清单。

## 当前边界与下一步

- 全部车道、道路、收费岛、收费亭和雨棚均保留；未引入付费模型、贴图或插件。
- 机器人绝对尺寸仍缺少厂家尺寸图或现场实测，物理 1:1 尚未验收。其他站点资产沿用源场景材质，本批不代表全站设备均达到照片级写实验收。
- 下一步 R15：对 R14 工作文件和 GLB 做独立结构/安装关系审计，核对完整站点资产保留、机器人正面朝向、驾驶员窗口对齐、车道边界和导出节点完整性；尺寸仍按照片估算并明确待测，不得宣称物理 1:1。


## T41 R15 独立结构与安装关系审计（2026-12-29）

- 脚本：scripts/T41_R15_structure_audit.py，commit 826aea2f883eac54170d636f90020907ef1a5bba；只读打开 R14，不保存或修改几何。
- 基线校验：T40 原始导入文件、R10、R12、R13、R14 五个 SHA-256 均与已记录值一致。
- 完整场景：1,586 objects / 924 mesh objects / 370 materials；10 条车道、9 个收费岛、9 个收费亭、17 个雨棚组件、33 个道路组件。R15 核实车道为 10 条，之前不能按 9 条统计。
- 机器人集合：144 objects / 138 Mesh；模型包围盒尺寸 0.847 × 0.992 × 2.335m（照片估算模型尺寸，不是实测）。
- 目标 lane_05：中心 X=-2.525m，岛间模型净宽 3.550m；vehicle_01 位于车道范围内，左右模型余量 0.508m / 1.182m。
- 机器人位于 island_04，岛面内/外侧余量 0.303m / 0.350m；机器人正面法线 +X，车辆前进方向 +Y，正面朝驾驶员侧。
- 机器人正面至车辆侧玻璃包围面距离约 0.920m；纵向中心偏差约 0.121m；机器人正面宽度与合并侧玻璃网格包围区重叠 0.992m（100%）。
- 车辆侧玻璃目前是合并网格，无法从该低模车体中精确拆出前门玻璃和驾驶员眼点；因此只确认正面朝向及侧玻璃区域重叠，不将其宣称为精确驾驶员视点验收。
- 完整站点 GLB：1,574 nodes / 930 meshes / 370 materials / 27 textures / 25 images；机器人 GLB：144 nodes / 144 meshes / 34 materials / 15 textures / 14 images；两者 camera/light 均为 0。
- 审计结果：reports/T41_R15_structure_audit.json；说明：reports/T41_R15_structure_audit.md。几何未修改，物理 1:1 仍未验收。

## 下一阶段

R16：基于已存参考照片和现有建模记录，开展白色收费机器人细节缺口审计与补齐，优先检查正面屏幕/交互区、服务侧检修门与接口、侧面格栅/标识、底座/脚轮、警示灯和真实材质层次。以 R14 为只读基线派生新版本，不覆盖 R14；没有厂家尺寸图或现场测量时，继续明确标注“照片估算”，不得宣称物理 1:1。


## T41 R16 正面扬声器/通风孔细节补齐（2026-12-29）

- 建模脚本：scripts/T41_white_terminal_detail_r16.py，commit 6fa43152108bb7e434602c64beb58251ed680b1e；最终渲染/GLB脚本：scripts/T41_R16_finalize.py，commit af6db55834176c7785cf096939a9e817e7f4627d。
- 对照已存正面参考照片，补齐正面右侧白色立柱缺失的两组扬声器/通风孔阵列：每组8列×7行，共112个直径约5.6mm的穿孔视觉件。新增两个网格对象，不移动机器人、车辆、收费岛或其他站点资产。
- 从R14独立派生；R14基线SHA-256 bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34保持不变。
- R16模型：models/T41_white_terminal_detail_r16.blend，6,995,207 bytes，SHA-256 ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28；场景1,589 objects，机器人集合146 objects / 140 Mesh。
- 渲染：目标车道1600×1200 / 20 samples；机器人正面1200×1600 / 20 samples；正面孔阵列近景1000×1000 / 24 samples。全站总览复用R14同机位1600×900图，因新孔阵列在全站尺度不可辨。
- 完整站点GLB：16,759,596 bytes，SHA-256 1b185a31d1407cd10d22897b0225587f8820328a6830668335286e293f4bc6b4；1,576 nodes / 932 meshes / 371 materials / 27 textures / 25 images。
- 机器人GLB：6,125,680 bytes，SHA-256 5df91c82e2b92ec08490ad4dfa7c7c8ef1932f557240973027e45e6d67e7ffff；146 nodes / 146 meshes / 35 materials / 15 textures / 14 images。两份GLB均不包含camera/light，并由Blender 5.3.1重新导入验证。
- 浏览器查看器完整站点/机器人两种模式均通过Chrome Headless截图验证；HTML、两份GLB、近景PNG均HTTP 200。
- R16成果包：D:/software/blender/projects/delivery/T41_R16_delivery.zip，20,834,706 bytes，SHA-256 d85589b408dc2c905e2271131423fb50e3ee13a48a4898b95ff81f28fb355f2f；25个文件，24项SHA-256校验全部通过。
- 验证：reports/T41_R16_validation.json，commit 381d3b467d2837af2909489ec552f69d3ceac425；报告：reports/T41_R16_execution_report.md，commit 5f4294f08e193f7e41a1714e61a9a9b6e6352bb0。
- 导出日志有少量旧螺钉网格切线计算警告，以及部分旧材质多图像节点警告；GLB导入验证通过，但纹理绑定兼容性列为R17专项检查。
- 物理1:1仍未验收；机器人绝对尺寸仍为照片估算。未引入付费模型、贴图或插件。

## 下一阶段

R17：审计R16 GLB的PBR材质/纹理绑定，逐项检查屏幕UI、品牌贴花、二维码、标签等多图像节点材质在Blender与浏览器中的一致性；定位并修正不正确的图像节点连接，处理非致命切线警告。保留R14/R16独立基线；物理1:1继续待厂家图纸或现场实测。


## T41 R17 材质/纹理审计与 GLB 导出核验（2026-12-29）

- 只读审计 R16：371 个材质，26 个 Image Texture 节点；递归检查节点组后仍为26个。26个图像材质各自只有一个图像节点，无未连接图像节点；机器人14个图像材质全部保留在 GLB。
- glTF “More than one shader node tex image” 警告来自同一图像节点同时连接 Base Color/Alpha（屏幕 UI 另接 Emission）等多个 shader sockets；Blender 5.3.1 exporter texture.py:274 的触发条件是 shader socket 数量大于1，并非多张不同图片冲突。GLB 保留 RGBA/BLEND 和屏幕 emissiveTexture，未断开 Alpha。
- 8个旧螺钉网格每个26面，切线计算失败原因是 n-gon；UV零面积面和几何零面积面均为0。临时 Triangulate modifier 可通过切线测试，但会使每个网格扩展到308面。两份 GLB 均无 normalTexture，因此不改几何，导出不带 TANGENT。
- 完整站点 GLB：16,066,124 bytes，SHA-256 49f4fcf80a5e9b293207c02727f691c8ebbe159cc7a7be75263fcf4738b4d7e1；1,576 nodes / 932 meshes / 371 materials / 27 textures / 25 images；0 normalTexture、0 tangent、0 camera/light。
- 机器人 GLB：5,435,596 bytes，SHA-256 c8c3bcf6bdcb2abf8435683d6d06c194cdf3d5d0e50808cb49a61168df3fbf5a；146 nodes / 146 meshes / 35 materials / 15 textures / 14 images；14 baseColorTexture、1 emissiveTexture；0 normalTexture、0 tangent、0 camera/light。
- Blender 5.3.1 重新导入通过；完整站点1,576 objects/932 meshes，机器人146/146；R16两组正面孔阵列均存在。R16源模型 SHA-256 ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28 未改变。
- 浏览器查看器 deliverables/T41_R17_viewer.html；HTML和两份GLB HTTP 200；Chrome Headless 机器人视图截图已生成。R17不改几何/材质，因此沿用R16 Blender源模型和Cycles渲染图。
- R17交付包：D:/software/blender/projects/delivery/T41_R17_delivery.zip，26,184,683 bytes，SHA-256 6cdbfaa2f737731c58e6bac10423f4c7a00cfb1ea34c0c77b56f1feea410eb66；41个文件，40项SHA-256校验通过。
- 物理1:1仍未验收；绝对尺寸为照片估算。未引入付费资产。

## 下一阶段

R18：以R17查看器和已存照片为依据，继续白色机器人可见细节的分批对照检查。每轮只处理一个明确缺口，单独建模和验证；不把长时间渲染、GLB导出、浏览器验证和打包合并成一个作业。物理1:1继续待厂家尺寸图或现场实测。


## T41 R18 底部电源线细节补齐（2026-12-29）

- 对照用户原始照片12（服务侧）和13（标识侧）底部区域，确认有黑色电缆环落地；照片没有明确显示脚轮或独立调平脚，因此未添加轮子/支脚。
- 从R16独立派生R18，R16源文件SHA-256 ff062ee81c0be464d23c11dedce13785a7dfb501091f2a959855eedab0525f28保持不变。
- 新增3个对象：T41_R18_power_cable_loop、T41_R18_power_cable_grommet_01、T41_R18_power_cable_grommet_02。电缆直径约15mm，护套直径约38mm，均为照片估算；其他场景对象变换、隐藏状态、数据块和集合归属未改变。
- R18 Blender模型：6,997,616 bytes，SHA-256 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d。
- Cycles近景：1200×900 / 32 samples / CUDA / OpenImageDenoise，约72秒；OptiX因驱动版本旧、HIP动态库不可用，但CUDA渲染成功。PNG SHA-256 806b97ef384e6bcf2073342ef84dec39074774ed380d09d91be2949638019728。
- 完整站点GLB：16,215,168 bytes，SHA-256 c3f2f4c6e82882d5b669f2077505799ebfa114ae40efcfd6674dee36f394bd70；1,579 nodes / 935 meshes / 372 materials / 27 textures / 25 images。
- 机器人GLB：5,584,592 bytes，SHA-256 e5aaf8bbe8e31998e4b3ba14b3938af7b4aea44b3013ca203bed2d32e07c3e25；149 nodes / 149 meshes / 36 materials / 15 textures / 14 images。两份GLB均0 normalTexture、0 tangent、0 camera/light。
- Blender 5.3.1重新导入通过；完整站点1,579 objects/935 meshes，机器人149/149；三个线缆对象均存在。
- 浏览器查看器 deliverables/T41_R18_viewer.html；HTML、两份GLB和线缆近景均HTTP 200；Chrome Headless机器人模式截图通过。
- R18交付包：D:/software/blender/projects/delivery/T41_R18_delivery.zip，41,623,179 bytes，SHA-256 2019209e48051d3f3f5bcfc1f161ffb79fed38b25e376e314d9a081d21f8722b；62个文件，61项SHA-256校验全部通过。
- 机器人绝对尺寸及线缆路径仍为照片估算，物理1:1未验收；未引入付费资产。

## 下一阶段

R19：继续对照白色机器人背面/服务侧原始照片，审计尚未覆盖的可见结构；每轮只处理一个照片能证实的缺口，单独建模、验证和记录。禁止凭空添加照片中无法确认的脚轮、支脚或锚固件。


## T41 R19 背面/服务侧照片对照核验（2026-12-29）

- R18源模型只读审计：149 robot objects；rear 17、service 12、door 4、hinge 8、handle 4、lock 2、grille 4、panel 1、screw 8。
- 照片11上下检修门、把手、铰链均有对应对象；照片12黑色服务门、铰链、把手和蓝色侧灯带均有对应对象。没有照片证据支持新增风扇、通风口、外露接口或独立门闩，不补建。
- 后视Cycles核对图：900×1200 / 16 samples / CUDA / OpenImageDenoise，46.6秒；PNG 907,029 bytes，SHA-256 ae837e7d40b359d8c410f5be5bfae0dba025a982dfb554f35538188b90b0a6fd。
- 后视图与照片11的双检修门、左把手、右铰链布局一致；服务侧继续沿用R12已验证近景和R18对象清单。
- 本轮无几何修改，不创建新Blend，不重导GLB；R18模型和交付包继续作为当前版本。物理1:1未验收。

## 下一阶段

R20：对完整收费站场景开展短批次视觉审计，核对10条车道、道路、9个收费岛、9个收费亭和雨棚；每轮只审计一个区域，只有证据明确的缺口才修改。


## 历史决策（2026-12-29）：单车道样板先行（已被后续机器人单体范围取代）

- 先完成一条目标车道的完整样板并向用户展示，用户确认无误后才在全站铺开；若有问题，只调整这条样板车道并重新展示。
- 目标车道固定为现有白色机器人所在的 island_04 与 island_05 之间车道，不再重新选择。
- 白色机器人位于目标车道左侧，正面朝向车道，操作面正对驾驶员窗口，满足司机交互。
- 样板需要达到可供用户判断的完整展示状态：必要几何、材质、灯光、构图及高质量 Cycles 渲染。Workbench 诊断图、局部结构审计图不能代替样板成片。
- 用户明确视觉认可前，不得将机器人、收费亭或其他样板精修内容复制/铺开到其他车道。
- 用户提出问题时，仅在样板车道内调整，重新渲染后再次交用户确认；确认通过后，才按批准方案推广到全站。
- 完整收费站基线始终保留10条车道、道路、9个收费岛、9个收费亭及雨棚。单车道样板是制作和验收顺序，不是删除或缩减完整站点。
- R20 Phase 2收费岛审计暂缓，当前优先执行R21单车道样板任务。
- 物理尺寸未经厂家图纸或现场测量，不得宣称1:1实测验收通过；不得引入付费资产。
