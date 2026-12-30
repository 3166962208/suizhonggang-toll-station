# 当前项目断点（2026-12-30，T41外部总成工作流 v3.0）

## 最新有效状态（本节、shared/state.json及外部总成规则优先）

- **当前目标：** 只制作一台白色自助缴费机器人的完整外部高保真模型。机器人内部结构全部不做。
- **明确不做：** 内部骨架、隐藏支架、PCB、电源、控制器、内部线束、读卡/发卡/打印设备内部机械、风扇风道、检修门后设备；不做车道、车辆、收费亭、收费岛、道路、雨棚、整站或其他设备。
- **工作方式：** 一个外部总成彻底完成几何、细节、最终材质/贴图、装配适配、实际Cycles高质量渲染和用户验收；用户明确认可后锁定，才开始下一个总成。不得先把所有总成做成灰模再统一渲染。
- **当前模型：** `D:/software/blender/projects/models/T41_white_terminal_standalone_A01_r06.blend`，5,369,498 bytes，SHA-256 `3447093c8e4090481cf6b4f59b88366ea3613511fe03e7cca71d0faf3b18a57b`；A01候选，未锁定。
- **基线保护：** R01–R04保留；R04原始SHA-256 `7ddf1ea3b6033e2444d4d32762a57e57bc2ebfe06579b6a53fb704bf7ebf001a`核验不变，R05候选也保留。
- **新规则下验收状态：** A01 R06视觉验收不通过：模型有明显CG/模型感，材料质感不足。R06保留为失败候选，不覆盖；A01进入R07写实度返工，已锁定总成仍为0。
- **唯一下一任务：** 等待李总打开本地R02上部交互区实物对照HTML并验收；保护已验收上屏幕，不继续建模，不启动正式A02/A03。
- **P00–P08：** 历史审计和几何修正已完成（旧P08为背面/服务侧照片审查，状态记录为完成），可复用其照片证据、对象清单和报告；但旧P08没有完成新规则要求的总成材质、Cycles高质量渲染和用户验收；这些历史阶段均不等于新规则下的总成验收。
- **旧任务处理：** 旧P08“背面与服务侧宽泛审查”及P09–P13独立阶段安排已被新工作流取代，不得按旧next_action执行。
- **P04反光条估算：** P04的0.50–0.60m估算已被P07全高照片对照推翻；R04当前长度0.273m，以P07报告为准。
- **当前执行环境：** 用户本地Windows工作站，通过Workstation MCP运行Blender 5.3.1；Muse已暂停。GitHub存放文档/脚本/报告，Blend和渲染成果保存在本地。
- **物理尺寸边界：** 缺少厂家尺寸图或现场测量时，只能按照片比例还原，不宣称物理1:1实测通过。

## 2026-12-30 上部交互区 R02 样件交付，等待李总验收

- 上部交互区R02独立样件 `models/T41_upper_interaction_sample_r02.blend`，5,427,277 bytes，SHA-256 `4ffd2f6c9c252a912da3d1d2dd8a14631ece7c8e510d3a9dad6f0ba8f12d6bf4`。独立重开Job `1edfb3770dd2` exit 0，110个非目标对象签名一致，已验收上部屏幕R04保护通过。
- 实际Cycles GPU 64 samples：局部1300×1000，Job `c113f2cbb122` exit 0，212.04秒；安装正面900×1200，Job `7ed5858b53d6` exit 0，104.04秒。双图缩略审查Job `b88bc80fe33f` exit 0，达到样件提交门槛，金属表面、ETC窗口及小字仍有差异。二维码为非功能图案，绝对尺寸未实测。
- 本地离线验收页：`D:/software/blender/projects/renders/T41_upper_interaction_sample_r02/T41_upper_interaction_sample_r02_review.html`，4,098,792 bytes，SHA-256 `842a2c04e5ab9ab9ca5c01eb4e5cf9c78106f825101b9635bcf7f5b81ba3201a`。生成Job `5b1971fdd128` exit 0，独立校验Job `2a2754766b5f` exit 0，四处内嵌图片哈希匹配，已锁定屏幕哈希匹配，Blender进程0。未进行浏览器实际打开测试。
- 页面使用本地原始照片10及投卡区裁切，最新聊天特写用于建模与内审，未复制至工作站。最终报告：[T41_upper_interaction_sample_r02_final_review.json](reports/T41_upper_interaction_sample_r02_final_review.json)。
- **等待李总视觉验收**，不继续建模、不启动正式A02/A03，A01外壳仍暂停。

## 2026-12-30 上部交互区独立样件R01（李总指定优先）

- 李总本轮指定上传的交互区域特写优先：临时车牌标牌、黑色外框、投卡区、ETC区、电子发票扫码区；暂停A01外壳返工，不启动正式A02/A03，不修改下部重复模块。上屏幕R04已验收，保持不变。
- 计划 [T41_UPPER_INTERACTION_SAMPLE_R01_PLAN.md](T41_UPPER_INTERACTION_SAMPLE_R01_PLAN.md)。以已验收上屏幕R04为输入另存，Job `a0cec69d83dc` exit 0，`models/T41_upper_interaction_sample_r01.blend`，5,444,728 bytes，SHA-256 `fc2c763bcba2c50ba7570f7308ac55a0d243156760a5a7812c69b9f014ef929c`，建模时110个非目标资产对象签名一致。
- 建模报告 `reports/T41_upper_interaction_sample_r01_build.json`。二维码沿用既有视觉图案，未验证实际发票功能；尺寸按照片估算。待独立重开校验、局部渲染内审及用户验收。

- 独立校验Job `5d512efe6677` exit 0，110个非目标对象一致（包括已验收屏幕四对象）；48个新目标对象，源模型及新模型哈希匹配。报告 `reports/T41_upper_interaction_sample_r01_verify.json`。

- R01近景Job `8456be82bd36` exit 0，850×650/32 samples，43.98秒；实际缩略图Job `ab96c50b0655`。三列结构齐全，但照片宽高约1.8、模型约1.49，QR图案粗、面板偏蓝灰；内审不通过，保留R01，R02局部校正。报告 `reports/T41_upper_interaction_sample_r01_preview_review.json`。

- R02校正建模Job `8cb74e251805` exit 0，模型5,427,277 bytes、SHA-256 `4ffd2f6c9c252a912da3d1d2dd8a14631ece7c8e510d3a9dad6f0ba8f12d6bf4`；外框宽高比1.81、投卡口及面板色调调整，密集非功能二维码图案。110个非目标对象签名一致。报告 `reports/T41_upper_interaction_sample_r02_build.json`，待独立重开及内审。

## 2026-12-30 李总验收通过上部屏幕R04样件

- 李总明确反馈：“屏幕验收通过，下一个是什么”。上部屏幕R04独立样件视觉验收通过并锁定，保留原模型、渲染和验收页，不重复建模。
- 验收报告：[上部屏幕R04用户验收](reports/T41_upper_screen_sample_r04_user_acceptance_20261230.json)；模型SHA-256 `fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227`。
- 此次仅为上屏幕样件验收，A01主体外壳R06仍未通过，正式A02未开始；总成已验收数量仍为0。
- 下一任务：返回A01 R07主体外壳写实度返工。后续使用独立副本，保持已验收上屏幕外观和安装关系，先核对照片，再处理外壳材质、边缘、拼缝及环境反射，局部预览内审后提交A01验收。
- 本次只记录用户验收及下一任务，未启动建模或渲染。

## 2026-12-30 上部屏幕 R04 样件交付（历史记录）

- 上屏幕独立样件R04（非A02）：`models/T41_upper_screen_sample_r04.blend`，5,413,584 bytes，SHA-256 `fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227`。独立重开校验144个非目标对象签名一致；机器人R04/R05/R06及样件R01–R03哈希匹配。
- Cycles GPU 64 samples：安装正面900×1200，Job `4aff4428b3d7` exit 0；局部1200×900，Job `78af18ce5ca7` exit 0。实际双图缩略审查Job `9080e5959b72` exit 0：白雾不明显、UI可读、边框较薄方正，达到样件提交门槛；实物石墨灰色调、左下圆形细节及UI图标尚有差异。非物理1:1或整机验收。
- 本地离线验收页：`D:/software/blender/projects/renders/T41_upper_screen_sample_r04/T41_upper_screen_sample_r04_review.html`，3,651,333 bytes，SHA-256 `618ff96ea37152bf380fb6c5678cdbd85007941b616fe5d3e876a27f981fdf2b`。生成Job `e91c54e073f2` exit 0，独立校验Job `0473a9965e16` exit 0，四处内嵌图片哈希全部匹配原照片和真实渲染；未进行浏览器实际打开测试。Blender进程0。
- 最终报告：[T41_upper_screen_sample_r04_final_review.json](reports/T41_upper_screen_sample_r04_final_review.json)。已提交样件，**等待李总明确视觉验收**；不继续建模，不锁定A01，不启动A02。原照片和渲染留在本地，不上传公开仓库。

## 2026-12-30 A01 R06 中断恢复

- 上次中断点为最后一张微距图Job `db644ea39806`，恢复核查确认其已结束、退出码0，未丢失渲染。MCP短暂连接失败后恢复；未启动新建模或新渲染。
- 现有三张Cycles GPU（配置）128 samples、降噪开启的PNG已核对可解码、尺寸、文件大小和SHA-256。正面/背面1440×1800，外壳上角1440×1440；均保存在 `D:/software/blender/projects/renders/T41_A01/`，文件名 `A01_r06_hero_front_three_quarter.png`、`A01_r06_rear_three_quarter.png`、`A01_r06_shell_corner_macro.png`。
- 只读重开R06：Job `e1c9d50408cd` 退出0；主体外壳非流形边0、边界边0，倒角14mm/6段，资产对象148。接口核查仅为包围盒级，不能代替全面碰撞验证或物理1:1测量。
- 已查看三张缩略图；上部白色外壳高光仍偏亮，真实摄影质感和原图细节由用户评审；相邻总成仍是既有未精修状态。不宣称视觉验收通过。
- 文件校验及执行证据：[A01 R06恢复报告](reports/T41_A01_R06_recovery_20261230.json)。当前状态 `A01_R06_RENDERED_PENDING_USER_REVIEW`，A02未启动。后续短任务必须及时落状态，渲染期间避免高频空轮询；连接恢复先查原Job和现有产物。

## 2026-12-30 A01 R06写实度审查：验收不通过

- 李总反馈R06“满满的模型感、一眼假、没有真实材料感”。该反馈作为明确不通过处理，不再要求用户验收R06，也不把R06标记为完成。
- 只读审查R06，Blender Job `2c90eefa291d`、`cde0fa82090b` 均退出码0；没有修改Blend、没有启动渲染。
- 发现：主外壳为均匀白色粉末涂层近似材质（粗糙度0.37，程序噪声仅连接到微弱Bump及0.34–0.40粗糙度范围）；顶部白色盖板使用无表面纹理的简单白色聚合物材质；前饰框、饰条、侧标识板、背门、服务门及门框没有倒角Modifier；外壳14mm倒角需重新依据照片核定；摄影棚采用4盏独立Area灯和暗色均匀World，环境反射信息不足，白色高光过亮风险已存在。
- 审查报告：[T41_A01_R06_realism_audit_20261230.json](reports/T41_A01_R06_realism_audit_20261230.json)。
- 当前状态 `A01_R06_REJECTED_REALISM_REWORK_REQUIRED`。下一步为A01 R07写实度返工：先按原始照片确认真实表面类别，再处理物理材质响应、微观表面、边缘/接缝和环境反射；先做一张低分辨率Cycles look-dev图，内部检查后再交李总。保留R04–R06，不启动A02，不宣称物理1:1。

## 2026-12-30 上部屏幕样件中断恢复

- 用户已批准只做上部屏幕并装回机器人，用原始正面照片对照。A01 R06验收仍不通过，A02未正式启动；上部屏幕样件计划见 `T41_UPPER_SCREEN_SAMPLE_R01_PLAN.md`。
- R01/R02样件Blend及R04–R06基线已核对SHA-256，均保留不变。R02近景Job `7a6cb8c42c40` 已退出0，1200×900、48 samples、198.02秒；但屏幕仍有明显白雾/反射遮挡，文字对比不足，内部检查不通过。
- 发现R02渲染脚本错误沿用R01输出目录，覆盖了R01近景图。R01模型和安装正面图仍完整；原R01近景图在已检查路径无独立备份。已把核验后的R02近景复制至 `renders/T41_upper_screen_sample_r02/upper_screen_closeup_preview.png`，保留原文件，不重复渲染。后续渲染必须采用版本独立目录并防覆盖。
- 中断发生于尝试写R03调参脚本，现核实脚本未保存至CX或项目目录，R03 Blend未生成。工作站无活动/排队任务、无Blender进程。验收HTML尚未部署。
- 当前断点 `A01_R07_SCREEN_SAMPLE_R02_RENDER_VERIFIED_REWORK_REQUIRED`。恢复报告：`reports/T41_upper_screen_interruption_recovery_20261230.json`。下次先做R03小范围光学诊断，不盲目降低亮度，不先做整机图。此次仅恢复与记录，不启动新建模或渲染。

## 2026-12-30 上屏幕 R03 光学诊断及修正

