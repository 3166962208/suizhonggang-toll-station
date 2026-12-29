# T41 中断检查点：P06-C 摄像头 / 品牌 / 扬声器 / 通风孔

- 日期：2026-12-29
- 当前状态：**P06-C 三张近景渲染已完成；拓扑审查尚未执行；R02 未修改**
- 项目目标不变：只完善一台白色自助缴费机器人本体，不铺车道、不复制多台机器人。
- 当前模型：`D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend`
- 模型大小：5,367,733 bytes
- 模型 SHA-256：`7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`

## 1. 本轮已经完成

### P06-A：上下屏幕

- 完成上下屏幕外围框、边框、玻璃三层结构近景审查。
- 未发现有照片证据支持的几何缺陷；屏幕/UI偏亮、对比度不足留待P11材质/显示外观校准。
- 记录：`reports/T41_P06A_front_display_review_20261229.md/json`。

### P06-B：卡片 / ETC / 二维码

- 完成上下两组卡片凹位、暗腔、黄色导向件、ETC壳体/玻璃/传感器、二维码框/图案/说明条的只读审查。
- 三者按“左卡片—中ETC—右二维码”排列，与照片10基本吻合；未发现有证据支持的几何修改。
- 记录：`reports/T41_P06B_card_etc_qr_review_20261229.md/json`。

### P06-C：摄像头 / 品牌 / 扬声器 / 通风孔

- 已完成脚本：`scripts/T41_P06C_front_camera_brand_speaker_audit_r02.py`
- Blender Job：`544a410ac9f7`，退出码0；Blender 5.3.1；Cycles GPU；NVIDIA GeForce 940MX；共检查12个目标对象。
- 总耗时92.38秒；R02渲染前后SHA-256一致。
- 三张渲染均已生成：

| 视图 | 分辨率 / Samples | 文件大小 | SHA-256 |
|---|---:|---:|---|
| 正面品牌与扬声器条带 | 768×1024 / 24 | 885,681 bytes | `3880836b4113c12ef31de49238341ad758b36430a9bbbed6b644e268bb1fea1b` |
| 摄像头微距 | 768×768 / 32 | 545,780 bytes | `33ab3cb990bcd1b188343f07db27702ff5bc2383ef4200aae91044394ef3a755` |
| 扬声器微距 | 768×768 / 32 | 584,787 bytes | `c80ea95e0ac8d660bb6144768d9790529d56acbcd158eddf89cbd5212e0b5e50` |

本地路径均位于：`D:/software/blender/projects/renders/T41_robot_only_p06/`

机器报告：`D:/software/blender/projects/reports/T41_P06C_front_camera_brand_speaker_r02.json`，7,530 bytes，SHA-256 `c0375342f0696c0928af134ff349c4c71149821044f732832588cb0f71057663`。

## 2. 已确认的对象清单

- 摄像头镜头已分成外圈、内圈、玻璃三层，另有摄像头装饰圈。
- 品牌图形/文字相关对象存在，包含照片贴花、两个图形对象和文字贴花。
- 上下扬声器网格各自是独立对象：每个672 vertices、56 polygons，包围盒约0.0931×0.0806m（厚度方向为0）。
- 上下箭头/人字形通风图案各自是独立对象：每个288 vertices、216 polygons，包围盒约0.11961×0.06767m，厚度约0.004m。
- 以上只是对象与网格数量清点，**尚未统计连通网格组件数**，不能据此认定每个孔/箭头的实际数量和结构都正确。

## 3. 照片10中需要继续核验的细节

已对照片10右侧白色区域做局部放大。图中可辨认出约三排、每排约七个深色箭头/人字形开口（约21个）。当前模型上下各有一个 chevron 网格对象，但每个对象包含多少个独立图形、图形间距和排列是否与照片一致，还没有完成拓扑检查。

扬声器网格也不能仅凭对象存在就算完成：需要确认56个 polygon 的分布方式、孔阵列排列和照片中的扬声器区域是否一致。

## 4. 中断时准确停在这里

已在 GitHub 建立只读检查脚本：

`scripts/T41_P06C_vent_geometry_inspect.py`

**但这个脚本尚未复制到本地 Blender 项目目录，也尚未执行。** 它的用途是统计上下 chevron、上下 speaker grille 和 front fascia 的连通网格组件及世界坐标包围盒。

因此，P06-C 目前只能标记为“渲染完成、拓扑审查待执行”，不能标记为完成，也不能提前进入后续精修。

## 5. 下一次恢复时唯一的第一步

1. 从 GitHub 取回 `scripts/T41_P06C_vent_geometry_inspect.py`，复制到 `D:/software/blender/projects/scripts/`。
2. 对原始 R02 Blend 执行只读拓扑审查，统计每个 chevron 和 speaker grille 的连通组件数量、位置及尺寸。
3. 与照片10的约21个箭头形开口和扬声器孔阵列对照，判断是否有明确几何差异。
4. 只有照片证据和拓扑结果共同证明有问题时，才对对应单一部件组做修改；没有证据就保留 R02。

**保护规则：** R02 当前哈希为 `7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。P06-C 本轮没有保存 Blend、没有修改几何或材质。继续工作时不得覆盖这个基线。
