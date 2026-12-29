# T41 R18 Phase 1：机器人底座与落地结构只读盘点

日期：2026-12-29

## 审计范围

只读打开 R16 Blender 源模型，检查白色机器人集合中的 base / foot / caster / wheel / plinth / skirt / support / bottom / beacon / screw 等命名对象及其世界坐标包围盒。未修改或保存模型。

- 源模型：models/T41_white_terminal_detail_r16.blend
- SHA-256：ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28
- 机器人集合：146 objects

## 盘点结果

- base 命中2个对象：
  - T41_WHITE_01_black_base：0.925 × 0.745 × 0.150m，世界 Z 范围0.330–0.480m，材质为橡胶底座。
  - T41_WHITE_01_beacon_base：0.150 × 0.150 × 0.050m，属于顶部警示灯底座，不是机器人的落地底座。
- caster：0个对象。
- wheel：0个对象。
- plinth / skirt / mount / level / support / bottom：均未找到独立对象。
- foot 关键词命中的是两个 QR footer 贴图对象，不是物理支脚。
- 螺钉对象8个；顶部警示灯相关对象2个，LED相关对象2个。

## 当前判断

现有机器人以黑色橡胶底座直接落地，模型中没有脚轮或独立支脚。不能仅因模型里没有 caster/wheel 就补建；必须先从用户提供的正面、背面、服务侧、标识侧照片确认底部是否能看到脚轮、调平脚、固定螺栓或额外底座结构。

本阶段没有几何修改，R16 源模型哈希保持不变。下一步仅做照片底部轮廓对照；若照片不能证明存在某种结构，则不添加。