- 诊断Job `cf03ba109b83` 退出0：三张400×300/12 samples Cycles对照图已生成（原R02、无玻璃LCD、关闭环境光的玻璃+LCD）。无玻璃与无环境光组显示内容可读；中心视线依次命中玻璃、LCD、面板，证明白雾主要来自环境反射/散射而非中心遮挡。
- R03新模型 `models/T41_upper_screen_sample_r03.blend`，SHA-256 `7df2e7dc7eaa0d7996a9ef15b4b6cfd4060a466f5e05796e2d78929324ce6a7f`。仅改上屏幕玻璃、LCD及样件灯光；138个非目标网格签名保持一致。R03近景800×600/32 samples，Job `1c15e4a32a75` 退出0，输出 `renders/T41_upper_screen_sample_r03/r03_closeup_preview.png`。
- 实际与原照片对照：白雾明显消除、文字可读，但真实屏幕框较薄且方正、UI是蓝色外区和浅色中心小字，模型仍有过厚圆角边框和过大文字图形。不满足完整内审，暂不渲染安装正面图。工作站在进一步原图裁切时断连；未再启动建模或渲染。
- 报告：`reports/T41_upper_screen_sample_r03_diagnostic_review.json`。下一步保留R03，核查连接与现有成果，针对真实照片修正上屏幕边框/UI，再出小图内审；合格后才生成安装正面图和验收HTML。不启动A02。

## 2026-12-30 上屏幕 R04 建模检查点

- 已实际查看照片10的上屏幕裁切和R03近景。依据照片修正边框圆角、显示区比例及UI布局，保留R03玻璃光学参数；未使用照片贴图。
- R04新文件 `models/T41_upper_screen_sample_r04.blend`，5413584 bytes，SHA-256 `fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227`，Job `5b1fcaf4e1e1` 退出0，建模时136个非目标网格签名不变。
- 报告 `reports/T41_upper_screen_sample_r04_build.json`；独立重开验证、近景渲染及视觉内审尚未执行。无用户验收，不启动A02。

- 独立重开 Job `cef2fc49f56b` exit 0：144个非目标资产对象签名一致，玻璃IOR/粗糙度/透射保持R03，UI内嵌，样件R01–R03与机器人R04/R06哈希匹配；R05本地哈希已记录。报告 `reports/T41_upper_screen_sample_r04_verify.json`。下一步仅近景预览。

- R04近景 Job `b7f07d9b35ab` exit 0，800×600/32 samples，28.93秒，529094 bytes，SHA-256 `1cc03b1911b2953e99a2d3b8d271dd77eee71449ee7313a1825524fba3a14ba7`。实际照片对照：白雾消除、边框较方正且薄、UI蓝色外区/浅色中心小字布局接近照片，达到样件提交内部门槛；边框颜色、左下圆形细节、图形及色彩仍非精确复制。报告 `reports/T41_upper_screen_sample_r04_preview_review.json`；未获用户验收，不等同于A01/A02完成。

## 当前权威文件

1. [外部总成完成规则](T41_EXTERNAL_ASSEMBLY_COMPLETION_RULES.md)
2. [T41外部总成精修计划](T41_R21_REALISM_REWORK_PLAN.md)
3. [机器人外观还原要求](T41_WHITE_TERMINAL_1TO1.md)
4. [短任务执行规范](SHORT_TASK_EXECUTION_POLICY.md)
5. [机器可读状态](shared/state.json)

## 当前执行方式

- 一个MCP Job只做一个可验证阶段；建模、验证、材质、渲染和GitHub同步分开。
- 一个总成可以跨多个短Job，但不得跨过用户验收门禁。
- 同一时间只运行一个重型Blender Job；连接中断先查Job和产物，确认失败后才重跑。
- 每阶段核对退出码、文件、大小、SHA-256并及时同步GitHub。
- 真实Cycles渲染和用户视觉验收是总成完成的必要条件；对象数量、退出码和文件存在不能代替验收。

## 历史记录说明

以下内容保留用于追溯旧项目阶段、历史模型和已完成工作的来源，不构成当前待办或新的执行指令。若与上面的T41 v3.0范围、总成门禁或当前断点冲突，一律以本节顶部及权威规则文件为准。

## T41 R5 历史几何修正（2026-12-28）

- R5历史候选模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r5.blend`，7,330,638 bytes，SHA-256 `1b918522002f1abf4b17342d5597d22958789a5543863830b4b3ba2d0206fce9`。
- 脚本 `scripts/T41_white_terminal_geometry_r5.py`，commit `e1c554255e6816dd15aeb449bba37a27b6801560`。首次本地 Job `ac994d4e0d57` 已保存模型，但渲染集合成员检查报错；修正脚本后使用 review-only 重新打开同一模型并生成五张检查图（Job `070542896495`，退出码0）；独立重开检查 Job `211acb730ce2` 退出码0。
- 场景 2047 objects / 1395 Mesh，目标集合153 objects / 147 Mesh；R4输入哈希不变，非目标对象名称、变换、数据名称和隐藏渲染标记在保存前一致；未保存临时渲染集合。所有车道和大棚保持不变，本轮未复制机器人或清理非目标车道设备。
- 依据用户照片10–13：正面连续灰色面板与右上弧形边缘、内嵌屏幕与镂空框、投卡槽凹位、背部上下门比例与缝隙、侧面门框/蓝灯条/连接件、另一侧顶部格栅模块，纠正红色警示灯轴向（实测模型顶灯包围盒Z 2.505–2.665m）。WebP照片11/12经本地浏览器解码预览，不上传原始照片。
- 本地检查图及审计：`D:/software/blender/projects/renders/T41_r5/`（01_front、02_rear、03_service、04_marking、05_three_quarter PNG；T41_geometry_r5_audit.json）。Workbench几何检查图不代表贴图、材质和最终灯光效果。
- 仍未通过1:1验收：尺寸为照片比例估计，格栅数量暂定，内部机构未知；需复核正面纹理及设备交互位置、各视角形态与真实照片，且后续应清理非目标车道重复设备而保留全部车道/棚体。不能因批次完成宣称实物复刻完成。
- 用户已表示不再要求在聊天中展示中间图，后续不重复尝试无效图片展示；本地留存真实检查图。不将此视为用户验收通过。

## 已完成
T01-T37：参考准备、单车道及收费亭、车辆、收费设备精细化、基础道路材质。T38_r1-r3：八车道布局、48×52m道路及九座岛；T38_r4a-r4c3：九组主立柱、44m桁架/屋面扩展及88条锁边。
## V01 本地多视角渲染已完成，视觉验收不通过
- 本地 Blender 实际执行成功，退出码0；原始 Blend SHA-256 前后一致，原始隐藏网格0，未修改模型。
- 脚本 scripts/V01_render_existing_station.py，提交 dd9dd6a4c440c97a1a78f949c64c6ed1db7d8e34；Job 9064984d81ac。Cycles CPU，1200×720，8 samples，5张PNG。
- 输出目录 D:/software/blender/projects/renders/V01/。文件与校验见 shared/state.json。
- 2026-12-28 用户查看V01正面及车道近景，明确反馈像动画片、不写实。AI已检查用户发来的两张实际渲染图：车辆及设备几何过于方正简化、玻璃与漆面缺少真实光学表现，路面/立柱/棚顶缺少可信尺度纹理和细节，照明背景为空旷灰色、场景边界突兀，整站缺少其他车道设备与站名/檐口等标识。8采样仅是预览条件，增加采样不能解决资产质量问题。V01渲染生成通过，视觉验收不通过。保留原始基线，不直接将低质量设备复制到其他车道。
## T41 R20 Phase 1：车道与道路审计完成（2026-12-29）

- 只读检查 R18 源模型，SHA-256 \`e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d\`；模型未修改。
- 场景1,592 objects / 928 meshes；10组 lane_01 至 lane_10。
- 车道顶视诊断图可辨认5条箭头车道、5条 speed-chevron 车道、9条内部虚线和一条纵向黄色中心线；中部收费广场比两端接线道路更宽并渐变收口。
- 道路命名对象33个：2个road surface、1个edge line、1个joint、25个slab、1个centerline、1个highway dash、1个guardrail、1个guardpost。
- 对30个道路面/板块/伸缩缝/中心线/边缘线对象进行世界坐标多边形核验：0组共面重叠，0个三角化失败。两块道路面虽包围盒相交，但实际多边形没有检测到交叠；不据此误判为Z-fighting。
- 无明确证据支持修改车道或道路几何，本阶段没有创建新Blend。
- 报告：reports/T41_R20_phase1_lane_road_inventory.md、T41_R20_phase1B_lane_road_preview.md、T41_R20_phase1C_lane_road_colorcheck.md、T41_R20_phase1D_road_polygon_audit.md；结构化结果均有对应JSON。
- 检查图：D:/software/blender/projects/renders/T41_r20_audit/01_lane_road_topdown.png、02_lane_road_colorcheck.png。
- 物理1:1未验收。


## 历史待办归档（非当前任务）

旧收费站/车道阶段遗留事项（T38、T39、T40及Muse时代任务）仅作为历史记录保留，不属于当前T41机器人外观工作范围，不应执行或加入当前待办。当前唯一任务始终以顶部状态及`shared/state.json`的`next_action`为准。

## 接管顺序

AGENTS.md → README.md → PROGRESS.md → shared/state.json → T41_EXTERNAL_ASSEMBLY_COMPLETION_RULES.md → T41_R21_REALISM_REWORK_PLAN.md → SHORT_TASK_EXECUTION_POLICY.md → 当前总成所需报告/脚本。EXECUTION_LOG.md仅在需要追查历史时查阅。

## V02 资产策略补充（用户确认）
- 用户明确要求零付费模型：不购买商业模型、付费贴图、插件或其他资产，不产生额外采购费用。参考公开实景照片、设备手册、合法公开的建模展示和教程，自行使用 Blender/bpy 重建模型；不下载或提取未授权模型，不照搬他人专有网格。默认核心及通用几何（含车辆）自主建模。免费且明确许可可用于项目的纹理、HDRI等辅助素材可作为候选，记录来源、许可及再分发条件；不确定许可时采用自制程序化材质。未经用户确认不引入第三方现成模型。
- V02 自主写实样板：在原 T38_r4c3 基线副本中先针对 X=0 车道的可见部分，依据实景参考完善收费亭比例、玻璃、金属窗框、蓝色外饰及防撞护架，改进真实尺度的混凝土和环境光。利用同一 V01 近景视角做对照，先验证视觉提升，再处理 ATS、车辆曲面及其他设备；禁止直接复制低质量资产扩站。原模型保持不变。

## V02A 实施记录（2026-12-28）
- 已提交 `scripts/V02A_rebuild_booth.py`（commit `6df4d697ad3679f1df92b17be6a28ae2ca5c0333`），通过本地 MCP 启动 Job `3ad58fe10a72`。原始模型保留。目标：重建蓝色收费亭外壳、大面积玻璃、金属框、圆管黑黄防撞架；自制世界尺度混凝土纹理、天空与临时地形。未采购或引入第三方资产。
- 计划输出 `D:/software/blender/projects/models/V02A_booth_realism.blend` 和 `renders/V02A/01_lane_comparison.png`、`02_booth_closeup.png`。同视角对照加收费亭近景。任务已启动，完成状态需查询 MCP job；车辆/ATS/其余设备尚未重建，不将这一批视为写实整站完成。

## V02A 执行完成，视觉验收待确认
- 本地 Job `3ad58fe10a72` 退出码0，原始基线哈希不变。新模型 `D:/software/blender/projects/models/V02A_booth_realism.blend`，SHA-256 `7275714add625a9df1dff9e8b76be9e90e12a834bd790029133aa90f959e9581`，1587841 bytes，835对象/793网格，替换41个旧外壳对象。
- 两张渲染均已生成：`D:/software/blender/projects/renders/V02A/01_lane_comparison.png`、`02_booth_closeup.png`。哈希见 shared/state.json。无采购、无第三方模型。Blender仅报告未来版本节点API弃用警告，不影响本次执行。
- 当前待用户查看实际图像，尚未验证写实效果，不提前启动V02B。新模型为候选版本，不替换原始基线。

## V02A 视觉验收结论：不通过，需返工
用户将收费亭近景、车道总览与真实收费站参考图对比后，明确指出当前结果仍像动漫/低多边形模型，和目标写实效果差距很大。因此 V02A 仅视为几何候选版，**不得标记验收通过，也不得直接进入 V02B**。

主要问题：场景构图与真实多车道收费站参考不一致；收费亭仍偏方块化，缺少真实门窗密封、压条、五金、内部设备及可信标识；黑黄防撞架比例和造型过于卡通；路面、周边环境与交通元素过于单一；旧轿车低多边形风格拉低整体效果；当前 Cycles 仅16 samples，灯光/材质/相机表现仍需提升。

下一步改为 V02A-R1 写实返工：先把收费亭按真实构造拆分重建，补齐玻璃与金属细节、内饰和设备，改善混凝土/沥青/标线材质、环境背景、构图及 CPU Cycles 质量；不采购模型，全部自建或使用 Blender 内置程序化方案。原始基线与 V02A 候选文件均保留。返工图经用户验收前不启动 V02B。


## 2026-12-28 用户最新确认：T41 白色机器人 1:1 还原

- 工作范围纠正：完整保留收费站所有车道、道路、收费岛和大棚/雨棚；不删除车道、不缩减场景。只清理非目标车道上多余或重复设备，集中资源精细完成一条目标车道。
- 目标设备为白色自助缴费机器人，位于目标车道左侧，正面朝向车道并正对驾驶员窗口。当前阶段不把橙色 ATS 终端列为重点建模对象。
- 机器人必须以项目用户提供的实物照片为唯一外观与配色依据，不得擅自改色、重新设计或添加照片中没有的结构。
- 当前最主要的未完成项是机器人几何结构尚未达到实物还原要求。T41 第一阶段先完成机箱比例、前面板层次、屏幕、读卡/投卡口、二维码扫描区、按钮、指示灯、摄像头、扬声器/散热孔、侧面和背面检修结构、底座、门缝及标识等可见细节；不得用简单方块代替。
- 第一阶段几何检查通过后，才进行材质、反射、灯光、曝光、色彩管理和最终渲染。渲染不能代替几何质量。
- 尺寸依据不足时，先按照片比例高保真还原并标注待测尺寸；未经实际尺寸核实，不宣称绝对物理尺寸 1:1 已验收。
- 旧路线中的 T41 GLB 导出顺延；当前 T41 定义以用户最新指令为准。详细要求见 `T41_WHITE_TERMINAL_1TO1.md`。
- 本轮本地只读盘点：`D:/software/blender/projects/` 下仅发现 `T38_r4c3_canopy_roof_expanded.blend` 和 `models/V02A_booth_realism.blend`；尚未找到单独的 T40 .blend 文件。V02A 候选模型为 835 对象/793 网格，包含 ATS、道闸及收费亭读卡/对讲组件；不能据此认定其就是 T40 源文件或白色机器人已完成。下一步先定位并校验实际 T40 可编辑模型，再做只读设备几何审计，原始基线不覆盖。
- 本轮未修改任何 Blend 模型；已完成 T41 范围记录和本地只读盘点。


## 2026-12-28 找回 T40 交付包并建立 Blender 可编辑基线

用户指出 T40 文件位于 `D:/software/blender/projects/`。重新盘点后确认此前检查漏看了交付包：
- `T40_delivery.zip` 内含完整 T40 交付内容，包括 `suizhong_port_T40.glb`、`build_t40.py`、`render_t40.py`、独立设备 GLB、渲染图、验收 HTML、差异表、照片映射和源照片。
- `T40_review.zip` 是评审材料包。
- T40 交付包本身没有原生 `.blend` 文件，完整场景原件是 GLB。
- 已将交付包解压到 `D:/software/blender/projects/_T40_source/T40/`，未覆盖原有文件。
- 已用 Blender 5.3.1 将 `suizhong_port_T40.glb` 导入并另存为 `T40_imported_base.blend`。导入结果 1,981 个对象、1,335 个 Mesh、404 个材质。该文件是新建的可编辑工作基线，不是原生建模源文件；原始 GLB、ZIP 和 T38 基线均保持不变。
- T40 源照片包中目前记录并找到 20 张唯一照片：整体车道 9 张、白色终端 4 张、橙色 ATS 7 张。此前用户提到 21 张，当前包内清单为 20 张，需后续核对是否还有 1 张未纳入。
- 下一步以白色终端 4 张照片和独立资产 `assets/T40_white_terminal.glb` 为重点，检查其几何、比例、朝向、细节和在整站 GLB 中的实际安装位置。严格保留所有车道及大棚，只围绕一个目标车道精修；不得把 9 个车道设备重复精修成多份。
- 本轮仅解压、只读检查和 GLB 导入另存，没有改动 T40 场景几何。


## 2026-12-28 T41 R1 朝向校正执行记录

- 已从 T40 导入基线创建独立工作副本 `models/T41_white_terminal_geometry_r1.blend`，不覆盖 T40。
- 机器人 87 个 Mesh 已集中到 `T41_WHITE_TERMINAL` 集合，绕 Z 轴 +90°，正面法线为 +X。目标车道已由助手自行选择，沿用机器人原位置的 island_04 与 island_05 之间车道；不再要求用户确认。
- 重新打开模型验证通过；非目标对象变换未改变；T40 派生基线 SHA-256 前后相同。
- 生成 5 张 R1 预览图及 `T41_geometry_r1_audit.json`。当前仅朝向校正，仍需几何补齐，不得标记 1:1 验收通过。


## T41 R6 目标车道清理与驾驶员窗口对齐（2026-12-28）

- R6脚本：`scripts/T41_white_terminal_geometry_r6.py`，最新提交 `9e5d4069803e873c608331be476e152c94017720`。从R5独立派生，未覆盖R5；本地执行Job `f47532e52818` 退出码0，独立重开验证Job `8369cd7de414` 退出码0，最终诊断重渲染Job `4a539e4a66ab` 退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r6.blend`，6,997,001 bytes，SHA-256 `ddc77e2551a11018a3b8efbf76dea478540a94382bf81a1cbf54cfceeee42c26`。R5输入哈希保持不变。
- 设备盘点后清理非目标车道冗余设备：移除ATS 02–05（264对象）、栏杆机01–03及06–09（126对象）、护栏02–05（72对象），合计462对象。保留目标车道相关的ATS 01、栏杆机04/05、护栏01；白色机器人仍为153对象/147 Mesh。所有9座收费亭、全部车道、道路、收费岛和雨棚保持完整。
- 将`vehicle_01`移入目标车道并与机器人交互面校准，车头方向由头灯/尾灯坐标确认是+Y，驾驶员侧为-X。车辆模型平移约(-5.3925,+12.947,0)m；车窗中心与机器人正面中心纵向误差小于0.001m，车窗至机器人正面间距1.055m，下屏与车窗高度重叠0.254m，车辆完整落在3.86m目标车道范围内，距收费亭模型边界约1.323m。以上均为现有模型几何测量，不是现场实测。
- R6场景共1,585对象；除明确移除的设备组和移动的`vehicle_01`外，其余对象变换/数据/集合归属签名未改变。重新打开R6文件并完成诊断渲染，验证通过。
- 检查图：`D:/software/blender/projects/renders/T41_r6/`（`01_target_lane_interaction.png`、`02_driver_window_top_alignment.png`、`03_full_station_overview.png`及`T41_R6_audit.json`）。本地检查页：`D:/software/blender/projects/deliverables/T41_R6_review.html`。
- 当前仍未通过机器人实物1:1验收：绝对尺寸缺少厂家尺寸图/现场测量，部分格栅数量和内部结构仍待确认。R6未开始最终PBR材质、灯光或Cycles精修；下一步继续对照片10–13逐项补齐几何差异，不提前进入最终渲染。


