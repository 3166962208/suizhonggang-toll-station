# 绥中港收费站三维建模
GitHub 是唯一项目资料与开发记录真源；2026-12-28 起使用本地 Windows Blender + Workstation MCP 执行，Muse 暂停。本地仅保存模型、渲染、导出等查看/交付成果，不建立 Git 工作副本或重复维护文档。
## 接管入口
- [AGENTS.md](AGENTS.md)：AI 接管规范与执行约束。
- [PROGRESS.md](PROGRESS.md)：当前断点、基线及唯一下一任务。
- [REQUIREMENTS.md](REQUIREMENTS.md)：项目需求、视觉及交付验收。
- [DESIGN.md](DESIGN.md)：坐标、尺寸、建模设计及参考入口。
- [shared/state.json](shared/state.json)：机器可读断点。
- [EXECUTION_LOG.md](EXECUTION_LOG.md)：历史执行记录，按需查阅。
- [shared/PROTOCOL.md](shared/PROTOCOL.md)：GitHub 与本地执行协议。
- [assets/references/manifest.json](assets/references/manifest.json)：参考来源及历史验证哈希。
## 路线
T38_r4c3 已完成屋面主体；当前 V01 为现有模型多视角视觉验收。之后按实际效果处理 T38 遗留结构及 T39 多车道设备、T40 场景视觉、T41 GLB、T42 浏览器交互页、T43 成果包。
## 文件管理
- scripts/ 与 shared/inbox_from_xiaoba/：可复现脚本及历史批次；shared/outbox_to_xiaoba/ 和 logs/：历史结果及验证记录。
- 本地成果根目录 D:/software/blender/projects/，当前模型文件见 PROGRESS.md。不向公开仓库上传未获许可的素材本体、凭据或私人数据；模型二进制仅本地保存，关键版本另备份建议由用户决定。
- 旧版 Muse 记录保留在 Git 历史及执行日志；其中 Linux 路径、200行上限和下发状态不再是当前运行规范。
