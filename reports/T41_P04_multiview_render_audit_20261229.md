# T41 白色自助缴费机器人 P04 多视角预览与中断接管记录

- 日期：2026-12-29
- 状态：**六视角渲染与照片差异矩阵已完成；另补充底视角检查，R01 未修改**
- 当前阶段：P04（全视角几何差异审计）
- 当前模型：\`D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend\`
- 模型大小：5,367,723 bytes
- 模型 SHA-256：\`2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076\`

## 1. 本轮完成的工作

1. 从独立机器人 Blend 启动 Blender 5.3.1。
2. 显式设置 Cycles GPU，并指定 CUDA；实际识别到 \`NVIDIA GeForce 940MX (Display)\`。
3. 使用脚本 \`scripts/T41_P04_robot_only_multiview_render.py\`，为每个视角临时创建相机、灯光和中性地面。
4. 分别渲染正面、背面、服务侧、标识侧、三分之四和顶部六张图。
5. 每个渲染 Job 均已结束，退出码为 0；文件大小和 SHA-256 已核验。
6. P04 脚本明确不保存 Blend（\`saved_blend=false\`），所以本轮没有修改 R01 机器人模型。

## 2. 六视角渲染产物

全部最终图片均为 768×1024、Cycles GPU/CUDA、16 samples。

| 视角 | 本地文件 | 大小 | SHA-256 | Job |
|---|---|---:|---|---|
| 正面 | \`renders/T41_robot_only/front_r01.png\` | 863,741 B | \`f0396c73b446e1bb526e30503fbc5e9f23d7737e2114ab2d1d059c193300a4f2\` | \`ce6f4c4e1524\` |
| 背面 | \`renders/T41_robot_only/rear_r01.png\` | 803,600 B | \`7059fc27bf1ca8e0f3f2e08cabaf9a3a8775f8277a7eb1b50f49168f8c5603c3\` | \`d9d3ebab3899\` |
| 服务侧 | \`renders/T41_robot_only/service_r01.png\` | 755,207 B | \`0c39abc934a619f54a90c8868b236ee2ea14563de8d33258fba0ff4e7786139e\` | \`0106b4de4a33\` |
| 标识侧 | \`renders/T41_robot_only/marking_r01.png\` | 839,973 B | \`865d47b42689c42633336d14024028e22939928e45cb2cbed2bf20a286cdfa6c\` | \`0cb5da216467\` |
| 三分之四 | \`renders/T41_robot_only/three_quarter_r01.png\` | 907,149 B | \`5103e10a174340cfd48f654725a156dc3a64938cba071387f05c768fa45760c6\` | \`ea02c1572b67\` |
| 顶部 | \`renders/T41_robot_only/top_r01.png\` | 695,091 B | \`3ed9780e1a19626c96ae4833c90fc16233964a3f2aa17dffa6c8c791df8ad39c\` | \`596d5096277c\` |

背面视图最初有一张 512×682 / 8 samples 的预览，随后已重新渲染并覆盖为表中 768×1024 / 16 samples 的最终文件。以上哈希对应最终文件。

每张图对应的机器报告位于：
\`D:/software/blender/projects/reports/T41_P04_<view>_render_r01.json\`

## 3. 渲染脚本与设备

- 脚本：\`scripts/T41_P04_robot_only_multiview_render.py\`
- 本地脚本：\`D:/software/blender/projects/scripts/T41_P04_robot_only_multiview_render.py\`
- 脚本大小：7,383 bytes
- 脚本 SHA-256：\`19ed5e3e4131cdef1484c72dc53f9d832d291459bb5e8370e11e295114e89cce\`
- Blender：5.3.1
- Render Engine：Cycles
- Device：GPU
- Compute Device：CUDA
- GPU：NVIDIA GeForce 940MX (Display)

日志中仍会看到 OptiX 初始化失败警告，原因是当前 NVIDIA 驱动版本较旧；但这不影响本轮 CUDA 路径，六个视角的报告均明确记录了 CUDA GPU 渲染成功。不要把 OptiX 警告误判成 CUDA 渲染失败。

## 4. 初步画面检查（不是验收结论）

已实际查看正面、背面、服务侧、标识侧和三分之四预览：

- 正面：能辨认上下两组屏幕和对应交互模块；需要进一步对照照片10核对屏幕比例、边框深度、卡槽/读卡/扫码模块间距、标签和表面层次。
- 背面：上下两块检修门已表现出来；需要对照照片11核对门板分割、门缝、把手、铰链的数量、形状、尺寸和相对位置。
- 服务侧：可见大面积深灰检修门和门框；需要对照照片12核对门框宽度、门板边缘、铰链/把手及蓝色竖向灯带的长度、位置和发光表现。
- 标识侧：可见格栅、下方深色小窗、竖排文字、红色反光条和方向箭头；需要对照照片13核对每项的真实尺寸、数量、位置和方向。
- 三分之四：可以同时看到正面交互区和标识侧，有利于检查两侧结构连接、机箱整体比例和顶灯/底座/线缆关系。
- 顶部：已生成检查图，但还未完成与实拍照片的尺寸/构造逐项核对。

当前渲染只能证明模型可以被正常展示，不能证明结构已 1:1 还原。画面中部分面板仍显得较平整、边缘层次和微小五金细节需要结合原照片确认；不要仅凭主观审美直接增加细节。

## 5. 原始照片证据

当前本地照片清单为 20 张；其中白色机器人直接参考照片只有 4 张：

- \`10_white_terminal_front.jpg\`：正面。
- \`11_white_terminal_rear.webp\`：背面。
- \`12_white_terminal_side_door.webp\`：服务侧门及蓝色竖向灯带。
- \`13_white_terminal_side_marking.jpg\`：标识侧格栅、竖排“自助缴费”、方向箭头、红色反光条、底部线缆。

用户曾提到总计 21 张，但第 21 张在当前本地目录和 CSV manifest 中未找到。不得臆测第 21 张内容，也不得拿网络图或橙色 ATS 终端照片替代白色机器人证据。

## 6. 当前尚未完成的工作

1. **P04 还没有完成。** 六张渲染图已生成，但尚未形成“照片—模型对象—差异—优先级—修正建议”的正式差异矩阵。
2. 尚缺机器人底部视角检查图；如果照片/线缆结构需要从底部核验，再补底视图。当前六张图中包含顶部，不包含底部。
3. 需要逐张打开原始照片10–13，与对应渲染图并排比较，避免仅凭记忆或模型当前外观判断。
4. 需要定位模型对象名称，形成可执行的差异清单；先处理照片能明确证明的几何偏差。
5. 在差异矩阵完成前，不要开始大范围几何精修，也不要覆盖 R01。

## 7. 文件保护和范围约束

- R18 全站源模型保持只读。
- R01 是当前机器人单体工作基线；本轮 P04 仅创建临时渲染辅助对象并渲染，没有保存 Blend。
- 本轮 R01 SHA-256 前后保持为：\`2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076\`。
- 当前始终只制作一台白色自助缴费机器人，不建车道、车辆、收费亭或整站环境。
- 用户尚未验收模型；不得把“渲染完成”写成“模型完成”或“1:1通过”。
- 原计划 R21 Phase 16 是驾驶员车窗/车道交互诊断，已经被机器人单体任务取代，禁止执行。

## 8. 下一步唯一任务

**P04 已完成。** 唯一下一任务是 R02：从 R01 创建独立副本，只调整 `T41_R5_marking_red_reflector` 的 Z 向长度/垂直范围（照片比例估算目标长度 0.50–0.60 m，中心 Z 约 0.70 m），保留 R01，不改其他几何或材质。建模与标识侧近景渲染分开执行。


## 9. 补充底视角检查

- 脚本：`scripts/T41_P04_robot_only_bottom_render.py`；GitHub commit `f747092e6ffb1a8d7e4bf2b54ae0c5e9deb282f9`；本地 SHA-256 `a3d8e57105690acb8b5d0b4442dbd1d0d783853ff5ba18df62df0a1ff56845fa`。
- Job `57a5ecc1a6f0`，exit_code=0；Cycles GPU/CUDA，768×1024，16 samples，14.93 秒。
- `bottom_audit_r01.png`：740,285 bytes，SHA-256 `86d0866d1e5af2cad53df3085286777094340263ed060c158c10d0adf9fa53a8`；未加地面、未保存 Blend。
- 只确认现有电缆环的底部形态；没有底面实拍证据，不推断或添加其他结构。R01 SHA-256 保持不变。
