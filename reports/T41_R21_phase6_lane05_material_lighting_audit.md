# T41 R21 Phase 6：lane_05 PBR 材质与灯光只读审计

日期：2026-12-29

## 执行结果

- 脚本：\`scripts/T41_R21_phase6_lane05_material_lighting_audit.py\`，commit \`d1f4a2784da72ade9c6643429ca888e9599fec5d\`。
- Job：\`1b50c0912bfc\`，退出码0。
- 输入R18：6,997,616 bytes，SHA-256 \`e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d\`；源模型未修改。
- 审计对象：机器人149、vehicle_01 12、island_04/05 51、lane_05 8、道路33、canopy命名对象17。
- 目标对象共涉及125种材质、14个 Image Texture 节点；图像纹理主要用于机器人贴花/UI，车辆、收费亭、道路及雨棚相关材质没有图像纹理。

## 造成预览偏灰、偏平的具体原因

| 区域 | 当前参数/问题 | 判断 |
|---|---|---|
| 机器人 | 白色粉末喷涂 roughness 0.32、metallic 0.28、coat 0.18；屏幕玻璃 roughness 0.075、coat 0.48；14个图像纹理节点 | 当前PBR相对完整，优先保留 |
| 车辆车身 | roughness 0.55、metallic 0、coat 0、无纹理 | 缺少汽车漆的清漆层和金属反射 |
| 车辆车窗 | roughness 0.55、transmission未设置、alpha=1、无纹理 | 本质上是不透明/低透射表面，不像真实玻璃 |
| 收费亭玻璃 | roughness 0.55、transmission未设置、alpha=1 | 缺少真实玻璃透射和反射 |
| 车辆轮毂/饰件 | 多数 roughness 0.82、metallic 0 | 金属质感不足 |
| 道路/板块 | roughness 0.82，无纹理图或程序化凹凸 | 表面过于均匀，缺少混凝土/沥青微观变化 |
| 雨棚 | 大部分结构 roughness 0.82、metallic 0；屋面板 metallic 0.18 | 金属结构反射不足 |
| 环境照明 | Nishita世界环境强度0.08；现有4个大面积柔光灯1250/600/800/480W，另有1个1000W点光和Sun | 当前偏棚拍式，环境光弱，明暗层次不足 |

## 下一步

R21 Phase 7：从R18另存一份单车道样板模型，不覆盖R18。只为 vehicle_01 和 island_04/island_05 两侧收费亭复制材质数据块并调整汽车漆、透射玻璃、金属饰件、橡胶和灯具材质；机器人现有PBR保持不动。设置样板专用的平衡日光/环境照明，先做一次短时Cycles测试。

本阶段暂不修改共享道路/雨棚材质，也不触碰其他车道，避免样板尚未验收就影响全站。完整本地审计JSON：\`D:/software/blender/projects/reports/T41_R21_phase6_lane05_material_lighting_audit.json\`，189,022 bytes，SHA-256 \`7376921d317f8b02fb3acd366860aa500a1e0a5cb0205dd5fc20a726050b3bde\`。
