# T41 R17 材质/纹理与 GLB 导出核验

日期：2026-12-29

## 中断接续说明

R16 的模型、GLB、查看器、成果包及验证记录均已完成并存在于本地；GitHub 的 R16 验证记录也完整。上一轮看似卡住的主要原因是把多张 Cycles 渲染、两份 GLB 导出和报告写入合并在一个 Blender 后台进程中，单个作业无中间输出，实际运行约 395 秒（6分35秒）。另有一次 Chrome 截图命令因 PowerShell 将 Chrome 的标准错误当成终止错误，截图未落盘；改用 Start-Process 独立重跑后成功。R16 模型和成果包没有丢失，也没有回滚。

本轮改为短任务：先读状态、只读审计、单独导出验证、单独浏览器验证；不再把建模、渲染、导出、打包串成一个长脚本。

## 材质节点审计

- 只读打开 models/T41_white_terminal_detail_r16.blend，SHA-256 ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28；未保存 Blend、未修改几何或材质。
- 检查 371 个材质；26 个材质含 Image Texture 节点，共 26 个图像节点；递归检查节点组后仍是 26 个。每个含图像的材质均只有一个 Image Texture 节点，没有未连接图像节点，也没有真正的“一个材质挂多张不同图片”情况。
- 白色机器人 14 个图像材质均导出为 GLB baseColorTexture；屏幕 UI 同时导出 emissiveTexture，两者引用同一张图像；没有 normalTexture。
- glTF 导出器提示“More than one shader node tex image used for a texture”并非发现多个不同图像。检查 Blender 5.3.1 导出器源码 io_scene_gltf2/blender/exp/material/texture.py:274，警告条件是传入的 shader socket 数量大于 1。机器人贴花材质中同一个 Image Texture 节点同时连接 Principled Base Color 和 Alpha（屏幕 UI 还连接 Emission），因此会触发提示。GLB 已保留 RGBA Base Color 纹理及 BLEND alphaMode；不能为了消除提示而断开 Alpha，否则贴花会变成不透明矩形。本轮保留正确连接，不做无效“清理”。
- R17 GLB 的 14 个机器人 baseColor 纹理、1 个 emissive 纹理及 14 张图像均存在；没有发现贴图丢失。

## 切线警告定位与处理

- 精确定位到 8 个旧螺钉网格：T41_R2_lower_workstation_screw_01..04 和 T41_R2_upper_workstation_screw_01..04。每个网格 26 个面，包含 n-gon；UV 层存在，UV 零面积面为 0，几何零面积面为 0。
- Blender 对这 8 个网格执行 calc_tangents() 均报 Tangent space can only be computed for tris/quads，原因是 n-gon，不是 UV 丢失。
- 临时 Triangulate modifier 测试能让 8 个网格全部成功计算 tangent，但会将每个网格从 26 个面扩展到 308 个面。由于完整站点和机器人 GLB 均无 normalTexture，切线并非当前材质所需；为避免无意义增加拓扑，不修改 Blend 几何。
- 采用 GLB 导出时关闭 export_tangents。独立机器人测试输出 0 个 TANGENT 属性，保留 14 个 baseColor 纹理和 1 个 emissive 纹理；最终 R17 两份 GLB 也均为 0 个 tangent attributes、0 个 normalTexture。切线警告因此不再需要通过改动螺钉几何解决。

## R17 GLB 与导入验证

- 完整站点 GLB：exports/T41_suizhonggang_full_station_r17.glb，16,066,124 bytes，SHA-256 49f4fcf80a5e9b293207c02727f691c8ebbe159cc7a7be75263fcf4738b4d7e1；1,576 nodes / 932 meshes / 371 materials / 27 textures / 25 images；26 个 baseColorTexture；0 normalTexture / 0 tangent attributes / 0 cameras / 0 lights。
- 白色机器人 GLB：exports/T41_white_terminal_robot_r17.glb，5,435,596 bytes，SHA-256 c8c3bcf6bdcb2abf8435683d6d06c194cdf3d5d0e50808cb49a61168df3fbf5a；146 nodes / 146 meshes / 35 materials / 15 textures / 14 images；14 个 baseColorTexture、1 个 emissiveTexture；0 normalTexture / 0 tangent attributes / 0 cameras / 0 lights。
- 两份 GLB 由 Blender 5.3.1 分别重新导入成功；完整站点 1,576 objects / 932 meshes，机器人 146 objects / 146 meshes；两组 R16 正面孔阵列均存在。
- 本轮未改动 R16 几何、材质或 Cycles 渲染，因此继续使用 R16 Blender 源模型及已验收渲染图；没有必要重复做高成本 Cycles 渲染。

## 浏览器验证

- 新查看器：deliverables/T41_R17_viewer.html，6,174 bytes，SHA-256 afaa228122cb54254e1e8b063ce5bbcb1d3cb8565c2c28f32cc252b5096f1821。
- 本地 HTTP：查看器 HTML、完整站点 GLB、机器人 GLB 均返回 HTTP 200。
- Chrome Headless 打开 ?view=robot 并成功加载机器人模型，截图 deliverables/T41_R17_browser_robot.png，133,752 bytes，SHA-256 5c2c66b9ac5ec10566b044ee4ed6570b4bf2960941771f82db9cb9b018f80e88。
- R17 查看器保留完整站点/机器人切换；Blender 源文件仍下载 R16，因为本轮没有创建新的几何版本。

## 当前结论与边界

- R17 材质节点检查通过；多 socket 警告属于同一图像跨 Base Color/Alpha（及 Emission）复用的导出器提示，不是多张不同图片发生冲突。
- 八个旧螺钉的切线警告已通过不导出无用 tangent 属性规避；未改变其网格。
- R14、R16 源模型均保留；R16 SHA-256 不变。R17 只更新 GLB 导出与浏览器查看器。
- 机器人绝对尺寸仍为照片估算，物理 1:1 尚未验收；需要厂家尺寸图或现场实测。
- 未引入付费资产。

## 下一步 R18

以 R17 查看器和已有照片为基准，继续机器人可见细节的分批对照检查；每轮只处理一个明确缺口，单独建模/验证，不把长渲染、导出和打包塞进同一作业。尺寸仍保持“照片估算”状态。
