# T41 R12 Cycles 灯光平衡与细节视图修正

日期：2026-12-28

## 模型

- 输入：T41_white_terminal_cycles_r11.blend
- 输入SHA-256：69e98d53953f78ec50454ef718875c75939fc3e3659c2b16307840eff618b061
- 输出：T41_white_terminal_cycles_r12.blend
- 输出SHA-256：185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0
- 输出大小：6,982,241 bytes
- 场景：1,586 objects；机器人集合144 objects / 138 Mesh；渲染Rig 10 objects。
- R11输入保持不变，未修改收费站几何。

## 灯光调整

- Sun：2.0 → 1.35
- Key：2800 → 1600
- Fill：1350 → 800
- Rim：1750 → 1000
- Lane：950 → 600
- World strength：0.38 → 0.28
- Exposure：-0.25 → -0.55

## 细节视图修正

- 全站总览、目标车道视图保留完整站点场景。
- 机器人正面、服务侧、标识侧改为隔离式产品近景，临时使用中性地面和软箱灯，避免收费亭立柱及周边设备遮挡。
- 临时地面在渲染后清理，不写入R12模型。
- 输出五张Cycles检查图：renders/T41_r12_cycles/。
- HTML检查页：deliverables/T41_R12_cycles_review.html。

## 渲染参数

- CUDA GPU：NVIDIA GeForce 940MX。
- OpenImageDenoise。
- 全站总览：1280×720 / 16 samples。
- 目标车道：1280×960 / 24 samples。
- 三个机器人细节视图：900×1200 / 24 samples。
- 模型保存默认值：128 samples。

## 当前结论

R12已修正R11的过曝和服务侧遮挡问题，形成可用于后续高分辨率渲染及GLB导出的灯光检查基线。其他站点资产仍沿用原有材质；机器人绝对尺寸仍未通过厂家图纸或现场测量验收。
