# 绥中港收费站 T41 R14 交付包

## 打开交互模型

1. 安装 Node.js（本项目工作站已具备 Node.js）。
2. 双击 deliverables\serve_viewer.cmd。
3. 保持命令窗口运行，在浏览器打开：
   http://127.0.0.1:18766/deliverables/T41_R14_viewer.html
4. 页面顶部切换“完整收费站 / 白色收费机器人”。鼠标左键旋转、滚轮缩放、右键平移。
5. 关闭命令窗口即可停止本地静态服务。

交互查看器使用 Google CDN 的 model-viewer Web Component，因此首次打开需要联网加载组件；GLB 模型和渲染图片均从本地目录读取。不要直接双击 HTML，浏览器可能限制 file:// 下的模型读取。

## 交付内容

- models/T41_white_terminal_final_r14.blend：Blender 5.3.1 可编辑工作文件，保留完整场景和渲染设置。
- exports/T41_suizhonggang_full_station_r13.glb：完整收费站 GLB，包含全车道、道路、收费岛、收费亭、雨棚和其他场景资产。
- exports/T41_white_terminal_robot_r13.glb：单台白色收费机器人 GLB。
- deliverables/T41_R14_viewer.html：浏览器交互查看器及渲染图集。
- renders/T41_r14_final/：R14 三张最终检查图及审计 JSON。
- renders/T41_r12_cycles/：机器人服务侧、标识侧细节图（R12）。
- validation/：GLB 导入检查、浏览器截图和文件校验清单。

## 执行与验证记录

- Blender：5.3.1。
- 渲染器：Cycles；NVIDIA GeForce 940MX / CUDA；OpenImageDenoise。
- R14：完整站点 1600×900 / 24 samples；目标车道 1600×1200 / 32 samples；机器人正面 1200×1600 / 32 samples。
- 完整站点 GLB：1,574 nodes、930 meshes、370 materials、27 textures、25 images；无 camera/light 节点。
- 机器人 GLB：144 nodes、144 meshes、34 materials、15 textures、14 images；无 camera/light 节点。
- 已使用 Blender 重新导入两个 GLB，重新读取成功。
- 已使用 Chrome Headless 打开本地 HTTP 页面并生成完整站点、机器人两个页面截图；两种查看模式均成功加载。
- R14 模型：6,983,262 bytes；SHA-256：bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34。
- 完整站点 GLB：16,722,068 bytes；SHA-256：25706f9f7de2b71385ad478addacaccc0c6baf14ffe30b189986f36e2b206e36。
- 机器人 GLB：6,088,164 bytes；SHA-256：7de9355c7c1010b52541d709410da9bde24b839ca82b326677318b4d713b1428。

## 验收边界

- 全站几何未在 R13/R14 中删减；R14 仅修正程序化天空、灯光能量和曝光。
- R14 的 Blender 工作文件保留渲染相机/灯光；导出的 GLB 不包含 camera/light。
- 白色机器人几何和PBR材质基于已提供照片及既有建模记录；绝对尺寸尚无厂家尺寸图或现场实测，物理 1:1 尚未验收。
- GLB 使用 glTF 标准 PBR 属性及纹理；Blender 专有程序化微表面细节未烘焙为法线贴图时，外部查看器的呈现可能与 Cycles 略有差异。
- 收费站其他设备沿用源场景既有资产和材质，本批精修重点为白色收费机器人；不代表全站所有设备均达到照片级写实验收。
- 未购买付费模型、付费贴图或插件；本批未引入付费第三方资产。
