# T41 R10 白色机器人 PBR 材质阶段记录

日期：2026-12-28

## 模型基线

- 输入：D:/software/blender/projects/models/T41_white_terminal_geometry_r8.blend
- 输入SHA-256：1933ea72e0d74a51d4834bc1977258a1296f37256174584b3dd6091b7c173109
- 输出：D:/software/blender/projects/models/T41_white_terminal_pbr_r10.blend
- 输出SHA-256：aed927c9c5062a0ccddf0a82f0d2fa7ee57d7755107f9214585067ff6b98d04c
- 输出大小：6,949,010 bytes
- 场景：1,576 objects；机器人集合144 objects / 138 Mesh
- R8输入未改变；机器人集合以外对象及材质槽保持不变。

## PBR 材质

| 部位 | 材质处理 |
|---|---|
| 白色柜体 | 白色粉末喷涂金属，金属度0.28、粗糙度0.29，微弱橘皮微纹理 |
| 白色操作模块 | 半哑光白色工程塑料 |
| 正面深色面板/标识侧 | 深石墨涂层金属 |
| 银色边框、铰链、紧固件 | 拉丝铝、亮铝和深色阳极氧化铝 |
| 屏幕玻璃 | 深色低粗糙度玻璃，保留屏幕图像层 |
| 屏幕UI | 保留原始图片纹理并增加柔和自发光 |
| 服务侧蓝色灯条 | 蓝色发光材质，Emission Strength 2.2 |
| 顶部红色警示灯 | 红色半透明灯罩和弱自发光 |
| 标识侧红色反光条 | 独立红色反光材质，不与警示灯共用 |
| 底座 | 黑色橡胶，增加细微表面纹理 |
| 品牌、中文标识、二维码 | 保留原始打包纹理，调整为印刷表面粗糙度 |

屏幕UI平面向玻璃后方调整8mm，使玻璃反射层位于UI前方。原始贴图未替换或丢弃。

## Cycles 测试

- 渲染器：Cycles
- GPU：NVIDIA GeForce 940MX，CUDA可用
- OptiX：因当前驱动版本过旧不可用
- 保存的场景默认参数：GPU / CUDA，128 samples，OpenImageDenoise
- 本批材质测试：48 samples，900 × 1200，OpenImageDenoise
- 测试图：
  - renders/T41_r10_material_test/01_front_pbr_test.png
  - renders/T41_r10_material_test/02_service_pbr_test.png

## 下一阶段

R10只完成机器人材质节点和两张中近景测试，不代表最终写实效果。R11将继续校准白色外壳曝光、红色警示灯饱和度、屏幕玻璃反射，并建立收费站环境的Cycles灯光和最终相机，渲染目标车道及全站视图。

机器人绝对尺寸仍为照片比例估算，物理1:1验收未通过。
