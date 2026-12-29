# T41 R21 Phase 10：驾驶员眼点透窗诊断

- 脚本：\`scripts/T41_R21_phase10_driver_eye_window_test.py\`，commit \`56a50c497fdb7bb7c0b6af75a3e5302d0097261c\`。
- Job：\`8d734d7aaee9\`，退出码0，31.17秒。
- 临时相机位于(-3.25,-7.2,1.45)m，朝向机器人操作面，20mm。
- Cycles GPU / 1024×768 / 8 samples / denoise。
- 输出：\`D:/software/blender/projects/renders/T41_R21/08_lane05_driver_eye_window_test.png\`，949,390 bytes，SHA-256 \`06771ecc266e943d2f0fd52b52f5f4f633aac711125a1ba0c02d0fd74cd3ff1e\`。
- 临时隐藏车辆车身、车顶、轮胎、轮毂、灯具、格栅和牌照；保留驾驶员侧玻璃、窗框和后视镜。仅用于司机视点诊断，不保存模型。
- 结果：**机器人操作面已经可以从驾驶员眼点透过车窗看到，朝向/视线关系得到正向验证。**
- 仍需调整：车窗颜色偏蓝、略雾；左侧窗框侵入画面。该图是诊断预览，不是最终成片或用户验收。
- R21模型未修改。

## 下一步

R21 Phase 11：从R21另存R21b样板副本，只调整vehicle_01驾驶员侧玻璃的色调、透射和粗糙度，并稍微移动驾驶员视点相机，提升清晰度。保留原R21和R18，不影响其他车道；随后生成一张更高质量交互效果图。
