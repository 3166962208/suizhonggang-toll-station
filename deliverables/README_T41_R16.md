# 绥中港收费站 T41 R16 交付包

## 打开交互查看器

1. 双击 deliverables\serve_viewer.cmd。
2. 保持命令窗口运行，在浏览器打开：
   http://127.0.0.1:18766/deliverables/T41_R16_viewer.html
3. 页面顶部切换“完整收费站 / 白色收费机器人”。鼠标左键旋转、滚轮缩放、右键平移。
4. 关闭命令窗口即可停止本地服务。

首次加载 model-viewer Web Component 需要联网访问 Google CDN；GLB 和渲染图从本地目录读取。不要直接双击 HTML，浏览器可能限制 file:// 下的模型读取。

## R16 本轮修改

依据已存正面参考照片 10_white_terminal_front.jpg，补齐白色机器人正面右侧白色立柱上缺失的两组扬声器/通风孔阵列：

- 上、下各一组，8列×7行，共112个圆孔视觉件。
- 单孔直径约5.6mm，采用独立PBR深色材质。
- 新增两个网格对象：T41_R16_front_speaker_grille_upper / lower。
- 未移动机器人、车辆或收费岛；R14基线保持不变。
- 完整收费站全部10条车道、9个收费岛、9个收费亭、雨棚和道路资产均保留。

## 交付内容

- models/T41_white_terminal_detail_r16.blend：Blender 5.3.1 工作文件。
- exports/T41_suizhonggang_full_station_r16.glb：完整收费站。
- exports/T41_white_terminal_robot_r16.glb：单台白色收费机器人。
- deliverables/T41_R16_viewer.html：浏览器交互查看器。
- renders/T41_r16_detail/：全站、目标车道、机器人正面和扬声器孔近景。
- renders/T41_r12_cycles/：服务侧和标识侧细节参考图。
- scripts/：R16建模脚本、最终渲染/GLB导出脚本和GLB导入验证脚本。
- validation/：文件哈希清单及验证结果。

## 实际验证

- Blender：5.3.1；Cycles / NVIDIA GeForce 940MX CUDA / OpenImageDenoise。
- R16模型：6,995,207 bytes；SHA-256：ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28。
- 完整站点GLB：16,759,596 bytes；SHA-256：1b185a31d1407cd10d22897b0225587f8820328a6830668335286e293f4bc6b4；1,576 nodes / 932 meshes / 371 materials / 27 textures / 25 images；camera/light均为0。
- 机器人GLB：6,125,680 bytes；SHA-256：5df91c82e2b92ec08490ad4dfa7c7c8ef1932f557240973027e45e6d67e7ffff；146 nodes / 146 meshes / 35 materials / 15 textures / 14 images；camera/light均为0。
- 两个GLB已由Blender重新导入，新增上下两组grille对象均存在。
- 浏览器完整站点、机器人两种模式均由Chrome Headless生成截图；查看器HTML、两份GLB、近景PNG通过本地HTTP返回200。
- 渲染：目标车道1600×1200 / 20 samples；机器人正面1200×1600 / 20 samples；扬声器孔近景1000×1000 / 24 samples。全站总览复用R14同机位1600×900图，因为该微小细节在全站尺度不可辨。
- R14输入模型SHA保持不变；R14模型仍可作为独立回退基线。

## 验收边界

- 机器人模型包围盒约0.847×0.992×2.335m，属于照片估算模型尺寸，不是厂家尺寸或现场实测。
- 物理1:1尚未验收；取得厂家尺寸图或现场测量后才能完成尺寸验收。
- GLB导出有少量旧螺钉网格切线计算警告，以及部分旧材质多图像节点警告；导入验证通过，但纹理节点/切线兼容性将在R17继续专项检查。
- 本轮未引入付费模型、贴图或插件。
