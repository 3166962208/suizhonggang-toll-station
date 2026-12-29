# 绥中港收费站 T41 R17 交付说明

R17 是 GLB 导出与查看器核验版本，不包含新的几何/材质修改。Blender 源模型沿用 R16。

## 浏览器查看

启动本地服务后打开：

http://127.0.0.1:18766/deliverables/T41_R17_viewer.html

页面可切换完整收费站和白色收费机器人，支持旋转、缩放、平移。首次加载 model-viewer 需要联网；GLB 和渲染图从本地读取。

## 文件

- exports/T41_suizhonggang_full_station_r17.glb：完整站点
- exports/T41_white_terminal_robot_r17.glb：白色机器人
- models/T41_white_terminal_detail_r16.blend：R17 使用的 Blender 源模型（本轮未改动）
- deliverables/T41_R17_viewer.html：交互查看器
- deliverables/T41_R17_browser_robot.png：Chrome Headless 机器人视图验证截图
- reports/T41_R17_execution_report.md：审计与执行报告
- reports/T41_R17_validation.json：机器可读验证结果

R17 关闭了不必要的 glTF tangent 导出；场景没有 normalTexture。透明贴花使用同一图像节点连接 Base Color 和 Alpha，保留该连接以确保透明边缘正确。八个旧螺钉 n-gon 不做无意义三角化。

机器人尺寸仍为照片估算，物理 1:1 未验收。未引入付费资产。