## T41 R7 正面屏幕与标识侧格栅修正（2026-12-28）

- R7脚本：`scripts/T41_white_terminal_geometry_r7.py`，GitHub commit `fe707161f26d4f56751b524e5247fa35c44a76f9`。从R6独立派生；本地构建Job `ba9942a938be`退出码0，独立重新打开及复核渲染Job `4655fc9af7ab`退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r7.blend`，6,929,924 bytes，SHA-256 `c849c02f9a1e3355b2b6ba7213011c52b1aaf3126eb9462d1ba46573e463c690`。R6输入SHA保持不变。
- 根据用户照片10放大正面上下显示屏：玻璃面均调整为0.450m × 0.320m，重新调整UI网格以保持原图材质，几何断言确认UI位于玻璃范围内。
- 根据照片13，将标识侧原13条水平散热片替换为单一细网格Mesh（16条竖向、22条横向），保留原黑色背板、文字贴图、红色反光条和箭头；在下部浅色模块增加银灰边框及暗色感应窗。
- R7场景1,575 objects；机器人集合143 objects / 137 Mesh。除机器人集合外的对象名称、变换、数据名称、隐藏标记和集合归属签名保持不变。R6模型未被覆盖。
- 四视角纹理检查渲染：`D:/software/blender/projects/renders/T41_r7/`（01_front、02_rear、03_service、04_marking PNG及`T41_R7_audit.json`）；本地对照页：`D:/software/blender/projects/deliverables/T41_R7_review.html`。
- 本批仅为照片驱动的几何调整和Workbench纹理检查，不是最终PBR或Cycles渲染；机器人绝对尺寸仍未取得厂家图纸/现场实测，1:1验收未通过。


## T41 R8 背面与服务侧五金细节（2026-12-28）

- R8脚本：`scripts/T41_white_terminal_geometry_r8.py`，GitHub commit `f6dedc019b7b920cc8014e083bfa428a5f90e961`。从R7独立派生；本地构建Job `e6d73f5a6133`退出码0，独立重新打开及复核渲染Job `a5a490b4be95`退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_geometry_r8.blend`，6,936,832 bytes，SHA-256 `1933ea72e0d74a51d4834bc1977258a1296f37256174584b3dd6091b7c173109`。R7输入SHA保持不变。
- 根据照片11/12，在背面四处铰链叶片增加8个紧固件，在上下门锁板增加4个紧固件，在服务侧拉手固定板增加2个紧固件；14个紧固件合并为单一Mesh，避免产生大量零散对象。
- 服务侧蓝色灯条保持原1.62m高度，宽度由0.017m调整为0.024m，保留原蓝色发光材质和位置方向。
- R8场景1,576 objects；机器人集合144 objects / 138 Mesh。除机器人集合外的场景对象签名保持不变，R7模型未被覆盖。
- 背面/服务侧检查渲染：`D:/software/blender/projects/renders/T41_r8/`（01_rear_hardware、02_service_hardware PNG及`T41_R8_audit.json`）；本地对照页：`D:/software/blender/projects/deliverables/T41_R8_review.html`。
- 本批为可见五金几何补充，不代表实物1:1验收；螺钉尺寸仍按照片比例估算，未开始最终PBR、灯光或Cycles精修。


## T41 R9 四视角几何总审查（2026-12-28）

- 审查脚本：`scripts/T41_white_terminal_geometry_r9_audit.py`，GitHub commit `169770b0c611306e189d560263fffcc5d1b3855d`；本地执行Job `c3cc983a7d79`退出码0。R9只读R8模型，未修改或另存模型。
- 审查基线：`models/T41_white_terminal_geometry_r8.blend`，SHA-256 `1933ea72e0d74a51d4834bc1977258a1296f37256174584b3dd6091b7c173109`；1,576 scene objects，机器人集合144 objects / 138 Mesh。
- 四视角对照照片10–13：正面屏幕/操作区、背面上下门/铰链、服务侧深色门/蓝色灯条/五金、标识侧散热网格/文字/反光条/箭头均已建立。审查结论为主要可见外部几何可以进入PBR材质阶段。
- 机器人模型外部包络（含顶部警示灯）约0.847 × 0.992 × 2.335m；柜体外壳0.720 × 0.900 × 2.080m。屏幕玻璃各0.450 × 0.320m；背面上/下门分别0.713 × 1.070m、0.713 × 0.696m；服务门0.530 × 1.781m；蓝色灯条0.024 × 1.620m。
- R6目标车道设备清理和车辆位置保持：车窗至机器人正面1.055m，纵向中心偏差小于0.001mm，车道宽3.860m，车辆在车道内，距收费亭模型边界1.323m；9座收费亭完整保留。
- 审计报告：`reports/T41_R9_geometry_audit.md`，commit `0446b9d91f5dde223a14aa126e4c6b9b7ec539f2`。本地JSON、Markdown及四视角检查图位于`renders/T41_r9/`和`deliverables/T41_R9_*`。
- 重要边界：主要可见外部几何可进入PBR阶段，但绝对尺寸无厂家图纸/现场测量，内部机构不可见，因此物理1:1验收仍未通过。R9未开始PBR或Cycles。


## T41 R10 白色机器人PBR材质阶段（2026-12-28）

