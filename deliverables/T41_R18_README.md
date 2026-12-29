# 绥中港收费站 T41 R18 交付说明

R18 在 R16 机器人基线上增加了照片中可见的底部电源线环和两个出线护套。R14/R16 基线文件均保留。

## 浏览器查看

启动本地服务后打开：

http://127.0.0.1:18766/deliverables/T41_R18_viewer.html

页面可切换完整收费站与白色收费机器人；鼠标左键旋转、滚轮缩放、右键平移。首次加载 model-viewer 需要联网；GLB 和渲染图从本地读取。

## 交付文件

- models/T41_white_terminal_detail_r18.blend：R18 Blender 源模型
- exports/T41_suizhonggang_full_station_r18.glb：完整站点 GLB
- exports/T41_white_terminal_robot_r18.glb：机器人 GLB
- renders/T41_r18_detail/01_power_cable_detail_r18.png：底部电源线 Cycles 近景
- deliverables/T41_R18_viewer.html：浏览器交互查看器
- deliverables/T41_R18_browser_robot.png：浏览器验证截图
- reports/T41_R18_execution_report.md / T41_R18_validation.json：执行与验证记录

电缆尺寸及路径为照片估算；物理 1:1 未验收。照片没有证实脚轮或独立支脚，因此未添加。未引入付费资产。
