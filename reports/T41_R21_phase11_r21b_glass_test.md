# T41 R21 Phase 11：R21b驾驶员侧玻璃优化

## 执行结果

- 脚本：\`scripts/T41_R21_phase11_r21b_clear_glass.py\`，commit \`e1fa308a26825be0e1af71a570d85f2f4df18d61\`。
- Job：\`e2a4b356f123\`，退出码0，渲染100.89秒。
- 从R21另存R21b：\`D:/software/blender/projects/models/T41_lane05_prototype_r21b.blend\`，7,026,943 bytes，SHA-256 \`e5c26232adaca15fff22d673bd76ff46c2e1c6d3023de7dca00955c77d134d82\`。
- R21原模型未修改；R18原始基线也未修改。
- R21b保留完整站点和全部10条车道，场景1,594 objects。

## 玻璃调整

仅修改vehicle_01目标车窗材质：
- Base Color：0.58 / 0.72 / 0.78
- Roughness：0.022
- IOR：1.46
- Transmission Weight：0.98
- Coat Weight：0.08

## 驾驶员眼点渲染

- 相机：(-3.1,-7.7,1.45)m，目标(-4.63,-7.25,1.55)m，20mm。
- Cycles GPU / 1200×900 / 24 samples / denoise，耗时100.89秒。
- 输出：\`D:/software/blender/projects/renders/T41_R21/09_lane05_driver_eye_clear_glass.png\`，1,317,693 bytes，SHA-256 \`788acc0bcf7c3b6feded86491ae2d065c20280505244d1589d8e5394a6418141\`。
- 机器人操作面透过车窗更清楚，蓝雾明显减轻；右侧仍有黑色窗框侵入，但不再遮挡主要操作面。
- 本次仅为驾驶员交互细节图，尚不是完整单车道最终展示，也未交用户验收。

## 下一步

R21 Phase 12：基于R21b生成一张完整单车道总览成片，使用较低的三分之四视角，画面包含车道、车辆、白色机器人、两侧收费亭和雨棚环境。采用最终质量Cycles参数；驾驶员眼点图作为交互细节图配套展示。仍只做lane_05，不向其他车道铺开。
