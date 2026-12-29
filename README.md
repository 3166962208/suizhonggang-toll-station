# 绥中港收费站三维建模项目

GitHub 是项目文档、脚本、设计、状态和执行记录的唯一真源。Blender 的 Blend、渲染图和导出成果保存在用户本地 Windows 工作站。

## 新窗口如何接续

用户只需要发送这一句话：

**读取 GitHub 仓库 \`3166962208/suizhonggang-toll-station\`，接续当前任务。**

AI 必须自行读取仓库中的接管规范和最新断点，不得要求用户重新粘贴历史对话、长提示词或项目摘要。

接管顺序：
1. \`AGENTS.md\`：长期规则、范围和接管方式。
2. \`PROGRESS.md\`：人类可读的最新进度及唯一下一任务。
3. \`shared/state.json\`：机器可读状态、路径、哈希和任务断点。
4. \`shared/PROTOCOL.md\`、\`SHORT_TASK_EXECUTION_POLICY.md\`：执行与恢复规则。
5. 只读取当前任务需要的计划、报告、脚本和参考资料；不通读全部历史。

## 当前项目范围

当前有效任务以用户最新明确要求和 \`shared/state.json\` 为准。T41 当前只制作一台白色自助缴费机器人本体；不做车道、车辆、收费亭、道路、雨棚或整站。机器人外观以用户提供的原始照片为依据，未经用户确认不进行场景集成。

## 核心入口

- [AI 接管规范](AGENTS.md)
- [当前进度](PROGRESS.md)
- [机器可读状态](shared/state.json)
- [GitHub 与本地执行协议](shared/PROTOCOL.md)
- [短任务执行规范](SHORT_TASK_EXECUTION_POLICY.md)
- [T41 当前整改计划](T41_R21_REALISM_REWORK_PLAN.md)
- [T41 机器人还原要求](T41_WHITE_TERMINAL_1TO1.md)
- [执行历史](EXECUTION_LOG.md)：仅在需要追查历史原因时查阅
