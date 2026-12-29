# 绥中港收费站三维建模项目

GitHub是项目文档、需求、方案、脚本、状态和执行记录的唯一真源。Blend、渲染图和导出成果保存在用户本地Windows工作站。

## 新窗口如何接续

用户只需要发送：

**读取 GitHub 仓库 `3166962208/suizhonggang-toll-station`，接续当前任务。**

AI必须自行读取仓库中的接管规范和最新断点，不要求用户重复粘贴历史对话或项目摘要。

接管顺序：
1. `AGENTS.md`
2. `PROGRESS.md`
3. `shared/state.json`
4. `T41_EXTERNAL_ASSEMBLY_COMPLETION_RULES.md`
5. `T41_R21_REALISM_REWORK_PLAN.md`、`T41_WHITE_TERMINAL_1TO1.md)
6. `shared/PROTOCOL.md)、`SHORT_TASK_EXECUTION_POLICY.md)
7. 只读取当前总成需要的报告、脚本和参考资料。

## 当前有效项目目标

当前只制作**一台白色自助缴费机器人的外部高保真模型**。机器人内部结构全部不做；车道、车辆、收费亭、收费岛、道路、雨棚和整站均不属于当前任务。

采用总成逐项完整交付：一个外部总成完成几何、细节、材质/贴图、Cycles高质量渲染和用户验收；用户明确认可后锁定，再进入下一个总成。当前总成未验收前，不得开始下一个。不能先完成所有灰模，再统一做材质和渲染。

当前基线R04；新规则下尚无总成通过用户验收；当前唯一下一任务A01主体外壳总成。具体边界、顺序和验收规则见 [外部总成完成规则](T41_EXTERNAL_ASSEMBLY_COMPLETION_RULES.md)。

## 核心入口

- [AI接管规范](AGENTS.md)
- [当前进度](PROGRESS.md)
- [机器可读状态](shared/state.json)
- [外部总成完成规则](T41_EXTERNAL_ASSEMBLY_COMPLETION_RULES.md)
- [T41外部总成精修计划](T41_R21_REALISM_REWORK_PLAN.md)
- [机器人外观还原要求](T41_WHITE_TERMINAL_1TO1.md)
- [GitHub与本地执行协议](shared/PROTOCOL.md)
- [短任务执行规范](SHORT_TASK_EXECUTION_POLICY.md)
- [执行历史](EXECUTION_LOG.md)：仅在需要追查历史原因时查阅