- R10脚本：`scripts/T41_white_terminal_pbr_r10.py`，GitHub commit `6b4e52367d49bee4389c4ef714eeca58457dcd65`。从R8独立派生；本地构建Job `716eed1f00af`退出码0，独立重新打开及材质复核Job `ce4ddef0ec25`退出码0。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_pbr_r10.blend`，6,949,010 bytes，SHA-256 `aed927c9c5062a0ccddf0a82f0d2fa7ee57d7755107f9214585067ff6b98d04c`。R8输入哈希保持不变；场景1,576 objects，机器人集合144 objects / 138 Mesh，非目标对象和材质槽未改变。
- 机器人专属PBR材质：白色粉末喷涂金属、白色工程塑料、石墨面板、拉丝/阳极氧化铝、低粗糙度屏幕玻璃、发光屏幕UI、蓝色LED、红色半透明警示灯、独立红色反光条、橡胶底座。品牌/二维码/中文贴图保留原图像。
- 屏幕UI平面向玻璃后方移动8mm，确保玻璃反射层位于UI前方。白色喷涂金属增加极弱微表面纹理。
- CUDA测试成功：NVIDIA GeForce 940MX可用CUDA；OptiX因驱动过旧不可用。R10保存默认Cycles参数为GPU/CUDA、128 samples、OpenImageDenoise。两张材质测试图使用48 samples、900×1200，路径`D:/software/blender/projects/renders/T41_r10_material_test/`。
- 本地材质测试：`01_front_pbr_test.png`、`02_service_pbr_test.png`；审计记录`T41_R10_material_audit.json`。GitHub审计报告：`reports/T41_R10_pbr_material_audit.md`，commit `0e02f6a8321c9d9f2f71602b129b42470a2403bd`。
- R10是PBR材质节点检查，不是最终灯光/全站渲染。R11继续校准白色外壳曝光、红色警示灯饱和度、屏幕玻璃反射，并建立收费站Cycles灯光与最终相机。物理1:1仍未验收。


## T41 R11 Cycles首轮全站灯光（2026-12-28）

- R11脚本：`scripts/T41_white_terminal_cycles_r11.py`，commit `e1d915c4d99627ab19e5c4159193582eb2ae5f38`。从R10独立派生，模型`T41_white_terminal_cycles_r11.blend`，6,982,242 bytes，SHA-256 `69e98d53953f78ec50454ef718875c75939fc3e3659c2b16307840eff618b061`。
- 建立独立渲染Rig：1个Sun、4个Area软箱、5个相机；全站、目标车道、机器人正面、服务侧和标识侧五个Cycles视图。场景1,586 objects，机器人集合144 objects / 138 Mesh。
- 使用GeForce 940MX CUDA GPU和OpenImageDenoise；保存默认128 samples，首轮渲染24–32 samples。
- 首轮检查发现全站曝光偏高，服务侧细节相机被收费亭/周边场景遮挡，输出接近黑屏。保留R11为首轮灯光节点，不覆盖。

## T41 R12 Cycles灯光平衡与隔离细节（2026-12-28）

- R12脚本：`scripts/T41_white_terminal_cycles_r12.py`，commit `c4fd9c1e9eac7f98daa9eea7fb316be904ec3117`。从R11独立派生，输入哈希保持不变。
- 新模型：`D:/software/blender/projects/models/T41_white_terminal_cycles_r12.blend`，6,982,241 bytes，SHA-256 `185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0`。
- 灯光调整：Sun 1.35；Key 1600W；Fill 800W；Rim 1000W；Lane 600W；World strength 0.28；Exposure -0.55。
- 全站和目标车道视图保留完整站点；机器人正面、服务侧和标识侧采用隔离式产品近景，临时中性地面仅用于渲染，渲染后清理，不写入模型。
- R12五张Cycles检查图：`D:/software/blender/projects/renders/T41_r12_cycles/`；HTML：`D:/software/blender/projects/deliverables/T41_R12_cycles_review.html`。
- R12保存默认Cycles参数GPU/CUDA、128 samples、OpenImageDenoise；本批输出分辨率1280×720至1280×960，16–24 samples。R12已修正首轮过曝和服务侧遮挡。
- 物理1:1仍未验收；站点其他设备仍沿用原材质，机器人是本轮重点PBR对象。


## T41 R13 高分辨率 Cycles 与 GLB 导出（2026-12-29）

- 脚本：scripts/T41_white_terminal_final_r13.py，GitHub commit f5b0f75cc63bcde161fc892a3e638d1ad27c4eb4；从 R12 独立派生，R12 输入 SHA-256 185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0，执行后输入保持不变。
- 输出 Blender：models/T41_white_terminal_final_r13.blend，6,983,425 bytes，SHA-256 da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd。
- 场景 1,586 objects；白色机器人集合 144 objects / 138 Mesh；非目标场景几何签名保持不变。Cycles/CUDA（NVIDIA GeForce 940MX）/OpenImageDenoise。
- 输出三张高分辨率图：全站 1600×900、目标车道 1600×1200、机器人正面 1200×1600，均 32 samples。
- 完整站点 GLB：16,722,068 bytes，SHA-256 25706f9f7de2b71385ad478addacaccc0c6baf14ffe30b189986f36e2b206e36；1,574 nodes、930 meshes、370 materials、27 textures、25 images。
- 白色机器人 GLB：6,088,164 bytes，SHA-256 7de9355c7c1010b52541d709410da9bde24b839ca82b326677318b4d713b1428；144 nodes、144 meshes、34 materials、15 textures、14 images。
- 两个 GLB 均未导出 camera/light，随后由 Blender 5.3.1 分别重新导入成功。

## T41 R14 曝光修正、浏览器交互和成果包（2026-12-29）

- 脚本：scripts/T41_white_terminal_final_r14.py，GitHub commit 96450eaf2b9120e794cc51862829df6bd5c552a1；R13 输入 SHA-256 da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd，输入保持不变。
- 输出模型：models/T41_white_terminal_final_r14.blend，6,983,262 bytes，SHA-256 bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34。R14 只修正程序化天空、灯光能量及曝光，不改动场景几何。
- R14 渲染：全站 1600×900 / 24 samples；目标车道 1600×1200 / 32 samples；机器人正面 1200×1600 / 32 samples。Cycles/CUDA/OIDN。
- 交互查看器：deliverables/T41_R14_viewer.html；附 Node.js 本地静态服务和 Windows 启动脚本。通过 Chrome Headless 对完整站点和机器人两种模式生成截图；HTML、GLB、PNG 请求均 HTTP 200。机器人视图使用 glTF 自动包围盒定位并调整至正面相机角度。
- 成果包：D:/software/blender/projects/delivery/T41_R14_delivery.zip，19,845,978 bytes，SHA-256 94e5e0b6fdde10f2c50aa63ee7544ecd7829541af49ef1e1ca01c0dc39a232cd。ZIP 解压验证 21 个文件，20 项 SHA-256 校验全部通过。
- 验证 JSON：reports/T41_R14_validation.json，SHA-256 6feada3af37c7443afc4a954c1a3e85e29f9c1f805f8e61e6f8c3fcf0f3117c6；校验清单：reports/T41_R14_SHA256SUMS.txt。二进制模型、渲染图及 ZIP 保存在本地交付包，GitHub 保存脚本、HTML、报告和校验清单。

## 当前边界与下一步

- 全部车道、道路、收费岛、收费亭和雨棚均保留；未引入付费模型、贴图或插件。
- 机器人绝对尺寸仍缺少厂家尺寸图或现场实测，物理 1:1 尚未验收。其他站点资产沿用源场景材质，本批不代表全站设备均达到照片级写实验收。
- 下一步 R15：对 R14 工作文件和 GLB 做独立结构/安装关系审计，核对完整站点资产保留、机器人正面朝向、驾驶员窗口对齐、车道边界和导出节点完整性；尺寸仍按照片估算并明确待测，不得宣称物理 1:1。


## T41 R15 独立结构与安装关系审计（2026-12-29）

- 脚本：scripts/T41_R15_structure_audit.py，commit 826aea2f883eac54170d636f90020907ef1a5bba；只读打开 R14，不保存或修改几何。
- 基线校验：T40 原始导入文件、R10、R12、R13、R14 五个 SHA-256 均与已记录值一致。
- 完整场景：1,586 objects / 924 mesh objects / 370 materials；10 条车道、9 个收费岛、9 个收费亭、17 个雨棚组件、33 个道路组件。R15 核实车道为 10 条，之前不能按 9 条统计。
- 机器人集合：144 objects / 138 Mesh；模型包围盒尺寸 0.847 × 0.992 × 2.335m（照片估算模型尺寸，不是实测）。
- 目标 lane_05：中心 X=-2.525m，岛间模型净宽 3.550m；vehicle_01 位于车道范围内，左右模型余量 0.508m / 1.182m。
- 机器人位于 island_04，岛面内/外侧余量 0.303m / 0.350m；机器人正面法线 +X，车辆前进方向 +Y，正面朝驾驶员侧。
- 机器人正面至车辆侧玻璃包围面距离约 0.920m；纵向中心偏差约 0.121m；机器人正面宽度与合并侧玻璃网格包围区重叠 0.992m（100%）。
- 车辆侧玻璃目前是合并网格，无法从该低模车体中精确拆出前门玻璃和驾驶员眼点；因此只确认正面朝向及侧玻璃区域重叠，不将其宣称为精确驾驶员视点验收。
- 完整站点 GLB：1,574 nodes / 930 meshes / 370 materials / 27 textures / 25 images；机器人 GLB：144 nodes / 144 meshes / 34 materials / 15 textures / 14 images；两者 camera/light 均为 0。
- 审计结果：reports/T41_R15_structure_audit.json；说明：reports/T41_R15_structure_audit.md。几何未修改，物理 1:1 仍未验收。

## 下一阶段

R16：基于已存参考照片和现有建模记录，开展白色收费机器人细节缺口审计与补齐，优先检查正面屏幕/交互区、服务侧检修门与接口、侧面格栅/标识、底座/脚轮、警示灯和真实材质层次。以 R14 为只读基线派生新版本，不覆盖 R14；没有厂家尺寸图或现场测量时，继续明确标注“照片估算”，不得宣称物理 1:1。


## T41 R16 正面扬声器/通风孔细节补齐（2026-12-29）

- 建模脚本：scripts/T41_white_terminal_detail_r16.py，commit 6fa43152108bb7e434602c64beb58251ed680b1e；最终渲染/GLB脚本：scripts/T41_R16_finalize.py，commit af6db55834176c7785cf096939a9e817e7f4627d。
- 对照已存正面参考照片，补齐正面右侧白色立柱缺失的两组扬声器/通风孔阵列：每组8列×7行，共112个直径约5.6mm的穿孔视觉件。新增两个网格对象，不移动机器人、车辆、收费岛或其他站点资产。
- 从R14独立派生；R14基线SHA-256 bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34保持不变。
- R16模型：models/T41_white_terminal_detail_r16.blend，6,995,207 bytes，SHA-256 ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28；场景1,589 objects，机器人集合146 objects / 140 Mesh。
- 渲染：目标车道1600×1200 / 20 samples；机器人正面1200×1600 / 20 samples；正面孔阵列近景1000×1000 / 24 samples。全站总览复用R14同机位1600×900图，因新孔阵列在全站尺度不可辨。
- 完整站点GLB：16,759,596 bytes，SHA-256 1b185a31d1407cd10d22897b0225587f8820328a6830668335286e293f4bc6b4；1,576 nodes / 932 meshes / 371 materials / 27 textures / 25 images。
- 机器人GLB：6,125,680 bytes，SHA-256 5df91c82e2b92ec08490ad4dfa7c7c8ef1932f557240973027e45e6d67e7ffff；146 nodes / 146 meshes / 35 materials / 15 textures / 14 images。两份GLB均不包含camera/light，并由Blender 5.3.1重新导入验证。
- 浏览器查看器完整站点/机器人两种模式均通过Chrome Headless截图验证；HTML、两份GLB、近景PNG均HTTP 200。
- R16成果包：D:/software/blender/projects/delivery/T41_R16_delivery.zip，20,834,706 bytes，SHA-256 d85589b408dc2c905e2271131423fb50e3ee13a48a4898b95ff81f28fb355f2f；25个文件，24项SHA-256校验全部通过。
- 验证：reports/T41_R16_validation.json，commit 381d3b467d2837af2909489ec552f69d3ceac425；报告：reports/T41_R16_execution_report.md，commit 5f4294f08e193f7e41a1714e61a9a9b6e6352bb0。
- 导出日志有少量旧螺钉网格切线计算警告，以及部分旧材质多图像节点警告；GLB导入验证通过，但纹理绑定兼容性列为R17专项检查。
- 物理1:1仍未验收；机器人绝对尺寸仍为照片估算。未引入付费模型、贴图或插件。



## T41 R17 材质/纹理审计与 GLB 导出核验（2026-12-29）

- 只读审计 R16：371 个材质，26 个 Image Texture 节点；递归检查节点组后仍为26个。26个图像材质各自只有一个图像节点，无未连接图像节点；机器人14个图像材质全部保留在 GLB。
- glTF “More than one shader node tex image” 警告来自同一图像节点同时连接 Base Color/Alpha（屏幕 UI 另接 Emission）等多个 shader sockets；Blender 5.3.1 exporter texture.py:274 的触发条件是 shader socket 数量大于1，并非多张不同图片冲突。GLB 保留 RGBA/BLEND 和屏幕 emissiveTexture，未断开 Alpha。
- 8个旧螺钉网格每个26面，切线计算失败原因是 n-gon；UV零面积面和几何零面积面均为0。临时 Triangulate modifier 可通过切线测试，但会使每个网格扩展到308面。两份 GLB 均无 normalTexture，因此不改几何，导出不带 TANGENT。
- 完整站点 GLB：16,066,124 bytes，SHA-256 49f4fcf80a5e9b293207c02727f691c8ebbe159cc7a7be75263fcf4738b4d7e1；1,576 nodes / 932 meshes / 371 materials / 27 textures / 25 images；0 normalTexture、0 tangent、0 camera/light。
- 机器人 GLB：5,435,596 bytes，SHA-256 c8c3bcf6bdcb2abf8435683d6d06c194cdf3d5d0e50808cb49a61168df3fbf5a；146 nodes / 146 meshes / 35 materials / 15 textures / 14 images；14 baseColorTexture、1 emissiveTexture；0 normalTexture、0 tangent、0 camera/light。
- Blender 5.3.1 重新导入通过；完整站点1,576 objects/932 meshes，机器人146/146；R16两组正面孔阵列均存在。R16源模型 SHA-256 ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28 未改变。
- 浏览器查看器 deliverables/T41_R17_viewer.html；HTML和两份GLB HTTP 200；Chrome Headless 机器人视图截图已生成。R17不改几何/材质，因此沿用R16 Blender源模型和Cycles渲染图。
- R17交付包：D:/software/blender/projects/delivery/T41_R17_delivery.zip，26,184,683 bytes，SHA-256 6cdbfaa2f737731c58e6bac10423f4c7a00cfb1ea34c0c77b56f1feea410eb66；41个文件，40项SHA-256校验通过。
- 物理1:1仍未验收；绝对尺寸为照片估算。未引入付费资产。



## T41 R18 Phase 1：机器人底座与落地结构只读盘点（2026-12-29）

- 只读检查 R16 机器人集合146个对象，源模型 SHA-256 ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28 保持不变。
- 黑色橡胶落地底座 T41_WHITE_01_black_base：0.925 × 0.745 × 0.150m，世界 Z 范围0.330–0.480m；另一个 base 命中为顶部警示灯底座，不是地脚。
- 未找到 caster、wheel、plinth、skirt、mount、level、support、bottom 独立对象。foot 关键词命中两个 QR footer 贴图，不是物理支脚。
- 当前模型表现为黑色橡胶底座直接落地。未添加脚轮/调平脚/地脚螺栓；必须先由用户照片确认，不凭空补建。
- 审计脚本 scripts/T41_R18_base_inventory.py；结果 reports/T41_R18_base_detail_inventory.md/json。

## 下一阶段

R18 Phase 2：对照白色机器人正面、背面、服务侧、标识侧原始照片，重点确认黑色底座下方是否存在照片可见的脚轮、调平脚、锚固件或额外底座层。证据不足则保持现状，不做几何修改。


## T41 R18 底部电源线细节补齐（2026-12-29）

- 对照用户原始照片12（服务侧）和13（标识侧）底部区域，确认有黑色电缆环落地；照片没有明确显示脚轮或独立调平脚，因此未添加轮子/支脚。
- 从R16独立派生R18，R16源文件SHA-256 ff062ee81c0be464d23c11dedce13785a7dfb501091f2a959855eedab0525f28保持不变。
- 新增3个对象：T41_R18_power_cable_loop、T41_R18_power_cable_grommet_01、T41_R18_power_cable_grommet_02。电缆直径约15mm，护套直径约38mm，均为照片估算；其他场景对象变换、隐藏状态、数据块和集合归属未改变。
- R18 Blender模型：6,997,616 bytes，SHA-256 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d。
- Cycles近景：1200×900 / 32 samples / CUDA / OpenImageDenoise，约72秒；OptiX因驱动版本旧、HIP动态库不可用，但CUDA渲染成功。PNG SHA-256 806b97ef384e6bcf2073342ef84dec39074774ed380d09d91be2949638019728。
- 完整站点GLB：16,215,168 bytes，SHA-256 c3f2f4c6e82882d5b669f2077505799ebfa114ae40efcfd6674dee36f394bd70；1,579 nodes / 935 meshes / 372 materials / 27 textures / 25 images。
- 机器人GLB：5,584,592 bytes，SHA-256 e5aaf8bbe8e31998e4b3ba14b3938af7b4aea44b3013ca203bed2d32e07c3e25；149 nodes / 149 meshes / 36 materials / 15 textures / 14 images。两份GLB均0 normalTexture、0 tangent、0 camera/light。
- Blender 5.3.1重新导入通过；完整站点1,579 objects/935 meshes，机器人149/149；三个线缆对象均存在。
- 浏览器查看器 deliverables/T41_R18_viewer.html；HTML、两份GLB和线缆近景均HTTP 200；Chrome Headless机器人模式截图通过。
- R18交付包：D:/software/blender/projects/delivery/T41_R18_delivery.zip，41,623,179 bytes，SHA-256 2019209e48051d3f3f5bcfc1f161ffb79fed38b25e376e314d9a081d21f8722b；62个文件，61项SHA-256校验全部通过。
- 机器人绝对尺寸及线缆路径仍为照片估算，物理1:1未验收；未引入付费资产。

## 下一阶段

R19：继续对照白色机器人背面/服务侧原始照片，审计尚未覆盖的可见结构；每轮只处理一个照片能证实的缺口，单独建模、验证和记录。禁止凭空添加照片中无法确认的脚轮、支脚或锚固件。


## T41 R19 Phase 1：背面/服务侧结构只读审计（2026-12-29）

- 只读审计 R18 源模型，SHA-256 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d；机器人集合149 objects，未修改模型。
- 对象计数：rear 17、service 12、door 4、hinge 8、handle 4、lock 2、grille 4、panel 1、screw 8。
- 未发现独立 vent/fan/connector/port/latch/bolt 对象。照片11可见上下检修门、铰链和把手，模型已有对应对象；照片12可见黑色服务门、铰链、把手和蓝色侧灯带，模型已有对应对象。
- 没有照片证据要求新增风扇、通风口或外露接口，不凭空补建。
- 审计脚本 scripts/T41_R19_rear_service_inventory.py；报告 reports/T41_R19_rear_service_inventory.md/json。
- 后视Cycles核对作业 f290507ed6fa 后续已恢复查询并成功完成，退出码0；输出 900×1200 / 16 samples，耗时约46.6秒，文件 907,029 bytes，SHA-256 ae837e7d40b359d8c410f5be5bfae0dba025a982dfb554f35538188b90b0a6fd。
- 后视照片对照结论已记录在本文件后续的“R19 背面/服务侧照片对照核验”段落。R19 已完成，无需重跑，不创建新模型版本。


## T41 R19 背面/服务侧照片对照核验（2026-12-29）

- R18源模型只读审计：149 robot objects；rear 17、service 12、door 4、hinge 8、handle 4、lock 2、grille 4、panel 1、screw 8。
- 照片11上下检修门、把手、铰链均有对应对象；照片12黑色服务门、铰链、把手和蓝色侧灯带均有对应对象。没有照片证据支持新增风扇、通风口、外露接口或独立门闩，不补建。
- 后视Cycles核对图：900×1200 / 16 samples / CUDA / OpenImageDenoise，46.6秒；PNG 907,029 bytes，SHA-256 ae837e7d40b359d8c410f5be5bfae0dba025a982dfb554f35538188b90b0a6fd。
- 后视图与照片11的双检修门、左把手、右铰链布局一致；服务侧继续沿用R12已验证近景和R18对象清单。
- 本轮无几何修改，不创建新Blend，不重导GLB；R18模型和交付包继续作为当前版本。物理1:1未验收。

## 下一阶段

R20：对完整收费站场景开展短批次视觉审计，核对10条车道、道路、9个收费岛、9个收费亭和雨棚；每轮只审计一个区域，只有证据明确的缺口才修改。


## T41 R21 Phase 1：单车道样板现状审计完成（2026-12-29）

- R18 源模型只读检查，SHA-256 \`e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d\` 保持不变。
- 场景1,592 objects / 928 meshes / 7 cameras；白色机器人集合149 objects。
- 目标样板车道确认是 lane_05，即 island_04 与 island_05 之间；车辆为 vehicle_01。
- 机器人位于 island_04，操作面朝 +X、面向 lane_05，处于车道左侧。当前坐标关系符合已确认的交互方向，但最终视点和交互距离待预览画面检查。
- 当前活动相机为 T41_R11_CAMERA_TARGET_LANE，50mm；场景配置为 Cycles 1920×1080、128 samples、GPU、降噪。
- 完整只读报告：reports/T41_R21_phase1_single_lane_audit.md/json；本地完整JSON 405,026 bytes，SHA-256 ddb88f3a4d1428620645e240095d7fc25ae6a2db7a55eef7c378896289c41a3c。
- 本轮未修改或保存模型。


## 当前唯一下一任务

执行 **T41 R21 Phase 2：单车道 Cycles 预览**。使用现有 T41_R11_CAMERA_TARGET_LANE，对 lane_05 生成短时、非破坏性预览，检查机器人与司机窗口的关系、车辆、island_04/island_05 两侧收费亭、标线及雨棚构图。临时隔离非目标车道/车辆时不得删除对象，不保存或覆盖 R18 源模型。实际检查预览图后再确定需要调整的项目。

## T41 R21 Phase 2：lane_05 Cycles 预览完成（2026-12-29）

- 使用现有 T41_R11_CAMERA_TARGET_LANE，Cycles GPU 1280×720 / 16 samples / denoise；Job 1b2b4cc322d6，退出码0，耗时57.87秒。
- 预览图 D:/software/blender/projects/renders/T41_R21/01_lane05_cycles_preview.png，1,110,110 bytes，SHA-256 105d7188fc30704fa388af419c4106e9cf9030044719d9c7bc673bbf3eaf666e。
- 临时保留286个目标上下文对象、隐藏1306个非目标对象，仅影响本次内存渲染；R18未保存/修改。
- 画面确认机器人和车辆同框，但车辆遮挡交互区域、雨棚立柱侵入前景，当前镜头不合格；材质/灯光仍偏平、偏灰。此图仅为诊断预览，不是用户验收。
- 报告 reports/T41_R21_phase2_lane05_cycles_preview.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 3：单车道镜头构图迭代**。只调整临时相机位置、焦距和构图，不修改模型几何/材质、不保存Blend。新视角必须清晰呈现白色机器人正面、vehicle_01驾驶员侧车窗、island_04/island_05两侧收费亭及适量雨棚结构，避免车辆遮挡交互区和立柱挡住主体。输出一张短时低采样Cycles预览并检查；通过后再进入独立材质/灯光优化任务。

## T41 R21 Phase 3：lane_05 镜头构图迭代（2026-12-29）

- 临时相机V2：(-0.5,-16,12)m，35mm；Cycles GPU 1280×720 / 8 samples，Job 7d22ea44915d，退出码0，耗时30.17秒。
- 输出 D:/software/blender/projects/renders/T41_R21/02_lane05_camera_v2.png，1,110,150 bytes，SHA-256 382036857c7e29f0ba7282934d65fb6c733720fdc72ae13125f73c33cf25afef。
- lane_05、vehicle_01和机器人同框，前景立柱遮挡减轻；但俯视角过高，交互细节与机器人/车辆比例仍不足，材质/灯光尚未写实。
- 源R18未修改；未保存Blend。报告 reports/T41_R21_phase3_lane05_camera_v2.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 4：司机侧交互近景相机预览**。使用临时相机同时清楚呈现白色机器人操作面和 vehicle_01 驾驶员侧车窗，验证二者相对位置、视线和交互关系。只调整相机，不改几何/材质、不保存Blend；生成一张短时低采样 Cycles 预览并检查。

## T41 R21 Phase 4：司机侧交互近景预览（2026-12-29）

- 临时相机(-2.2,-10.5,4.5)m，目标(-4.5,-7.25,1.5)m，50mm；Cycles GPU 1280×720 / 8 samples，Job 51a6583c5e82，退出码0，耗时32.11秒。
- 输出 D:/software/blender/projects/renders/T41_R21/03_lane05_driver_interaction_preview.png，1,158,781 bytes，SHA-256 23685cf9977fcc3d39b665ae204d5e169770a7e1dc5901e5bc61ccaef0416031。
- 机器人操作面可见，但车辆/车窗只进入右侧前景，司机窗口与操作面关系未清楚呈现；不是最终验收图。
- 源R18未修改；报告 reports/T41_R21_phase4_driver_interaction_preview.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 5：驾驶员眼点/侧窗视角预览**。从 vehicle_01 驾驶员位置附近建立临时相机，朝机器人操作面拍摄，验证司机视线和操作面是否正对。只改临时相机，不改几何/材质、不保存Blend；生成一张短时 Cycles 预览。


## T41 R21 Phase 5：驾驶员眼点 POV 测试（2026-12-29）

- 临时相机(-3.2,-7.2,1.45)m，目标(-4.65,-7.25,1.55)m，18mm；Cycles GPU 1024×768 / 8 samples，Job f7b82212d4bf，退出码0，耗时31.96秒。
- 输出 D:/software/blender/projects/renders/T41_R21/04_lane05_driver_eye_pov.png，181,241 bytes，SHA-256 d3b26f3999d0a66f2dc8c76cbb12d7a68ba4369904b14abe66193fe33a7a0605。
- 图像全黑，判断为相机位于 vehicle_01 几何内部、被车身/车窗遮挡；此 POV 不可用于验收，不继续使用。
- 源R18未修改。报告 reports/T41_R21_phase5_driver_eye_pov.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 6：lane_05 PBR 材质与灯光只读审计**。只检查白色机器人、vehicle_01、island_04/island_05收费亭、道路/路缘及雨棚相关材质节点、纹理、粗糙度、金属度、透明度、灯光位置/强度和世界环境。定位预览偏灰、偏平的具体原因，形成有依据的调整清单；不修改、不渲染、不保存Blend。


## T41 R21 Phase 6：lane_05 PBR材质与灯光审计完成（2026-12-29）

- 只读审计R18，Job 1b50c0912bfc，退出码0；源模型SHA-256 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d未改变。
- 检查机器人149对象、vehicle_01 12对象、island_04/05 51对象、lane_05 8对象、道路33对象、canopy命名对象17个；涉及125种材质、14个Image Texture节点。
- 机器人PBR材质相对完整，保留。车辆车身无金属/清漆层；车窗和收费亭玻璃 transmission未设置且alpha=1；道路/板块roughness 0.82且无纹理；雨棚大多roughness0.82、metallic0。现有Nishita世界强度0.08，环境光偏弱。
- 以上材质/灯光缺陷可解释预览偏灰、偏平。报告 reports/T41_R21_phase6_lane05_material_lighting_audit.md/json。
- 本地完整报告189,022 bytes，SHA-256 7376921d317f8b02fb3acd366860aa500a1e0a5cb0205dd5fc20a726050b3bde。
- 源R18未修改。


## 当前唯一下一任务

执行 **T41 R21 Phase 7：创建R21单车道样板副本并优化目标车辆/收费亭材质与样板照明**。从R18另存新Blend，不覆盖R18。只为vehicle_01和island_04/island_05两侧收费亭复制材质并调整汽车漆、透射玻璃、金属饰件、橡胶和灯具；机器人现有PBR保持不动。设置样板专用的平衡日光/环境照明。暂不修改共享道路/雨棚材质，不触碰其他车道。完成后只渲染一次短时Cycles测试。


## T41 R21 Phase 7：lane_05目标材质与样板照明更新（2026-12-29）

- 从R18新建R21副本：D:/software/blender/projects/models/T41_lane05_prototype_r21.blend，7,026,338 bytes，SHA-256 de80baff26deff525e99bb023301e19da903172c2218ed6f1b9e232e37fd8f84。R18源文件未修改。
- 完整场景保留1,593 objects、10条车道及全部道路/收费岛/收费亭/雨棚。
- 仅vehicle_01复制12种材质；island_04/island_05复制19种材质。机器人PBR、其他车道材质、共享道路/雨棚材质均未修改。
- 样板专用照明调整；Cycles GPU测试图 D:/software/blender/projects/renders/T41_R21/05_lane05_material_test.png，1280×720/8 samples，29.49秒，1,114,447 bytes，SHA-256 008c9b615101c55f2ea22edf1dc64e636810a011a90b2fd80b06520ba71e0723。
- 当前总览镜头仍太高太远，主体细节不足；材质效果需要更近视角评估。此图不是最终成片。
- 报告 reports/T41_R21_phase7_material_test.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 8：低机位三分之四近景构图**。从已保存的R21样板副本加载，使用临时相机让机器人正面、vehicle_01驾驶员侧车窗及island_04/island_05两侧收费亭同框且主体足够大。只改临时相机，做一次短时Cycles预览；不改几何/材质、不覆盖R21模型。


## T41 R21 Phase 8：lane_05低机位三分之四镜头预览（2026-12-29）

- 临时相机(-1.5,-11.5,7)m，目标(-4.1,-7.2,1.7)m，40mm；Cycles GPU 1280×720/8 samples，Job ee402b73ad18，退出码0，36.17秒。
- 输出 D:/software/blender/projects/renders/T41_R21/06_lane05_camera_closeup_v3.png，1,134,489 bytes，SHA-256 bdcf7a165d2a0652b4daf42b868a3b97f0f395e45e458b7dedb728e65599b2e1。
- 机器人放大，但车辆车顶仍占据前景，司机窗与机器人操作面关系不清楚，两侧收费亭不够清晰；镜头不接受。
- R21模型未修改；报告 reports/T41_R21_phase8_lane05_closeup_camera_v3.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 9：驾驶员侧斜视相机预览**。相机靠近vehicle_01驾驶员侧车窗平面并高于车顶，尝试同时清晰呈现机器人正面操作区和驾驶员侧车窗。只改临时相机，输出一张短时Cycles预览；不修改几何/材质、不保存模型。


## T41 R21 Phase 9：驾驶员侧斜视镜头预览（2026-12-29）

- 临时相机(-3.0,-8.5,4.0)m，目标(-4.0,-7.2,1.55)m，28mm；Cycles GPU 1280×720/8 samples，Job 9377d6d38209，退出码0，39.27秒。
- 输出 D:/software/blender/projects/renders/T41_R21/07_lane05_driver_side_oblique_v4.png，1,164,766 bytes，SHA-256 94f73aba6972aae2ce84b52061e39f5b1e15b31bf50325815d7de9abdbacaeb9。
- 机器人正面清晰，但车顶仍占据主体，驾驶员侧车窗未显示；外部机位无法清楚展示交互间隙。镜头不接受。
- R21模型未修改；报告 reports/T41_R21_phase9_driver_side_oblique_v4.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 10：驾驶员眼点POV透窗诊断**。在vehicle_01驾驶员眼点建立临时相机，临时隐藏车身/车顶/车门外壳，只保留驾驶员侧玻璃、窗框和后视镜，检查机器人操作面是否能通过车窗方向看见。仅作交互方向诊断，不改几何/材质、不保存R21模型。


## T41 R21 Phase 10：驾驶员眼点透窗诊断（2026-12-29）

- 驾驶员眼点临时相机(-3.25,-7.2,1.45)m，目标(-4.63,-7.25,1.55)m，20mm；Cycles GPU 1024×768/8 samples，Job 8d734d7aaee9，退出码0，31.17秒。
- 临时隐藏vehicle_01车身/车顶/车轮/灯具等外壳，保留驾驶员侧玻璃、窗框和后视镜；只影响本次内存渲染。
- 输出 D:/software/blender/projects/renders/T41_R21/08_lane05_driver_eye_window_test.png，949,390 bytes，SHA-256 06771ecc266e943d2f0fd52b52f5f4f633aac711125a1ba0c02d0fd74cd3ff1e。
- 机器人操作面已能从驾驶员眼点透过车窗看到，朝向/视线关系得到正向验证。玻璃仍偏蓝雾，左侧窗框侵入画面，需继续优化。
- R21模型未修改；报告 reports/T41_R21_phase10_driver_eye_window_test.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 11：创建R21b并优化驾驶员侧玻璃/视点**。从R21另存R21b，不覆盖R18/R21；只调整vehicle_01驾驶员侧玻璃材质的色调、透射、粗糙度，并轻微移动驾驶员视点相机，减少蓝雾和窗框遮挡。其他车道和共享材质不动，生成一张更高质量的交互效果图。


## T41 R21 Phase 11：R21b驾驶员侧玻璃优化（2026-12-29）

- 从R21另存R21b：D:/software/blender/projects/models/T41_lane05_prototype_r21b.blend，7,026,943 bytes，SHA-256 e5c26232adaca15fff22d673bd76ff46c2e1c6d3023de7dca00955c77d134d82。R18/R21均未覆盖。
- 仅调整vehicle_01目标车窗材质：base color 0.58/0.72/0.78，roughness0.022，IOR1.46，transmission0.98，coat0.08。
- 驾驶员眼点Cycles图 D:/software/blender/projects/renders/T41_R21/09_lane05_driver_eye_clear_glass.png，1200×900/24 samples/GPU，100.89秒，1,317,693 bytes，SHA-256 788acc0bcf7c3b6feded86491ae2d065c20280505244d1589d8e5394a6418141。
- 机器人操作面透过车窗更清晰，蓝雾减轻；右侧窗框仍略侵入。该图为交互细节图，不是完整车道成片。
- R21b保留全部10条车道和完整站点；报告 reports/T41_R21_phase11_r21b_glass_test.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 12：lane_05完整单车道总览最终渲染**。基于R21b，设置较低三分之四总览镜头，确保车道、vehicle_01、白色机器人、island_04/island_05两侧收费亭和雨棚环境同框且主体清晰。只渲染lane_05上下文，使用最终质量Cycles参数；驾驶员眼点图作为交互细节图配套。不得向其他车道复制/铺开。


## T41 R21 Phase 12B：lane_05完整总览Cycles渲染（2026-12-29）

- 脚本 scripts/T41_R21_phase12b_lane05_overview_final.py，commit b91d3fe425e4b694cab78be2c01792c3c4ff8438。
- Job 2a75db21dd78，退出码0，350.11秒；Cycles GPU 1920×1080/48 samples/denoise。
- 输出 D:/software/blender/projects/renders/T41_R21/11_lane05_overview_final.png，2,367,176 bytes，SHA-256 6df169899d482128676f06dfe9894b0234dc2e7549c38294f297b14d0b84a247。
- 基于R21b渲染，模型未修改；完整Blend保留全部10条车道/全站对象，渲染时临时保留286个目标对象。
- 视觉复核：车道、车辆、机器人、道路和雨棚上下文可见，但整体仍偏卡通/偏平；车辆低多边形、道路/雨棚材质过于均匀，总览机器人偏小。**未通过最终视觉验收**。
- 配套驾驶员眼点图 D:/software/blender/projects/renders/T41_R21/09_lane05_driver_eye_clear_glass.png，1200×900/24 samples，SHA-256 788acc0bcf7c3b6feded86491ae2d065c20280505244d1589d8e5394a6418141，确认操作面透过车窗可见。
- 报告 reports/T41_R21_phase12b_overview_final.md/json。


## 当前唯一下一任务

执行 **T41 R21 Phase 13：lane_05局部表面/几何对象空间盘点**。只读检查25块道路板、2个道路主体面、雨棚构件、island_04/island_05收费亭构件和vehicle_01几何的世界坐标包围盒、网格复杂度及材质分配，确定哪些对象真正局限于lane_05，避免精修影响其他车道。只生成审计报告，不修改模型/材质、不渲染。


## T41 R21 Phase 13：lane_05局部对象空间盘点（2026-12-29）

- R21b只读审计，Job 5464e76ab29f，退出码0；源模型SHA-256 e5c26232adaca15fff22d673bd76ff46c2e1c6d3023de7dca00955c77d134d82未改变。
- 1,594对象；lane_05 8、vehicle_01 12、island_04/05 51、road surfaces2、road slabs25、canopy17。
- 车道净宽约3.55m，X[-4.3,-0.75]；lane标线Y[-42,1.245]。
- 两个道路主体面和25块道路板块均为跨车道网格；雨棚17个对象均横跨约46–52m，不能对象级改材质。逐面检查可能实现局部材质。
- vehicle_01车身仅56顶点/108面，窗8/8面、车顶4/2面，低多边形是偏卡通的重要原因；两座收费亭壳体也仅8顶点/12面。所有目标对象mesh data users=1，可做目标专属几何精修。
- 报告 reports/T41_R21_phase13_local_spatial_inventory.md/json；本地JSON105,850 bytes，SHA-256 bf8b980b6f3dfbec1bfdab9097208eb035375e5feba1fc741234ca7a4fadf0d7。


## 当前唯一下一任务

执行 **T41 R21 Phase 14：道路板块/雨棚逐面局部性审计**。逐个计算25块road slab和17个canopy对象每个polygon的世界坐标中心点及包围范围，筛选完全落在lane_05净宽X[-4.3,-0.75]、Y[-42,1.245]的面，判断能否局部赋材质而不影响其他车道；同时只读列出vehicle_01及island_04/05收费亭的Modifier。只生成报告，不修改、不渲染。


## T41 R21 Phase 14：道路/雨棚逐面局部性审计（2026-12-29）

- 脚本 scripts/T41_R21_phase14_face_locality_audit.py，commit d643682346314851755b326fb242fdae03953e33。
- Job 807e8352e792，退出码0；只读检查R21b，未修改模型。
- 25个road slab共330面，lane_05完全包含面0、跨边界相交面20；不允许局部赋材质，避免影响其他车道。
- 17个canopy对象共22,324面；排除全站站名、全宽屋面板、全局立柱后，找到220个可局部赋材质的结构面：standing_seam72、fascia_joint24、diagonal28、vertical56、cross_chord2、cross_brace38。
- vehicle_01有12对象、island_04/05有42个Mesh对象，均无Modifier；目标Mesh data users=1。车身56顶点/108面，亭壳8顶点/12面，可通过小幅Bevel/Weighted Normal改善。
- 报告 reports/T41_R21_phase14_face_locality_audit.md/json；本地JSON1,844,916 bytes，SHA-256 8d540d09ad76cc0d4e4de0ba7515604f6508bba28d13d678196776c8733034bf。


## 当前唯一下一任务

执行 **T41 R21 Phase 15：R21c局部几何/雨棚材质精修**。从R21b另存R21c，不覆盖R18/R21/R21b。只给vehicle_01车身和island_04/05收费亭壳体、屋顶、门板添加小幅Bevel + Weighted Normal；只给已证明属于lane_05的220个雨棚结构面分配新的金属材质。道路板块/道路主体面及其他车道完全不动。生成一次短时Cycles预览，检查后再决定下一轮。


## T41 R21 Phase 15：R21c局部几何/雨棚材质精修（2026-12-29）

- 从R21b另存R21c：D:/software/blender/projects/models/T41_lane05_prototype_r21c.blend，7,037,824 bytes，SHA-256 8ff1a1f9bf93bd8d3242fbedd3e6038e4d858fc04654f61ae888cca866827d84。R21b/R21/R18均未覆盖。
- vehicle_01车身/镜子/格栅增加小幅Bevel+Weighted Normal；island_04/05收费亭壳体/屋顶/门板增加小幅Bevel+Weighted Normal。
- 对220个lane_05局部雨棚结构面赋予独立金属材质：standing_seam72、fascia_joint24、diagonal28、vertical56、cross_chord2、cross_brace38。
- 道路板块/主体面、其他车道、机器人材质、站名标识和全宽屋面板未修改。
- 预览 D:/software/blender/projects/renders/T41_R21/12_lane05_r21c_refinement_preview.png，1280×720/8 samples，32.51秒，1,086,134 bytes，SHA-256 cc72fe2d15b31f9c0808ac52440f5f8ed269191406e101e8c1ac3db2f340ae02。
- 总览视角变化不明显，车辆仍显方正；需用驾驶员眼点近景评估后再决定是否重建车身曲面。未通过视觉验收。
- 报告 reports/T41_R21_phase15_r21c_refinement.md/json。


## 历史任务记录：R21 Phase 16（已被最新机器人单体范围取代）

- 原计划曾安排使用 R21c 做驾驶员眼点/车窗交互诊断。
- 用户随后明确要求当前只做一台机器人本体，不再以车道为目标。
- 因此该 Phase 16 脚本与当前范围无关，禁止执行；R21c 和 lane_05 记录仅保留历史。
- 当前唯一下一任务以文末最新范围调整记录和 shared/state.json 为准：等待用户审阅计划 v1.1，批准后先做 R18 机器人源模型只读预检。

## 2026-12-29 用户最新范围调整：只做一台机器人（计划 v1.1）

- 用户明确调整目标：不再把一条车道作为建模/渲染/验收目标，只制作一台白色自助缴费机器人本体，持续迭代直到用户认可。
- 本决定取代此前“lane_05 单车道样板”执行范围。车辆、收费亭、道路、雨棚、车道、整站场景均不属于当前任务；不做驾驶员窗口交互或车道构图。
- 新计划已覆盖旧版：T41_R21_REALISM_REWORK_PLAN.md（版本1.1）。以R18机器人集合为只读提取源，先核对原始照片和集合依赖，再创建独立robot-only Blend。
- R18源模型：D:/software/blender/projects/models/T41_white_terminal_detail_r18.blend；已记录6,997,616 bytes，SHA-256 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d；机器人集合149个对象。
- 已有R18机器人GLB：D:/software/blender/projects/exports/T41_white_terminal_robot_r18.glb；5,584,592 bytes，SHA-256 e5aaf8bbe8e31998e4b3ba14b3938af7b4aea44b3013ca203bed2d32e07c3e25。可作为交叉核对基线，后续优先从原生Blend集合提取。
- 项目记录中来源包有20张照片，用户此前提及21张；P00/P01需核对实际可访问照片数量和缺失项，不得自行补造。
- 旧计划的R21 Phase16是驾驶员车窗/车道交互诊断，与当前范围无关，不执行。R21c及其文件大小差异仅保留历史，不再阻塞机器人单体任务。
- 本次仅修改GitHub计划和接管文档；没有调用Workstation MCP，没有启动Blender，没有提取集合、修改Blend、创建渲染或导出文件。
- 当前状态：**计划 v1.1 已保存，等待用户审阅。**

### 当前唯一下一步

等待用户审阅 T41_R21_REALISM_REWORK_PLAN.md（v1.1）。收到明确开始指令后，先执行P00只读预检；通过后再进行照片清单和机器人集合依赖审计。


## 2026-12-29 T41 机器人单体 P00-P02：预检、照片清单与依赖审计完成

- 用户已批准开始执行“只做一台白色自助缴费机器人本体”的任务。
- P00：R18源文件存在，6,997,616 bytes，SHA-256 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d，与GitHub记录一致；Blender 5.3.1可启动。已有机器人GLB为5,584,592 bytes，SHA-256 e5aaf8bbe8e31998e4b3ba14b3938af7b4aea44b3013ca203bed2d32e07c3e25。
- P01：本地原始照片目录和CSV manifest均为20张，其中白色机器人照片4张：10正面、11背面、12服务侧门/蓝色灯带、13标识侧/格栅/箭头/反光条/底部线缆。用户此前提到21张，第21张未出现在当前本地来源目录或manifest，标记为未找到。未使用橙色ATS照片代替白色机型结构依据。
- P02：T41_WHITE_TERMINAL集合149对象（142 Mesh、6 Font、1 Curve），使用36种材质、14张packed贴图、SimHei字体packed；无外部library、共享Mesh datablock、实例、外部约束目标或外部Modifier对象目标。
- 关键依赖：29个机器人对象的父级是全站Empty "world"；它还有1,428个非机器人子对象。P03不得把全站Empty带入单体文件，需创建专属root并保持每个对象matrix_world。
- 当前模型几何包围盒为0.906×0.992×2.335m；为模型估算，不是实测物理尺寸。此前0.847m宽度记录已更正。
- Blender Cycles枚举到NVIDIA GeForce 940MX CUDA；OptiX因驱动较旧初始化失败。正式渲染前要显式选择CUDA并短时验证。
- 报告：reports/T41_robot_only_P00-P02_preflight_20261229.md。
- 本轮只读审计；WebP照片11/12在系统临时目录转换预览，原始照片及R18源模型未修改。
- **当前唯一下一任务：P03提取机器人集合，创建models/T41_white_terminal_standalone_r01.blend；原R18不覆盖。**


## 2026-12-29 T41 机器人单体 P03：独立 Blend 提取完成

- 脚本 scripts/T41_P03_robot_only_extract_r01.py，GitHub commit b64b8029adc97418e2c4e0491c66063186d0fce6；本地脚本 SHA-256 DF94C1BDDACE93AB4E4E9CF9B99BD69766BFB8B0AB58C1F106EC65C723221F3A。
- Blender Job a66446dea0bf，退出码0；从R18只读提取T41_WHITE_TERMINAL集合，保存为 D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend。
- 输出5,367,723 bytes，SHA-256 2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076。
- 独立重开验证 Job eace8e9f3b04，退出码0：1个场景、1个集合、150个对象（149机器人部件+1根Empty）；142 Mesh、6 Font、1 Curve；36材质、14张打包图片、SimHei字体打包；所有149个部件均挂接T41_WHITE_01_ROOT。
- 全站Empty world、其1,428个非机器人子对象、站点其他对象、原渲染Rig、相机和灯光均未带入。没有外部library、隐藏对象。
- 机箱主体Mesh包围盒0.906×0.992×2.335m；电源线环使全资产包围盒扩展至1.009×1.267×2.342m。模型原点归一到机箱主体底面中心，电源线相对位置保持。
- 原R18源文件SHA-256仍为 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d，确认未改动。
- 报告：reports/T41_P03_robot_only_extract_r01.md/json；本地脚本生成的结构化报告 D:/software/blender/projects/reports/T41_P03_robot_only_extract_r01.json。
- **当前唯一下一任务：P04 多视角几何差异审计。** 先检查正面、背面、服务侧、标识侧及三分之四角度，不直接盲目加细节。


## 2026-12-29 T41 白色机器人单体 P04：六视角 Cycles GPU 预览完成（差异审计待续）

- 脚本：scripts/T41_P04_robot_only_multiview_render.py；本地大小7,383 bytes，SHA-256 19ed5e3e4131cdef1484c72dc53f9d832d291459bb5e8370e11e295114e89cce。
- Blender 5.3.1；Cycles GPU；显式 CUDA；GPU为NVIDIA GeForce 940MX (Display)。OptiX初始化警告不影响CUDA，六张图均实际渲染成功。
- 六张最终图均768×1024、16 samples：front_r01.png、rear_r01.png、service_r01.png、marking_r01.png、three_quarter_r01.png、top_r01.png；位于D:/software/blender/projects/renders/T41_robot_only/。
- 六张图大小与SHA-256记录见reports/T41_P04_multiview_render_audit_20261229.md/json。
- 背面图先有512×682/8 samples预览，后重新渲染并覆盖为768×1024/16 samples；当前文件哈希为最终版本。
- 各视角的独立JSON渲染报告位于D:/software/blender/projects/reports/T41_P04_<view>_render_r01.json。
- 本轮渲染脚本仅在内存中增加临时相机/灯光/地面，不保存Blend。R01模型仍为5,367,723 bytes，SHA-256 2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076，未修改。
- 初步画面可见：正面上下两组屏幕/交互模块；背面上下检修门；服务侧大面积深灰检修门；标识侧格栅、竖排文字、红色反光条、箭头；三分之四视图可同时检查正面和标识侧。以上仅是画面观察，不是照片还原验收。
- **当前唯一下一任务：完成P04照片10–13与六视角渲染的差异矩阵**，逐项记录照片证据、模型对象名、差异、优先级和修改方式；必要时补底视图。差异矩阵完成前不修改几何。
- 报告：reports/T41_P04_multiview_render_audit_20261229.md/json；新窗口提示词：handover/T41_ROBOT_ONLY_NEXT_SESSION_PROMPT_20261229.md。


## T41 Robot-only P04 差异矩阵完成（2026-12-29）

- 只读清点 Job `725ceb67af1b` 退出码0；R01哈希前后保持不变。
- 独立资产集合150个对象（含根Empty），149个设备部件：142 Mesh、6 Font、1 Curve；36种材质。
- 四张原始照片10–13均已与对应Cycles渲染逐项对照；照片和渲染SHA-256见P04差异矩阵报告。
- 正面双屏/交互区、背面双检修门、服务侧单扇门/蓝灯带、标识侧格栅/文字/箭头/电缆均有对应对象；未发现其他可明确证明的几何缺件。
- 唯一明确缺口为标识侧红色反光条过短：`T41_R5_marking_red_reflector` 当前尺寸0.036×0.008×0.273m，世界Z约0.5685–0.8415m；照片比例估算建议长度0.50–0.60m，中心Z约0.70m。
- 服务侧门板偏灰、蓝色灯带偏暗，标识侧面板/红色反光条偏淡，归入后续PBR材质校准，不混入R02几何修改。
- 未补底视图：当前照片没有设备底面证据，照片13已能核对可见线缆；不凭空添加脚轮/支脚。
- 详细报告：`reports/T41_P04_photo_discrepancy_matrix_20261229.md`；JSON：`reports/T41_P04_photo_discrepancy_matrix_20261229.json`。
- **下一任务唯一为R02：从R01独立复制，只调整红色反光条长度/垂直范围；保留R01。**



## 2026-12-29 T41 P04 补充底视角核验

- GitHub 中已有的 P04 照片—模型差异矩阵此前已完成；本次先核对现有记录，没有重复建立第二份矩阵。对原始照片10–13及六视角渲染进行了复核，结论与既有矩阵一致。
- 为辅助查看底部线缆，额外执行 `scripts/T41_P04_robot_only_bottom_render.py`。GitHub commit `f747092e6ffb1a8d7e4bf2b54ae0c5e9deb282f9`，本地脚本 SHA-256 `a3d8e57105690acb8b5d0b4442dbd1d0d783853ff5ba18df62df0a1ff56845fa`。
- Blender Job `57a5ecc1a6f0`，退出码0；Cycles GPU/CUDA，768×1024，16 samples，耗时14.93秒。输出 `renders/T41_robot_only/bottom_audit_r01.png`，740,285 bytes，SHA-256 `86d0866d1e5af2cad53df3085286777094340263ed060c158c10d0adf9fa53a8`。
- 底视图确认现有电缆环的底部引出及回环形态；无设备底面实拍照片，不推断脚轮、支脚或其他底部结构。该检查不改变原差异矩阵结论。
- R18 与 R01 SHA-256 均未改变；P04 仍只有一个明确几何差异：`T41_R5_marking_red_reflector` 过短。服务侧门板/蓝色灯带及标识侧颜色差异留待 PBR 材质校准。
- **P04 已完成；唯一下一任务为 R02：从 R01 独立复制，只调整红色反光条的 Z 向长度/垂直范围，保留 R01。**


## 2026-12-29 当前断点校正：R02 已生成，待独立验证

- P04 照片差异矩阵已完成，补充底视角检查也已完成；R01 未修改。P04 唯一确认的几何缺口仍为 `T41_R5_marking_red_reflector` 过短。
- 最新 `shared/state.json` 已记录 R02 新输出：`D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend`，5,367,733 bytes，SHA-256 `7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。
- Workstation 元数据检查 Job `de2ac711223f`（exit 0）确认文件存在、大小和 SHA-256 与状态记录一致；**尚未执行 Blender 独立重开验证**。
- 当前唯一下一任务：独立重开 R02，验证149个设备部件、反光条目标尺寸0.036×0.008×0.55m且中心Z约0.70m、其他对象与R01一致、R01哈希不变。验证 Job 不渲染、不重建R02。


