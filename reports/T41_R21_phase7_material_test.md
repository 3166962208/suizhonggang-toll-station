# T41 R21 Phase 7：lane_05 样板材质与照明更新

## 执行结果

- 脚本：\`scripts/T41_R21_phase7_lane05_material_update.py\`，commit \`38a36de615a9a803f69dd0cec2f24f09b3351a40\`。
- Job：\`3423be974928\`，退出码0，渲染29.49秒。
- 从R18另存新模型：\`D:/software/blender/projects/models/T41_lane05_prototype_r21.blend\`，7,026,338 bytes，SHA-256 \`de80baff26deff525e99bb023301e19da903172c2218ed6f1b9e232e37fd8f84\`。
- R18原模型未修改，SHA-256仍为 \`e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d\`。
- R21副本保留完整场景：1,593 objects，10条车道、全部道路、收费岛、收费亭及雨棚均保留。

## 仅目标区域材质变化

- vehicle_01：12个对象，复制12种独立材质；更新车漆清漆层、车窗透射、轮毂金属、轮胎橡胶、灯罩等。
- island_04/island_05：51个对象，复制19种独立材质；更新收费亭玻璃透射、外壳涂层、屋顶金属、窗框及附属件。
- 机器人原有PBR材质未修改。
- 其他车道材质未修改。
- 共享道路和雨棚材质未修改。
- 样板照明调整：世界环境强度0.24；Sun 1.35；Key/Fill/Rim/Lane分别900/430/650/360W；曝光-0.25。

## 材质测试预览

- Cycles GPU / 1280×720 / 8 samples / denoise。
- 输出：\`D:/software/blender/projects/renders/T41_R21/05_lane05_material_test.png\`，1,114,447 bytes，SHA-256 \`008c9b615101c55f2ea22edf1dc64e636810a011a90b2fd80b06520ba71e0723\`。
- 本次临时保留286个目标上下文对象、隐藏1307个对象，仅用于渲染；R21文件保存时完整站点对象均可见。
- 当前测试仍使用高位总览镜头，机器人/车辆在画面中偏小，不能判断细节；材质变化已应用，但写实效果仍需近景评估。此图不是最终展示，也未交用户验收。

本地报告：\`D:/software/blender/projects/reports/T41_R21_phase7_material_test.json\`，8,974 bytes，SHA-256 \`be696afeb5b01409425e226c693312b03176595f3f723ec7b5f44e032365d4a8\`。

## 下一步

R21 Phase 8：基于已保存R21副本，使用较低机位的三分之四近景镜头，同时呈现机器人正面、vehicle_01驾驶员侧车窗及两侧相邻收费亭。只调整临时相机并渲染短时预览，不改几何/材质、不覆盖R21模型。
