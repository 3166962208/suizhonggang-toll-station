# T41 R21 Phase 5：驾驶员眼点 POV 测试

- 脚本：\`scripts/T41_R21_phase5_driver_eye_pov.py\`，commit \`4746518acd4ec3bd52c266fa3c142b5216f4cb9c\`。
- Job：\`f7b82212d4bf\`，退出码0，耗时31.96秒。
- 临时相机位于(-3.2,-7.2,1.45)m，朝向机器人操作面，18mm。
- Cycles GPU / 1024×768 / 8 samples / denoise。
- 输出：\`D:/software/blender/projects/renders/T41_R21/04_lane05_driver_eye_pov.png\`，181,241 bytes，SHA-256 \`d3b26f3999d0a66f2dc8c76cbb12d7a68ba4369904b14abe66193fe33a7a0605\`。
- 实际检查结果为全黑/完全遮挡；相机位于车辆几何内部，车身/车窗组件遮住视线。该图不具备验收价值，不继续使用此 POV 机位。
- R18源模型未修改；本轮没有改几何或材质。

## 下一步

R21 Phase 6：只读审计 lane_05 相关 PBR 材质与灯光（机器人、vehicle_01、island_04/island_05收费亭、道路、路缘和雨棚），定位当前预览偏灰、偏平的具体 shader/light 原因，形成可执行调整清单；本阶段不修改、不渲染。
