# T41 R13/R14 渲染、GLB 与浏览器交付验证

日期：2026-12-29

## R13：最终 Cycles 渲染与 GLB 导出

- 输入模型：T41_white_terminal_cycles_r12.blend
- 输入 SHA-256：185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0
- R12 输入文件保持不变；非目标场景几何签名保持不变。
- 输出模型：T41_white_terminal_final_r13.blend，SHA-256：da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd。
- 渲染：Cycles / CUDA / OpenImageDenoise。全站 1600×900、目标车道 1600×1200、机器人正面 1200×1600，均 32 samples。
- 完整站点 GLB：16,722,068 bytes；SHA-256：25706f9f7de2b71385ad478addacaccc0c6baf14ffe30b189986f36e2b206e36。
- 机器人 GLB：6,088,164 bytes；SHA-256：7de9355c7c1010b52541d709410da9bde24b839ca82b326677318b4d713b1428。

## R14：曝光修正与交互查看器

- 输入 R13 SHA-256：da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd；输入文件保持不变。
- 输出模型：T41_white_terminal_final_r14.blend，6,983,262 bytes；SHA-256：bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34。
- R14 将程序化天空改为 MULTIPLE_SCATTERING，降低环境/直射光能量，曝光回到 -0.55；不改变站点或机器人几何。
- R14 检查图：全站 1600×900 / 24 samples；目标车道 1600×1200 / 32 samples；机器人正面 1200×1600 / 32 samples。
- 使用本地 Node.js 静态服务及 Chrome Headless 实测交互查看器：完整站点模式、机器人模式均生成截图；HTML、GLB、PNG HTTP 请求均返回 200。
- 机器人模式使用 glTF 自动包围盒定位，并将相机转到机器人正面，避免 Blender Z-up 与 glTF Y-up 坐标混用导致的空视图。

## GLB 重新导入验证

使用 Blender 5.3.1 将两个 GLB 分别重新导入：

| 指标 | 完整站点 | 白色机器人 |
|---|---:|---:|
| Nodes / Objects | 1,574 | 144 |
| Meshes | 930 | 144 |
| Materials | 370 | 34 |
| Textures | 27 | 15 |
| Images | 25 | 14 |
| Cameras | 0 | 0 |
| Lights | 0 | 0 |

完整站点 GLB 保留全部车道、道路、收费岛、收费亭和雨棚；相机及灯光 Rig 未导出。R14 Blender 文件仍保留用于渲染的相机和灯光。

## 成果包

本地成果包：D:\software\blender\projects\delivery\T41_R14_delivery.zip

解压后双击 deliverables\serve_viewer.cmd，保持窗口运行并访问：
http://127.0.0.1:18766/deliverables/T41_R14_viewer.html

包含 R14 Blender 工作文件、完整站点和机器人 GLB、R13/R14 审计、Cycles 检查图、浏览器截图、查看器及本地服务脚本、构建脚本和校验清单。

## 验收边界

- 本轮未删除或缩减任何车道、道路、收费岛、收费亭或雨棚。
- 未购买付费模型、贴图、插件或其他资产。
- 机器人绝对尺寸仍缺少厂家尺寸图或现场实测，物理 1:1 尚未验收。
- 其他站点设备沿用源场景既有资产和材质；本批的PBR精修重点仍是白色收费机器人，不能据此宣称全站所有设备均达到照片级写实验收。
- GLB 保留 glTF 标准 PBR 属性和纹理；未烘焙的 Blender 程序化微表面细节可能不会在外部查看器中与 Cycles 完全一致。
