# T41 R02 标识侧红色反光条几何修正

- 日期：2026-12-29
- 状态：**新 R02 几何修正已保存并独立重开验证通过；近景渲染待执行**
- 输入基线：`D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend`
- 输入大小：5,367,723 bytes
- 输入 SHA-256：`2502324885bcd68260dee019cc4898ba1e4b2afae6346dfa764945a97c232076`

## 1. 先处理已有 R02 文件冲突

本轮建模前发现本地已有 `T41_white_terminal_standalone_r02.blend`，因此没有覆盖它。只读审计结果：

- 大小：5,365,767 bytes；SHA-256：`d9dbd7edd0019c5e340e70367f425ef99becda6085d122a8200f2da1e1635fbd`。
- 机器人集合148个对象（含根 Empty），147个设备部件；140 Mesh、6 Font、1 Curve。
- `T41_R5_marking_red_reflector` 仍为 0.273m，未包含本轮所需的反光条修正。
- 该文件与R01的设备部件数量不同，不能作为本轮输入，也不能覆盖。

因此本轮输出使用独立文件名 `T41_white_terminal_standalone_r02_reflector_fix.blend`，保留R01和原有R02候选文件。

## 2. 本轮唯一几何修改

只修改对象：`T41_R5_marking_red_reflector`。

| 项目 | 修正前 | 修正后 |
|---|---:|---:|
| 世界尺寸 X | 0.036m | 0.036m |
| 世界尺寸 Y | 0.008m | 0.008m |
| 世界尺寸 Z | 0.273m | 0.550m |
| Z 中心 | 0.705m | 0.700m |
| Z 范围 | 0.5685–0.8415m | 0.425–0.975m |

修正依据是照片13中反光条约占机身可见高度四分之一，而原模型约占12%。0.55m为照片比例估算值，仍需用近景渲染对照，不是厂家尺寸。

未修改反光条的横向位置、厚度、材质；未修改任何其他对象的几何、变换或材质。

## 3. 执行与独立验证

### 建模 Job

- 脚本：`scripts/T41_R02_extend_marking_reflector.py`
- GitHub commit：`71406b28e2b6ea2c073c680496aff0c844fbc64e`
- 本地 SHA-256：`4ac0191791be9e96d42b3d0d92576c352f175e94ab42d0d1a19c7e9498ea15c1`
- Job：`3a60b71874df`
- 退出码：0
- 输出：`D:/software/blender/projects/models/T41_white_terminal_standalone_r02_reflector_fix.blend`
- 输出大小：5,367,733 bytes
- 输出 SHA-256：`7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c`

### 独立重开验证 Job

- 脚本：`scripts/T41_R02_reflector_fix_verify.py`
- GitHub commit：`aac222b4ace2f3c3381d895e1ffc65971fb3cd51`
- 本地 SHA-256：`e42be30b437448b1208da8dd34433315f82114ffe15f24a48a142ee92dce5a26`
- Job：`1f2de93ea9a5`
- 退出码：0
- Blender 5.3.1重新打开R02成功；SHA-256与建模输出一致。
- 149个设备部件全部存在：142 Mesh、6 Font、1 Curve。
- 逐对象对照R01清点报告：除目标反光条的Z向几何外，其他对象的名称、类型、父级、位置、尺寸、包围盒、网格数量、材质和渲染隐藏状态均一致。
- R01源文件 SHA-256 仍为原值；R01未修改。

验证报告：`D:/software/blender/projects/reports/T41_R02_reflector_fix_verification.json`，1,254 bytes，SHA-256 `f868a2ef653a7200ba794fd264412d708aa11fcea8cd139193748f8ab8536a05`。

建模报告：`D:/software/blender/projects/reports/T41_R02_reflector_fix_geometry_report.json`，1,287 bytes，SHA-256 `6c66ffe1046e880864eca22c2f1df82d8a74edb9ec4025e97b7536b543f5ad0c`。

## 4. 当前边界与唯一下一步

- 本轮只完成几何修改与独立结构验证，没有渲染、导出或打包。
- **唯一下一任务：** 对R02执行一次标识侧近景 Cycles/CUDA 渲染，检查红色反光条长度、上下端点和与文字/箭头的相对关系；渲染使用独立 Job，不修改 Blend。
- 近景对照通过后，再决定是否继续其他几何或进入PBR材质校准。
- 用户验收尚未完成；绝对物理尺寸1:1仍未实测验收。


## P07 后续照片比例复核说明（2026-12-29）

本报告记录的是历史R02构建过程。P07重新对照照片13与R01/R02全高标识侧视图后，确认当时将反光条延长至0.55m的估算不正确：照片比例约14%，R01原始0.273m约15.1%更吻合。R02/R03的0.55m约30.4%，明显过长。R04已从R03另存并将该对象恢复为0.273m、中心Z=0.705m；R02/R03均保持原样。详见`reports/T41_P07_side_panel_marking_review_20261229.md`。
