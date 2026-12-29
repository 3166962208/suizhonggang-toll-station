# T41 R21 Phase 9：驾驶员侧斜视镜头预览

- 脚本：\`scripts/T41_R21_phase9_driver_side_oblique_v4.py\`，commit \`f512d50021e9a041e5e54bc567af531e2acac854\`。
- Job：\`9377d6d38209\`，退出码0，39.27秒。
- 临时相机：(-3.0,-8.5,4.0)m，目标(-4.0,-7.2,1.55)m，28mm。
- Cycles GPU / 1280×720 / 8 samples / denoise。
- 输出：\`D:/software/blender/projects/renders/T41_R21/07_lane05_driver_side_oblique_v4.png\`，1,164,766 bytes，SHA-256 \`94f73aba6972aae2ce84b52061e39f5b1e15b31bf50325815d7de9abdbacaeb9\`。
- R21模型未修改。画面能看清机器人正面，但车辆车顶仍占据主体，驾驶员侧车窗未显示；单纯从车外换机位不能清楚展示交互间隙。此镜头不接受。

## 下一步

R21 Phase 10：改用真正的驾驶员眼点POV。相机位于vehicle_01内部驾驶员位置，临时隐藏车身/车顶/车门外壳，只保留驾驶员侧玻璃、窗框和后视镜，利用R21透射玻璃材质观察机器人操作面。只用于交互方向诊断，不修改几何/材质、不保存模型。
