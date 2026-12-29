# T41 R21 Phase 14：道路/雨棚逐面局部性审计

## 执行结果

- 脚本：\`scripts/T41_R21_phase14_face_locality_audit.py\`，commit \`d643682346314851755b326fb242fdae03953e33\`。
- Job：\`807e8352e792\`，退出码0；只读审计R21b，模型未修改。
- lane_05净宽范围X[-4.3,-0.75]，纵向Y[-42,1.245]。

## 道路板块

- 25个road slab，共330个polygon。
- 完全落在lane_05范围内的面：**0**。
- 与lane_05相交但跨越车道边界的面：20。
- 结论：不能对现有板块做逐面局部赋材质，也不能直接修改整个板块对象；否则会影响其他车道。

## 雨棚结构

17个对象共22,324面。排除全站站名标识、全宽屋面板和全局立柱后，有220个结构面可以安全地只为lane_05分配材质：

| 对象 | lane_05局部面数 |
|---|---:|
| standing_seam | 72 |
| fascia_joint | 24 |
| diagonal | 28 |
| vertical | 56 |
| cross_chord | 2 |
| cross_brace | 38 |
| **合计** | **220** |

另有1,434个station_sign面虽然投影进入lane_05范围，但属于跨车道站名标识，不能单独修改；letter_support 12面也暂不动。全宽roof_panel只有4面，不能局部赋材质。全局立柱及柱脚没有面落在目标车道净宽内。

## 目标车辆/收费亭Modifier

- vehicle_01：12个对象，0个已有Modifier。
- island_04/island_05：42个Mesh对象，0个已有Modifier。
- 所有目标Mesh data users=1，后续几何修改不会误伤其他车道的共享Mesh数据。

车辆车身目前56顶点/108面，收费亭壳体各8顶点/12面；适合先用小幅Bevel和Weighted Normal改善边缘高光，不做大规模无依据重建。

完整本地审计JSON：\`D:/software/blender/projects/reports/T41_R21_phase14_face_locality_audit.json\`，1,844,916 bytes，SHA-256 \`8d540d09ad76cc0d4e4de0ba7515604f6508bba28d13d678196776c8733034bf\`。

## 下一步

R21 Phase 15：从R21b另存R21c。只给vehicle_01车身、island_04/05收费亭壳体/屋顶/门板添加克制的Bevel + Weighted Normal；只给上述220个lane_05局部雨棚结构面分配新的金属材质。道路板块/道路主体面及其他车道不动。完成后做一次短时Cycles预览。