## T41 Robot-only R02 红色反光条修正完成（2026-12-29）

- 原有 `T41_white_terminal_standalone_r02.blend` 已存在，未覆盖。只读审计显示148个集合对象（含根Empty）、147个设备部件（140 Mesh、6 Font、1 Curve），反光条仍为0.273m，因此不作为本轮输出。
- 新输出：`D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend`，5,367,733 bytes，SHA-256 `7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。
- 建模脚本 `scripts/T41_R02_extend_marking_reflector.py`，commit `71406b28e2b6ea2c073c680496aff0c844fbc64e`；Job `3a60b71874df` 退出码0。
- 只修改 `T41_R5_marking_red_reflector`：尺寸由0.036×0.008×0.273m调整为0.036×0.008×0.550m，中心Z由0.705m调整为0.700m；X/Y尺寸、位置和材质不变。
- 独立重开验证脚本 `scripts/T41_R02_reflector_fix_verify.py`，commit `aac222b4ace2f3c3381d895e1ffc65971fb3cd51`；Job `1f2de93ea9a5` 退出码0。149个设备部件完整；与R01清点数据逐对象比较，除目标反光条Z向几何外，其他对象属性均一致；R01 SHA-256未变化。
- 报告：`reports/T41_R02_reflector_fix_report_20261229.md` 与同名JSON；本地建模/验证机器报告分别为 `T41_R02_reflector_fix_geometry_report.json`、`T41_R02_reflector_fix_verification.json`。
- 本批次尚未渲染，未进行用户验收，也未完成物理1:1实测。
- **下一任务唯一为：** 使用R02单独渲染标识侧近景，核对反光条与照片13；不修改Blend，不顺手进行PBR调整。



## T41 R02 标识侧近景核验完成（2026-12-29）

- 脚本 `scripts/T41_R02_marking_closeup_render.py`，commit `badf0c9167eb5204203144b747dd0c991a68aa6e`；Job `8594c651452a` 退出码0。
- 从已独立验证的R02生成标识侧反光条近景：1024×1280，Cycles GPU/CUDA，32 samples，NVIDIA GeForce 940MX，耗时63.184秒。
- 图片：`D:/software/blender/projects/renders/T41_robot_only_r02/marking_reflector_closeup_r02.png`，1,374,089 bytes，SHA-256 `aa76b8e996070b4a71f5896bf58aa8a03f298cebde4697190d6682a8367a9bce`。
- 与照片13并排检查后，反光条长度、上下端点和与竖排文字/箭头的相对关系基本吻合，不需要继续修改几何。
- 渲染中红色反光条偏粉、标识侧深色面板偏灰，留待P11材质校准。本次渲染没有保存Blend，R02 SHA-256前后不变。
- 报告：`reports/T41_R02_marking_closeup_report_20261229.md` 与同名JSON。
- **下一任务唯一为P05：** 主机外壳与整体比例审查，重点检查机箱轮廓、顶部、侧板、底座、圆角、板厚和接缝；只修正照片可证明的偏差。



## 2026-12-29 T41 P05 主机外壳与整体比例审查完成

- 输入 R02：`D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend`，5,367,733 bytes，SHA-256 `7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。
- 脚本 `scripts/T41_P05_outer_shell_audit_render_r02.py`，GitHub commit `cdcb8c40c3d6a3512500412d41fb3e821f952e60`，本地 SHA-256 `03a8455aed06cd0ac59c81960ad81274596bac22fd4ac03ac629534a09bb18a8`。Job `d16988866d24` 退出码0。
- Cycles GPU/CUDA，NVIDIA GeForce 940MX，768×1024，16 samples；完成正面、背面、服务侧、标识侧、三分之四、顶部共6张检查图，总耗时102.614秒。输出目录 `renders/T41_robot_only_p05/`。
- 外壳清点：主机箱世界包围盒0.72×0.90×2.08m；顶盖0.68×0.86×0.055m，四周内缩20mm；底座0.745×0.925×0.15m，四周外扩12.5mm。主机箱/顶盖/底座已有8/10/18mm、3段倒角。正面面板、侧板、服务侧门和背面框均已分层。
- 对照原照片10–13，没有发现能明确证明的外壳缺件或轮廓缺陷。服务侧门宽度比例存在低置信度疑点，但照片为斜视角；顶部无正上方实拍，板厚/圆角半径无可靠测量依据。没有足够证据修改几何。
- R02 渲染前后 SHA-256 未变；未保存 Blend、未修改几何或材质、未创建 R03。P05 外壳审查完成，非最终用户验收。
- 报告：`reports/T41_P05_outer_shell_review_20261229.md/json`；机器报告 SHA-256 `8f9b9f02ccaa0fdc12b5dcee270616f7a605d9c3fd7575562e799a49f78155ec`。
- **下一任务唯一为 P06 正面交互功能区审查**：对照照片10检查上下屏幕/玻璃、凹位、卡槽/ETC、二维码窗、按钮、标签、扬声器和通风孔；每次一个部件组。PBR留到P11。


