# T41 R21 Phase 8：lane_05低机位三分之四镜头预览

- 脚本：\`scripts/T41_R21_phase8_lane05_closeup_camera_v3.py\`，commit \`61b6f4ca623112e3838caa1915c6c624ff936e89\`。
- Job：\`ee402b73ad18\`，退出码0，渲染36.17秒。
- 临时相机：(-1.5,-11.5,7)m，目标(-4.1,-7.2,1.7)m，40mm。
- Cycles GPU / 1280×720 / 8 samples / denoise。
- 输出：\`D:/software/blender/projects/renders/T41_R21/06_lane05_camera_closeup_v3.png\`，1,134,489 bytes，SHA-256 \`bdcf7a165d2a0652b4daf42b868a3b97f0f395e45e458b7dedb728e65599b2e1\`。
- R21模型未修改，SHA-256仍为 \`de80baff26deff525e99bb023301e19da903172c2218ed6f1b9e232e37fd8f84\`。
- 视觉检查：机器人比总览图更大，但车辆车顶仍占据前景，驾驶员侧车窗与机器人操作面的关系不清楚，两侧收费亭也没有清晰呈现。该镜头仍不接受，不是最终成片。

## 下一步

R21 Phase 9：尝试更靠近驾驶员侧车窗平面的斜侧视角，相机位于车顶上方，重点同时呈现机器人正面与车窗。只调整临时相机，不改几何/材质、不保存模型。
