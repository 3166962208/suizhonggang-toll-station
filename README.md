# 绥中港收费站三维建模
GitHub 是唯一项目资料与开发记录真源；2026-12-28 起使用本地 Windows Blender + Workstation MCP 执行，Muse 暂停。本地仅保存模型、渲染、导出等查看/交付成果，不建立 Git 工作副本或重复维护文档。
## 接管入口
- [AGENTS.md](AGENTS.md)：AI 接管规范与执行约束。
- [PROGRESS.md](PROGRESS.md)：当前断点、基线及唯一下一任务。
- [T41_WHITE_TERMINAL_1TO1.md](T41_WHITE_TERMINAL_1TO1.md)：T41 白色自助缴费机器人 1:1 还原要求。
- T40 可编辑工作基线：本地 `D:/software/blender/projects/_T40_source/T40/T40_imported_base.blend`（由 T40 GLB 导入 Blender 5.3.1 生成；原始 GLB 与交付包保持不变）。
- T41 R1 工作副本：本地 `D:/software/blender/projects/models/T41_white_terminal_geometry_r1.blend`；完成机器人朝向校正。
- T41 R2 历史工作副本：本地 `D:/software/blender/projects/models/T41_white_terminal_geometry_r2.blend`；完成服务侧检修门和前部细节修正。
- T41 R3 历史工作副本：本地 `D:/software/blender/projects/models/T41_white_terminal_geometry_r3.blend`；完成正面斜向箭头通风孔和用户照片品牌贴图。
- T41 R4 历史工作副本：本地 `D:/software/blender/projects/models/T41_white_terminal_geometry_r4.blend`；重建上下屏幕和两组投卡/ETC/二维码功能区，仍未通过 1:1 几何验收。
- [T41 R1 几何脚本](scripts/T41_white_terminal_geometry_r1.py)；[T41 R2 照片驱动几何修正脚本](scripts/T41_white_terminal_geometry_r2.py)；[T41 R3 通风孔与品牌贴图脚本](scripts/T41_white_terminal_geometry_r3.py)；[T41 R4 正面功能区重建脚本](scripts/T41_white_terminal_geometry_r4.py)。
- [REQUIREMENTS.md](REQUIREMENTS.md)：项目需求、视觉及交付验收。
- [DESIGN.md](DESIGN.md)：坐标、尺寸、建模设计及参考入口。
- [shared/state.json](shared/state.json)：机器可读断点。
- [EXECUTION_LOG.md](EXECUTION_LOG.md)：历史执行记录，按需查阅。
- [shared/PROTOCOL.md](shared/PROTOCOL.md)：GitHub 与本地执行协议。
- [SHORT_TASK_EXECUTION_POLICY.md](SHORT_TASK_EXECUTION_POLICY.md)：强制短任务执行规范，规定单 Job 单阶段、断连恢复和新对话接管顺序。
- [assets/references/manifest.json](assets/references/manifest.json)：参考来源及历史验证哈希。
## 当前路线（以用户最新确认优先）
T38_r4c3 屋面主体保留为当前结构基线。用户已将当前 T41 明确调整为白色自助缴费机器人 1:1 还原：完整保留所有车道、道路、收费岛和收费站大棚，只清理非目标车道多余设备，集中精力完成一条目标车道的机器人。机器人位于车道左侧，正面朝向车道并正对司机窗口，外观和配色严格依据项目实物照片。先完成几何结构验收，再做材质、灯光和渲染；旧路线中的 T41 GLB 导出顺延。详见 T41_WHITE_TERMINAL_1TO1.md。
## 文件管理
- scripts/ 与 shared/inbox_from_xiaoba/：可复现脚本及历史批次；shared/outbox_to_xiaoba/ 和 logs/：历史结果及验证记录。
- 本地成果根目录 D:/software/blender/projects/，当前模型文件见 PROGRESS.md。不向公开仓库上传未获许可的素材本体、凭据或私人数据；模型二进制仅本地保存，关键版本另备份建议由用户决定。
- 旧版 Muse 记录保留在 Git 历史及执行日志；其中 Linux 路径、200行上限和下发状态不再是当前运行规范。

- T41 R5 当前候选工作副本：D:/software/blender/projects/models/T41_white_terminal_geometry_r5.blend；[R5 几何修正脚本](scripts/T41_white_terminal_geometry_r5.py)。尚未通过1:1验收，详见 PROGRESS.md。
