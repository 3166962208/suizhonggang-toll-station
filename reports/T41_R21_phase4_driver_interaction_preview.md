# T41 R21 Phase 4：司机侧交互近景预览

- 脚本：\`scripts/T41_R21_phase4_driver_interaction_preview.py\`，commit \`ea4fca3ba3dd8033c682473ccf6bf4499fce0aaf\`。
- Job：\`51a6583c5e82\`，退出码0，渲染32.11秒。
- 临时相机：(-2.2,-10.5,4.5)m，目标(-4.5,-7.25,1.5)m，50mm。
- Cycles GPU / 1280×720 / 8 samples / denoise。
- 输出：\`D:/software/blender/projects/renders/T41_R21/03_lane05_driver_interaction_preview.png\`，1,158,781 bytes，SHA-256 \`23685cf9977fcc3d39b665ae204d5e169770a7e1dc5901e5bc61ccaef0416031\`。
- 画面可清楚看到机器人正面操作区，但车辆/车窗只进入右侧前景，未能清楚表达驾驶员窗口与操作面的对应关系；不是最终交互验收图。
- 临时保留286个对象、隐藏1306个对象；不删除对象、不保存Blend，R18源模型未修改。

## 下一步

R21 Phase 5：从 vehicle_01 驾驶员眼点/侧窗位置建立临时相机，朝机器人操作面拍摄，验证司机视线和操作面是否正对。保持几何和材质不变，只做一次短时预览。
