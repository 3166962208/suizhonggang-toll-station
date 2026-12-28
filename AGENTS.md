# AI 接管规范（当前有效）
本仓库是绥中港收费站三维建模的唯一项目管理、需求、设计、脚本和进度来源。2026-12-28 起，执行环境由 Muse 切换为用户本地 Windows Blender，Muse 暂停。
## 新窗口接管
1. 先读本文件、PROGRESS.md、shared/state.json；随后按任务查阅 REQUIREMENTS.md、DESIGN.md、assets/references/manifest.json。历史细节才查 EXECUTION_LOG.md 和 shared/outbox_to_xiaoba/，不要每次通读全部历史。
2. 使用 GitHub 连接器读取和写入本仓库；使用已获用户授权的 Workstation MCP ping 检查本地连接。MCP 不可用则如实报告，禁止擅自改用其他电脑或 Muse。
3. 检查 PROGRESS.md 指定的本地模型是否存在、SHA-256 是否一致，确认 Blender 版本和当前批次。不得假定 GitHub 存有 Blend 二进制。
4. 优先执行唯一当前任务；如状态不一致，核对真实文件/执行报告，不凭空标记完成。用户最新明确要求优先。
## 环境及文件
- Blender: D:/software/blender/blender.exe，实测 5.3.1。
- 本地成果根目录: D:/software/blender/projects/。现有基线直接位于该目录；后续成果可按 models、renders、exports、web 分类，不移动或覆盖基线。
- 不在本地建立 Git 工作副本，不同步项目文档、日志或脚本库。脚本以 GitHub 提交为准，必要时使用临时文件或命令执行，完成后清理自己创建的临时文件；不删除用户文件。
- Workstation MCP 使用 PowerShell 调用 Blender CLI；命令实际完成后查询 job 状态和退出码。尊重本地批准机制。加载 Blend 使用 --disable-autoexec；无授权不访问无关目录、不修改系统配置、不上传本地二进制或私人信息。
- 仓库公开：禁止提交凭据、私人数据及未获许可的第三方素材本体。参考资料以来源链接、用途、哈希为主。
## 开发与验收
- 小八负责方案、代码、执行、验证与记录；用户负责方向及最终视觉确认。取消 Muse 时代每批 200 行的硬限制，按完整小功能划分，代码简洁，避免过度封装和无效重复审计。
- 先写完整可复现脚本到 GitHub，再运行已核对的版本；新建阶段模型，保留上一版。渲染失败不能覆盖已验证基线。
- 不把对象数量、退出码当成视觉质量。关键修改必须有几何/材质检查和真实渲染或实际交互验证；无法读取图像时明确说明，不得声称已视觉验收。
- 预览使用 Cycles CPU 作为已验证的安全默认；本地 GPU 能力尚未测定，只有实际验证后再调整。避免无必要的高采样或大规模重复复制。
- 每批结束更新 PROGRESS.md、shared/state.json 及 EXECUTION_LOG.md，记录脚本提交、输入/输出文件、SHA-256、执行状态、验收证据、遗留问题。GitHub 为唯一文档真源；本地保存模型及供用户查看的成果。
- 用户只要求看成果时，不改模型；不要未经确认把 A/B 分组定义为真实进出口，不把视觉模型描述为实测或结构施工设计。
