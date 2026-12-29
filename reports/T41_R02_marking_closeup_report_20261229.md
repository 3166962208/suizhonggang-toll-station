# T41 R02 标识侧反光条近景渲染核验

- 日期：2026-12-29
- 状态：**近景渲染完成；反光条几何比例与照片13基本吻合；PBR颜色差异保留**
- 输入模型：`D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend`
- 模型大小：5,367,733 bytes
- 模型 SHA-256：`7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`

## 1. 渲染执行

- 脚本：`scripts/T41_R02_marking_closeup_render.py`
- GitHub commit：`badf0c9167eb5204203144b747dd0c991a68aa6e`
- 本地脚本 SHA-256：`e616dc8e324ebdabca1664766e7ad00bc47822323d637feba0af9801985038e3`
- Job：`8594c651452a`，退出码0
- Blender：5.3.1
- 渲染器：Cycles
- 设备：GPU / CUDA
- GPU：NVIDIA GeForce 940MX (Display)
- 分辨率：1024×1280
- Samples：32
- 渲染耗时：63.184秒
- 输出：`D:/software/blender/projects/renders/T41_robot_only_r02/marking_reflector_closeup_r02.png`
- 图片大小：1,374,089 bytes
- 图片 SHA-256：`aa76b8e996070b4a71f5896bf58aa8a03f298cebde4697190d6682a8367a9bce`
- 机器报告：`D:/software/blender/projects/reports/T41_R02_marking_reflector_closeup_render.json`，1,095 bytes，SHA-256 `603a6be83ddc2207aa112f66aa5231342b8f2bdaab0e6f4bfd626f1d3f36974a`

OptiX/HIP 初始化警告不影响本轮 CUDA GPU 渲染；报告明确记录 CUDA 设备已枚举并完成渲染。临时相机、灯光和地面没有保存回 Blend。

## 2. 与照片13的近景对照

- 红色反光条从原模型0.273m延长至0.550m后，其相对机身高度、上下端点及与竖排文字/方向箭头的关系已接近照片13。
- 当前几何不需要继续加长；本轮不再修改反光条尺寸或位置。
- 渲染中反光条颜色偏粉、饱和度不足；标识侧深色面板也比照片偏灰。这是材质/发光表现差异，归入P11 PBR校准，不在本次几何任务中处理。
- 该图是局部几何核验图，不是最终展示渲染，也不代表整个机器人视觉验收通过。

## 3. 模型保护与下一步

- 渲染前后R02 Blend SHA-256保持不变：`7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`。
- R01原始基线保持不变；原有不合格R02候选也未覆盖。
- **当前下一阶段：P05 主机外壳与整体比例审查。** 先对照照片检查机箱轮廓、顶部、侧板、底座、圆角、板厚和接缝；只有照片能证明的偏差才允许修改。PBR颜色差异留待P11。
- 用户验收与物理1:1实测验收仍未完成。


## P07 后续全高比例复核更正（2026-12-29）

**本报告中“0.55m反光条与照片13比例吻合”的判断已被P07全高照片对照推翻。** 本近景相机裁切了整块标识侧面板，不能用该图判断反光条相对整机的高度比例。P07重新对照照片13、R01全高渲染和R02全高渲染后确认：照片中反光条约占标识面板高度14%；R01原始0.273m约占15.1%，与照片吻合；R02/R03的0.55m约占30.4%，明显过长。

已从R03另存R04，将`T41_R5_marking_red_reflector`恢复为0.036×0.008×0.273m，中心Z=0.705m。R02/R03均未覆盖。最终状态及独立验证见`reports/T41_P07_side_panel_marking_review_20261229.md`。
