# T41 R20 Phase 1C：高对比度车道/道路顶视核验

- 输入模型 R18，SHA-256 \`e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d\`；未修改/保存。
- 脚本：\`scripts/T41_R20_phase1C_lane_road_colorcheck.py\`，commit \`725886c50184d7a66b4e87d6bb7e64199a98cc19\`。
- Job：\`41bce1c65e3c\`，退出码0；Blender Workbench，1600×900，约5秒；72个对象参与诊断渲染。
- 图像：\`D:/software/blender/projects/renders/T41_r20_audit/02_lane_road_colorcheck.png\`，984,016 bytes，SHA-256 \`0024c7829edb0ddabf067f498fb261a46e5a2a663748bbe6af2a0e7d0bb881b0\`。
- 使用临时对象颜色区分道路面、板块、虚线、箭头、chevron等；没有修改材质数据，也没有保存 Blend。

## 视觉核验结果

1. 顶视图可辨认10条车道：上侧5条为绿色方向箭头，下侧5条为红橙色 speed chevron。
2. 可见9条内部车道分隔虚线及一条纵向黄色中心线。
3. 五条 chevron 车道还带有重复的限速/柔性柱/反光件对象。
4. 中部收费广场道路明显比两端接线道路更宽，并以渐变收口连接。
5. 中部可见矩形板块/铺装网格。两块道路面包围盒重叠的问题仍需检查真实多边形轮廓，不能仅凭顶视颜色图判定为缺陷。

## 结论

10条车道及主要标线布局在结构和顶视图中均可辨认。本阶段未发现足以直接修改的明确车道缺失；模型未修改。下一短任务只检查两块 road surface、伸缩缝和25块 road slab 的实际多边形空间关系，确认是否存在不必要的共面重叠。