## 2026-12-29 T41 P06-A 正面上下屏幕组件审查

- 使用R02执行正面近景Cycles/CUDA渲染：`renders/T41_robot_only_p06/front_display_closeup_r02.png`，1,465,047 bytes，SHA-256 `bb8cd8c91b575a1e3abe06b4df490d874197d3e0d0e6e24fd59ae0e62c5f3fb0`。Job `029ce183896d`退出码0；1024×1280、32 samples，46.075秒。
- 脚本 `scripts/T41_P06A_front_display_audit_r02.py`，commit `d2424f3bb34210873f4d8a0e0450d896970395fb`，本地SHA-256 `fd2a32344305a3bf050bb430b24eb65a8b8348d2763c346e91b51c2ba77da461`。
- 上下屏幕各自具备外围框/边框/玻璃三层：0.560×0.420m、0.510×0.380m、0.450×0.320m；中心Z=1.725m和0.905m，间距0.820m。与照片10的布局大体吻合，暂无明确几何修改依据。
- 渲染中的屏幕玻璃/UI偏亮、对比度偏低，留待P11材质/屏幕外观校准。R02哈希未变；未保存Blend、未改几何或材质。
- 报告：`reports/T41_P06A_front_display_review_20261229.md/json`；机器报告SHA-256 `dce13e69fe30aa5107aa645b0cafc4f0173e1265607a6ac9be7f588cb89765ff`。
- **下一任务唯一为P06-B：正面卡/ETC/二维码交互组件审查**，按照片10核对上下卡片区、ETC壳体/显示玻璃/传感器、二维码框/窗口、凹位、引导条和标签。


