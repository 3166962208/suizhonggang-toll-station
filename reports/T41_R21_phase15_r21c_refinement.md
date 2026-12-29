# T41 R21 Phase 15：R21c局部几何与雨棚材质精修

## 执行结果

- 脚本：\`scripts/T41_R21_phase15_r21c_local_refinement.py\`，commit \`3c77fe0e9e36e6cbcc753ab34616e096cc9ea343\`。
- Job：\`8ba70168173c\`，退出码0，预览渲染32.51秒。
- 从R21b另存R21c：\`D:/software/blender/projects/models/T41_lane05_prototype_r21c.blend\`，7,037,824 bytes，SHA-256 \`8ff1a1f9bf93bd8d3242fbedd3e6038e4d858fc04654f61ae888cca866827d84\`。
- R21b/R21/R18均未覆盖；R21c保留完整站点和10条车道，1,595 objects。

## 目标车辆/收费亭几何

- vehicle_01车身：Bevel 0.035m / 3 segments + Weighted Normal。
- vehicle_01后视镜：Bevel 0.012m / 3 segments + Weighted Normal。
- vehicle_01格栅：Bevel 0.008m / 2 segments + Weighted Normal。
- island_04/05收费亭壳体、屋顶、门板：分别增加小幅Bevel + Weighted Normal。
- 所有修改仅作用于vehicle_01和两侧相邻收费亭。

## 雨棚局部材质

仅对220个已确认属于lane_05的结构面分配独立金属材质：
- standing_seam 72
- fascia_joint 24
- diagonal 28
- vertical 56
- cross_chord 2
- cross_brace 38

道路板块/道路主体面、其他车道、机器人材质、全站站名标识、全宽屋面板均未修改。

## 预览

- Cycles GPU / 1280×720 / 8 samples / denoise，32.51秒。
- 输出：\`D:/software/blender/projects/renders/T41_R21/12_lane05_r21c_refinement_preview.png\`，1,086,134 bytes，SHA-256 \`cc72fe2d15b31f9c0808ac52440f5f8ed269191406e101e8c1ac3db2f340ae02\`。
- 总览视角下变化不明显，车辆仍显方正；暂不认为通过视觉验收。需要在驾驶员眼点近景下检查边缘和材质变化，再决定是否重建车身轮廓。

本地执行报告：\`D:/software/blender/projects/reports/T41_R21_phase15_r21c_refinement.json\`，6,696 bytes，SHA-256 \`9c43e45b4af5c5d5b6bfb1966904f5b7d2565cbc57eeb08a88dd5cc099687652\`。

## 下一步

R21 Phase 16：从R21c渲染驾驶员眼点交互近景（1200×900 / 24 samples），保留驾驶员侧玻璃/窗框，临时隐藏车身外壳。检查近景中倒角和雨棚局部金属材质是否有效，再决定是否需要对vehicle_01车身做更大幅度的自建曲面重构。
