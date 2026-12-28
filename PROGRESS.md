# 当前项目断点（2026-12-28）
## 当前状态
Muse 暂停；已迁移至用户本地 Windows Blender，GitHub 是唯一开发资料真源。本地不建 Git 工作副本，不同步文档。
- 最后验收批次：T38_r4c3（屋面主体通过；整站尚未完成）。
- 本地基线：D:/software/blender/projects/T38_r4c3_canopy_roof_expanded.blend
- 大小：985266 bytes；SHA-256：cc7db6f910c72f9a3dd95280bf78ac79ab253e0387c840d002e82270088106c1
- 本地 Blender 5.3.1 成功只读打开，退出码0；784对象/745网格、62186个网格数据顶点（按 bpy.data.meshes 统计）、85材质、0个未打包外部文件图片。未与 Muse 原文件哈希独立对比。
- GitHub 没有该 Blend 本体；只保留用户本地成果及历史日志。不能仅依赖仓库恢复二进制。
## 已完成
T01-T37：参考准备、单车道及收费亭、车辆、收费设备精细化、基础道路材质。T38_r1-r3：八车道布局、48×52m道路及九座岛；T38_r4a-r4c3：九组主立柱、44m桁架/屋面扩展及88条锁边。
## V01 本地多视角渲染已完成，待视觉验收
- 本地 Blender 实际执行成功，退出码0；原始 Blend SHA-256 前后一致，原始隐藏网格0，未修改模型。
- 脚本 scripts/V01_render_existing_station.py，提交 dd9dd6a4c440c97a1a78f949c64c6ed1db7d8e34；Job 9064984d81ac。Cycles CPU，1200×720，8 samples，5张PNG。
- 输出目录 D:/software/blender/projects/renders/V01/。文件与校验见 shared/state.json。
- 当前唯一任务：用户视觉验收 V01，优先看正面和车道近景。AI 尚未直接查看本地PNG，不把文件生成等同于视觉通过。用户反馈后决定针对性优化，再进入 T39；不提前修改基线。
## 待处理（不提前标为完成）
1. T38_r4d1 已在 Muse 时代下发但无回传，暂停，待 V01 后视需要在 Windows 执行/合并；原脚本 shared/inbox_from_xiaoba/T38_r4d1/01_audit_canopy_followup_r4d1.py。
2. 复核右下弦杆不对称（差1.875m），扩展或调整后侧步道、收边/排水与连接件，避免不必要的重复审计。
3. T39 多车道设备集成及车道标线、方向与设备配置；T40 视觉和环境完善。
4. T41 GLB 导出回读；T42 浏览器交互；T43 成果包。
## 接管顺序
AGENTS.md → 本文件 → shared/state.json → REQUIREMENTS.md / DESIGN.md（按需）→ 当前脚本。历史依据：EXECUTION_LOG.md；历史预览及审计：shared/outbox_to_xiaoba/。
