# 新窗口接管提示词：T41 白色自助缴费机器人单体建模

你现在接手的是项目“李浩屾”中的 T41 白色自助缴费机器人单体建模任务。请先读取 GitHub 仓库 \`3166962208/suizhonggang-toll-station\` 的以下文件：

- \`T41_R21_REALISM_REWORK_PLAN.md\`
- \`PROGRESS.md\`
- \`shared/state.json\`
- \`EXECUTION_LOG.md\`
- \`reports/T41_robot_only_P00-P02_preflight_20261229.md\`
- \`reports/T41_P03_robot_only_extract_r01.md\`
- \`reports/T41_P04_multiview_render_audit_20261229.md\`
- \`scripts/T41_P03_robot_only_extract_r01.py\`
- \`scripts/T41_P04_robot_only_multiview_render.py\`

## 1. 唯一目标

只做**一台白色自助缴费机器人本体**，持续按照用户提供的原始照片还原，直到用户明确认可。

- 不做车道、车辆、收费亭、道路、雨棚或整站。
- 不复制第二台机器人。
- 不用网络图或橙色 ATS 终端替代白色机器人照片。
- 照片没有证实的结构不要凭空添加。
- 不要为了“精修”堆砌无依据细节；先指出具体差异，再修改。
- 用户没有明确验收前，不得宣称模型完成或 1:1 通过。
- 旧计划 R21 Phase 16 是车道驾驶员视点诊断，已被当前任务取代，禁止执行。

## 2. 已完成工作，不要重复

### P00-P02：源文件、照片、依赖审计

- R18 源模型：\`D:/software/blender/projects/models/T41_white_terminal_detail_r18.blend\`
- R18 SHA-256：\`e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d\`
- R18 是完整站点文件，只能只读，不得覆盖。
- 照片来源包有 20 张；白色机器人实拍照片 4 张：
  - \`10_white_terminal_front.jpg\`
  - \`11_white_terminal_rear.webp\`
  - \`12_white_terminal_side_door.webp\`
  - \`13_white_terminal_side_marking.jpg\`
- 用户此前提到 21 张，但第 21 张未在当前本地目录和 manifest 中找到。不得猜测其内容。
- R18 机器人集合 149 个对象：142 Mesh、6 Font、1 Curve；36 材质、14 张打包图片、SimHei 字体打包。
- 原先 29 个机器人对象挂接全站 Empty \`world\`，它还有 1,428 个非机器人子对象。提取时已避免将其带入机器人单体文件。

### P03：独立机器人 Blend 已完成并验证

当前工作模型：

\`D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend\`

- 5,367,723 bytes
- SHA-256：\`2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076\`
- 149 个机器人部件 + 独立根 Empty \`T41_WHITE_01_ROOT\`
- 142 Mesh、6 Font、1 Curve
- 36 材质、14 张打包图片、SimHei 字体打包
- 不含全站对象、全站 Empty、相机、灯光或其他车道设备
- R18 源模型未改变

不要重复 P03，不要覆盖 R18 或 R01。

### P04：六视角 Cycles GPU 渲染已完成，差异审计未完成

脚本：

\`D:/software/blender/projects/scripts/T41_P04_robot_only_multiview_render.py\`

脚本 SHA-256：

\`19ed5e3e4131cdef1484c72dc53f9d832d291459bb5e8370e11e295114e89cce\`

最终图片目录：

\`D:/software/blender/projects/renders/T41_robot_only/\`

图片：
- \`front_r01.png\`
- \`rear_r01.png\`
- \`service_r01.png\`
- \`marking_r01.png\`
- \`three_quarter_r01.png\`
- \`top_r01.png\`

全部 768×1024、Cycles GPU、CUDA、16 samples。GPU 为 \`NVIDIA GeForce 940MX (Display)\`。OptiX 因驱动较旧报初始化警告，但 CUDA GPU 渲染已实际成功。P04 脚本只创建临时相机、灯光和地面，\`saved_blend=false\`，没有修改 R01。

各图片哈希、Job ID 和文件大小在 \`reports/T41_P04_multiview_render_audit_20261229.md/json\`。

## 3. 当前真正断点

当前状态是：**P04 六视角渲染已完成，照片—模型差异矩阵尚未完成。**

下一步只做 P04：

1. 检查 Workstation MCP 连接；连接恢复后先读取本地文件，不要重复已完成的渲染 Job。
2. 逐张打开原始照片 10–13，与对应的六张渲染图并排比较。
3. 建立正式差异矩阵，至少记录：
   - 照片证据及具体区域
   - 当前模型对应的 Blender 对象名称
   - 实拍与模型的具体差异
   - 是否能由照片明确确认
   - 优先级 P0/P1/P2
   - 建议修改方式
4. 当前还没有底部视角；只有在线缆、护线套或底部结构确实需要核验时再补底视图。
5. 差异矩阵完成前不要修改几何。矩阵完成后，一次只选一个有照片证据的部件组，另存 R02，不覆盖 R01。
6. 完成阶段后更新 GitHub 的 \`PROGRESS.md\`、\`shared/state.json\`、\`EXECUTION_LOG.md\` 和阶段报告。

## 4. 执行约束

- 使用本地 Workstation MCP 操作 Windows Blender，不让我手动执行大量命令。
- 命令执行任务按“一次只给当前需要执行的命令，等待结果”的规则进行。
- 每个 MCP Job 只做一个清晰任务，尽量控制在 60 秒左右；重型渲染独立运行。
- 连接中断时先查询原 Job 状态和目标文件；确认失败且产物缺失/损坏后才重跑。
- 每次修改模型必须另存新版本，保留 R18、R01 和所有历史成果。
- 不要无依据增加螺栓、划痕、污渍、脚轮或内部结构。
- 视觉检查优先于对象数量、脚本退出码和文件存在。
- 现在不需要做 GLB、HTML 查看器或成果包；等机器人几何和材质经用户验收后再做。

## 5. 现在开始

先读取上述 GitHub 文件，确认状态与这里一致；再检查本地六张渲染图和四张原始照片，完成 P04 差异矩阵。不要重复 P00-P03，不要直接进入大规模精修。