## 2026-12-29 T41 P06-B 正面卡/ETC/二维码组件审查

- R02近景输出：`renders/T41_robot_only_p06/card_etc_qr_closeup_r02.png`，1,478,957 bytes，SHA-256 `88a34e833c4d62cff82782c457ffe964e25cc68a346ed54d8d0c8c753eab998a`。Job `6079f062af6e`退出码0；1024×1280、32 samples，66.217秒。
- 脚本 `scripts/T41_P06B_card_etc_qr_audit_r02.py`，commit `adbaea6e75ef467b7acab6f76ea6744ebcd2c66e`，本地SHA-256 `6af55e8495e9aa272c6ad5d16fa98e7e271c216bed1f6a57fe96b9de17ddc552`。
- 上下两组共32个对象已清点：卡片面板/凹位/暗腔/黄色导向件、ETC读写器壳体/显示玻璃/传感器、二维码区域/外框/图案、说明条均存在。与照片10的左卡/中ETC/右QR布局基本吻合，无明确几何修改依据。
- R02哈希未变；未保存Blend、未改几何或材质。小字/二维码清晰度和材料外观留后续处理。
- 报告：`reports/T41_P06B_card_etc_qr_review_20261229.md/json`；机器报告SHA-256 `58257268999e27980406600239f9568c6f2f41ab066a7ea547310302c0b0fc7b`。
- **下一任务唯一为P06-C：正面摄像头、品牌标识、扬声器和通风孔审查。**


