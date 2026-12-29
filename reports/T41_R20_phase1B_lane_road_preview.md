# T41 R20 Phase 1B：车道/道路顶视预览

- 输入模型：R18，SHA-256 \`e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d\`。
- 脚本：\`scripts/T41_R20_phase1B_lane_road_topdown_preview.py\`，commit \`fa2e4780a518b0a9432b53fe528a182538f2a0e7\`。
- Job：\`8cde581d54f2\`，退出码0；Blender Workbench，1600×900；渲染6.985秒。
- 纳入72个道路/车道标线对象；排除收费岛、收费亭、雨棚、车辆、机器人和高位设备。
- 输出：\`D:/software/blender/projects/renders/T41_r20_audit/01_lane_road_topdown.png\`，950,851 bytes，SHA-256 \`48b72da3c98766217041cc245f401412326f56f82dc3fd2ff21f701c6ed65a64\`。
- 顶视图显示中部宽收费广场道路与两侧较窄接线道路相连。
- 当前材质显示模式下，道路面与车道标线灰度接近，不能可靠核对全部标线。下一短任务采用临时对象颜色生成诊断色彩图；不修改材质、不保存 Blend。
- 本阶段仅渲染检查图，模型未修改。
