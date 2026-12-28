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
## 唯一下一任务：V01 本地多视角视觉验收
- 不修改或保存基线 Blend。先核实连接与文件哈希。
- 用 Cycles CPU 从 Y负方向、Y正方向、侧面、斜俯视及参考车道近景渲染。前后方向仅用坐标命名，不确认出入口。真实整站预览不隐藏设备；必要的结构检查另做。
- 输出本地 PNG（建议 renders/V01/），保存脚本与结果记录在 GitHub。先给用户查看，按实景差异确认调整方向；尚未执行 V01。
## 待处理（不提前标为完成）
1. T38_r4d1 已在 Muse 时代下发但无回传，暂停，待 V01 后视需要在 Windows 执行/合并；原脚本 shared/inbox_from_xiaoba/T38_r4d1/01_audit_canopy_followup_r4d1.py。
2. 复核右下弦杆不对称（差1.875m），扩展或调整后侧步道、收边/排水与连接件，避免不必要的重复审计。
3. T39 多车道设备集成及车道标线、方向与设备配置；T40 视觉和环境完善。
4. T41 GLB 导出回读；T42 浏览器交互；T43 成果包。
## 接管顺序
AGENTS.md → 本文件 → shared/state.json → REQUIREMENTS.md / DESIGN.md（按需）→ 当前脚本。历史依据：EXECUTION_LOG.md；历史预览及审计：shared/outbox_to_xiaoba/。
