# T41 R18 底部电源线细节补齐与 GLB 验证

日期：2026-12-29

## 参考依据与建模判断

- 对照用户原始照片 12（服务侧）和 13（标识侧）底部区域，照片可见黑色橡胶底座下方有一段黑色电缆环/线缆，落在地面上。
- R16 模型原有黑色橡胶底座，但没有 cable / wire / cord / conduit 等对象；照片未显示明确脚轮或独立调平脚，因此不凭空添加轮子或支脚。
- R18 只补齐照片可见的底部线缆，不改动机器人外壳、底座、收费岛、车辆或站点其他资产。

## 几何修改

- 从 R16 派生新文件 models/T41_white_terminal_detail_r18.blend；R16 源文件 SHA-256 ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28 保持不变。
- 新增3个对象：T41_R18_power_cable_loop、T41_R18_power_cable_grommet_01、T41_R18_power_cable_grommet_02。
- 电缆直径约15mm，两个出线护套直径约38mm；走线、尺寸和落地环均为照片估算，不是厂家加工图或现场测量。
- 机器人集合从146 objects 增至149 objects；其他场景对象变换、隐藏状态、数据块及集合归属均未改变。
- R18 Blend：6,997,616 bytes，SHA-256 e22ba532199bab5bc5fa728970b71991f9f220dd690217485fad699274ced80d。

## Cycles 近景渲染

- 文件：renders/T41_r18_detail/01_power_cable_detail_r18.png
- 1200×900，32 samples，Cycles / CUDA / NVIDIA GeForce 940MX / OpenImageDenoise。
- 用时约72秒；OptiX因驱动版本过旧无法初始化、HIP动态库不可用，但 CUDA 渲染成功完成。临时地面与相机只用于渲染，没有保存进模型。
- PNG：893,264 bytes，SHA-256 806b97ef384e6bcf2073342ef84dec39074774ed380d09d91be2949638019728。

## GLB 导出与重导入

- 完整站点 GLB：exports/T41_suizhonggang_full_station_r18.glb，16,215,168 bytes，SHA-256 c3f2f4c6e82882d5b669f2077505799ebfa114ae40efcfd6674dee36f394bd70；1,579 nodes / 935 meshes / 372 materials / 27 textures / 25 images；0 normalTexture、0 tangent、0 camera/light。
- 机器人 GLB：exports/T41_white_terminal_robot_r18.glb，5,584,592 bytes，SHA-256 e5aaf8bbe8e31998e4b3ba14b3938af7b4aea44b3013ca203bed2d32e07c3e25；149 nodes / 149 meshes / 36 materials / 15 textures / 14 images；0 normalTexture、0 tangent、0 camera/light。
- 两份 GLB 均由 Blender 5.3.1 重新导入成功。机器人模型中3个新线缆对象均存在；完整站点1,579 objects / 935 meshes，机器人149 objects / 149 meshes。
- 导出仍会对部分透明贴花提示多 shader socket；该提示已在 R17 追溯为同一图像节点复用 Base Color/Alpha，不是多张不同图片冲突。R18继续保留正确透明连接。切线属性关闭，因为没有 normalTexture。

## 浏览器查看

- 查看器：deliverables/T41_R18_viewer.html，6,398 bytes，SHA-256 63747ac96b9757f49c8f63f261d027d2e7ed483d067a04030a91ecd99c0f3dab。
- 查看器、完整站点 GLB、机器人 GLB、线缆 Cycles 近景 PNG 均通过本地 HTTP 200。
- Chrome Headless 机器人模式截图成功：deliverables/T41_R18_browser_robot.png，139,282 bytes，SHA-256 c72a3b9571615a702f1e8a28444c124e927558ab96149b9f324e9e9b69c43afb。
- 全站没有重复做 Cycles 渲染；仅补充本轮变化的线缆近景，其他视图复用已验收资产。

## 验收边界

- R18 新增线缆依据现场照片估算，长度、出口位置和直径未经厂家图纸或现场测量确认。
- 机器人绝对尺寸仍为照片估算，物理 1:1 未验收。
- 未添加照片无法证实的脚轮、支脚或锚固件；未引入付费资产。