## 2026-12-29 T41 P06-C 中断检查点

- P06-C 三张近景渲染完成：品牌/扬声器条带、摄像头微距、扬声器微距；Job `544a410ac9f7`退出码0，Cycles GPU，NVIDIA GeForce 940MX，总耗时92.38秒。
- 三张图路径：`renders/T41_robot_only_p06/front_brand_speaker_strip_r02.png`（885,681 bytes，SHA-256 `3880836b4113c12ef31de49238341ad758b36430a9bbbed6b644e268bb1fea1b`）；`front_camera_macro_r02.png`（545,780 bytes，SHA-256 `33ab3cb990bcd1b188343f07db27702ff5bc2383ef4200aae91044394ef3a755`）；`front_speaker_macro_r02.png`（584,787 bytes，SHA-256 `c80ea95e0ac8d660bb6144768d9790529d56acbcd158eddf89cbd5212e0b5e50`）。
- 机器报告 `D:/software/blender/projects/reports/T41_P06C_front_camera_brand_speaker_r02.json`，7,530 bytes，SHA-256 `c0375342f0696c0928af134ff349c4c71149821044f732832588cb0f71057663`。
- 摄像头三层镜头/装饰圈、品牌贴花/图形/文字、上下扬声器网格、上下chevron网格均有对象。每个扬声器网格672 vertices/56 polygons；每个chevron网格288 vertices/216 polygons。拓扑连通组件数尚未检查。
- 照片10放大局部约有三排、每排七个箭头形开口（约21个），待与模型拓扑核验。
- 已建立 `scripts/T41_P06C_vent_geometry_inspect.py`，但未复制到工作站、未执行。**P06-C仅渲染完成，不能标记审查完成。**
- R02哈希前后不变；未保存Blend、未改几何/材质。详细检查点见 `reports/T41_P06C_interruption_checkpoint_20261229.md/json`。
- **恢复后的唯一第一步：执行只读拓扑审查，再完成照片10对照。**


## 2026-12-29 T41 P06-C 照片10格栅审查与 R03 修正完成

- 只读拓扑脚本 `scripts/T41_P06C_vent_geometry_inspect.py` 已执行，Job `fd42ca66367d`，Blender 5.3.1，exit_code=0。R02 SHA-256核验为 `7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。
- 照片10显示上下两组箭头格栅，每组3行×7个箭头。R02每组实际只有3行×6个箭头（36个斜臂组件=18个完整箭头）；另有上下两组7×8圆孔网格（每组56个连通组件），在照片10对应白色面板区域没有依据。
- R02→R03仅做照片证据支持的正面格栅修正：两组箭头均补为3×7=21个完整箭头；删除两组没有照片依据的圆孔网格。其他几何和材质未修改。
- R03路径 `D:/software/blender/projects/models/T41_white_terminal_standalone_r03_p06c_photo10_grille_fix.blend`，5,363,592 bytes，SHA-256 `d8775cba9fe88f555989960bb7a725064332d8ff64b16ce9c7e121c4fe2e1c84`。资产对象数149→147。
- 独立验证脚本 `scripts/T41_P06C_verify_r03.py`，Job `813b7b6e0d53`，exit_code=0，PASS；重新打开R03后核验两组各42个斜臂组件、21个箭头、3行×7列，圆孔对象不存在。
- R02保持不变，SHA-256仍为 `7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。没有重复近景渲染。
- 对照图：`D:/software/blender/projects/reports/T41_P06C_photo10_vs_R02_front_strip.jpg`，8,179 bytes，SHA-256 `f3ae9cf15ec6dec822f5df0097b4f32c742d0ed30e52c67e180ab0506d22d166`。
- 报告：`reports/T41_P06C_photo10_grille_review_20261229.md/json`。
- 当前工作模型已更新为R03。**下一任务：P07机器人侧面与侧标识审查**，仅机器人本体。


## 2026-12-29 T41 P07 侧板与侧面标识照片审查完成（R04）

- 以已验证R03为输入，只对照用户原始照片12（服务侧）和照片13（标识侧）。没有扩大到收费站其他设施，没有购买或调用付费资产。
- 复用已有R01标识侧全高图、R02 P05标识侧/服务侧全高图；R03与R02的37个侧面相关对象几何签名一致，因此不重复渲染。
- 只读审查脚本 scripts/T41_P07_side_panel_marking_audit_r03.py，commit 63c91083b60f58946e4b1e1892ca100d17d82e52；R02 Job d41e385503e1、R03 Job 588d38e6fe8e，均exit_code=0。服务侧门板/门框/分缝/把手/六个边缘连接件/蓝色灯带均存在；标识侧格栅/细网/传感器窗/竖排文字/箭头/线缆均存在。服务门宽度受照片12斜视透视影响，不做无依据修改。
- 重要纠正：P04此前估计反光条0.50–0.60m是错误的。照片13中反光条约占标识侧板高度14%；R01原始0.273m约占15.1%，吻合；R02/R03的0.55m约占30.4%，约长2.2倍。R02近景裁切了整块面板，不能用于全高比例判断。P04和历史R02近景报告已添加P07更正说明。
- 仅将 T41_R5_marking_red_reflector 从0.036×0.008×0.550m、中心Z=0.700m恢复为0.036×0.008×0.273m、中心Z=0.705m。R03另存R04；其他146个资产部件签名未变，未改材质/贴图。
- R04：D:/software/blender/projects/models/T41_white_terminal_standalone_r04_p07_reflector_ratio_fix.blend，5,362,578 bytes，SHA-256 7ddf1ea3b6033e2444d4d32762a57e57bc2ebfe06579b6a53fb704bf7ebf001a。R01/R02/R03基线SHA均保持不变。
- 独立验证脚本 scripts/T41_P07_verify_r04.py，commit 0f2039cccbb068e2511236d2c7ddfd2dad61b224，Job 3a1aa0022325，exit_code=0，PASS；重新打开R04并比对42个非目标审查对象（集合包含侧面、门板、格栅及线缆等相关部件）。
- 没有新渲染。报告 reports/T41_P07_side_panel_marking_review_20261229.md/json。照片13对照图本地路径 D:/software/blender/projects/reports/T41_P07_photo13_reflector_ratio_comparison.jpg。
- 当前工作模型更新为R04。**下一任务：P08机器人背面与服务侧可见五金/接口审查**，仅单台机器人。


## 2026-12-29 T41 P08 背面与服务侧照片审查完成（R04保持当前）

- 仅对照用户原始照片11（背面）和照片12（服务侧），没有扩大到收费站设施。
- 背面已具备上下两扇检修门、门框/门缝、每扇门左侧把手/锁板及右侧两个铰链；照片可见结构与R04对象位置、数量相符。没有足够证据修改门板比例或五金位置。
- 服务侧已有深色门板、金属门框、纵向蓝色灯带、中央把手/底板和六个边缘连接件。远侧部分被透视遮挡，不能证明缺件，不修改。
- 照片11/12未清楚显示额外USB、网口、电源插座或I/O端口；R04已有电缆护线套和电缆环，不根据设备用途臆造新接口。
- P08只读审计脚本 scripts/T41_P08_rear_service_photo_audit.py，commit eb367c4e314d814479d44e2d663190354324da9b，本地SHA-256 8decdee7f870eb224438529bc697314366fcdf6759b359013f37bbe81e1004bd。R02 Job 21a2890e69d6、R03 Job f6fae485ef0b、R04 Job 7b517875bb31，均exit_code=0。
- R02/R03/R04背面与服务侧几何签名一致：203b91fa9bd61a68f045288111fe06d2cb5bac74f9fa73854639497d67e78ae2。28个预期关键对象全部存在。
- 复用P05既有R02背面/服务侧Cycles渲染；P05记录确认输入R02哈希正确且渲染未修改Blend。因P08签名一致，无需重复渲染。
- 没有几何、材质、贴图或Blend修改；不创建R05。R04继续为当前工作模型，R01–R04保留。
- 报告 reports/T41_P08_rear_service_photo_review_20261229.md/json。
- **下一任务：P09顶部、底座和线缆审查**，仅单台机器人；不添加照片未证实的脚轮、调平脚或锚固件。


## 2026-12-29 — T41工作流升级至3.0（P08历史审查保留，A01待开始）

- 发现并读取最新GitHub文件 T41_R21_REALISM_REWORK_PLAN.md v3.0 与 T41_EXTERNAL_ASSEMBLY_COMPLETION_RULES.md v3.0。它们取代旧P00-P17阶段流程。
- 本轮P08背面/服务侧照片审查和只读几何核对已完成，报告保留为历史证据；但P08不等于新规则下任何总成已完成用户验收。
- 新规则下已验收总成数量仍为0。R04继续是工作基线，R01-R04保留。
- 旧P09顶部/底座任务不再独立执行；顶部、底座及线缆内容并入A07/A08总成闭环。
- **唯一下一任务：A01主体外壳总成。** 从R04开始，按原始照片完成结构/细节、最终材质与贴图、Cycles高质量渲染、装机状态检查和用户验收。用户明确认可A01前，不开始A02。
