# Mini Power Station

基于 SX150C 的双 USB-C 桌面可调电源。背面 **PD IN** 接充电器，右侧 **CTRL** 接电脑，前面板保留旋钮、按键和一对 4 mm 香蕉插座。只接 PD 即可用面板调节。接入电脑后，浏览器可读取状态、设置电压与限流、开关主输出。

![A 版左侧上下排列端子，B 版屏幕下方并排端子](preview/01_AB.png)

**v0.1 试装版** · 两款外壳已通过几何检查和 Bambu Studio 试切片，控制页已通过离线模拟测试。图片为 Blender 渲染。实物配合、串口电平、带载表现和温升尚待验证。

[下载整个项目](https://github.com/christingde/Mini-Power-Station/archive/refs/heads/main.zip) · [A1 试装盘](A1/00_fit.3mf) · [Blender 工程](SX150C.blend) · [重建与测试](source/README.md)

## 先打印试装件

下载并解压项目，在本地浏览器打开 [制作说明.html](制作说明.html)，可查看采购清单、接线图、装配顺序和首次通电步骤。建议先用同一卷耗材打印试装盘，确认 SX 卡扣、香蕉座绝缘套和两种 USB-C 插头的配合，再选一款整壳打印。

| 拓竹 A1 工程 | 主体宽 × 高 × 深 | 端子布局与用途 | PETG 估算 |
| --- | --- | --- | --- |
| [00_fit · 试装](A1/00_fit.3mf) | 共 7 件 | 两版共用，含开孔试片、支架及螺丝试块 | 13.3 g · 59 分钟 |
| [A · 横版](A1/A.3mf) | 116 × 62 × 86 mm | 左侧上红下黑，孔距 24 mm | 109.0 g · 4 小时 48 分钟 |
| [B · 高版](A1/B.3mf) | 98 × 78 × 86 mm | 下方左黑右红，孔距 19.05 mm | 110.7 g · 4 小时 49 分钟 |

尺寸含后盖，未计旋钮、端子、脚垫和可选面框。试切使用 A1、0.4 mm 喷嘴、0.20 mm 层高、4 圈墙、20% 填充，无支撑。工程不含 G-code，打印前请按实际机器和耗材重新切片。其他打印机可使用 [通用 3MF 与分件 STL](print/)。

![右侧 CTRL 和背面 PD IN 的位置](preview/03_ports.png)

## 电路与电脑控制

| 回路 | 连接 |
| --- | --- |
| 主电源 | USB-C PD 受电板请求 20 V → SX150C 输入 → SX150C 输出 → 前面板香蕉座 |
| 控制 | 电脑 USB-C ↔ CH340E ↔ ISO7721 双向串口隔离 ↔ SX150C 的 TTL Modbus RTU |

本版省去继电器、ESP32 和蓝牙。电脑直接与 SX150C 通信，使用仓库内的控制页。原项目中面向 ESP32 的上位机协议不适用。

1. 用桌面 Chrome 或 Edge 打开本地 [Control.html](Control.html)，可先选择「离线演示」体验读写流程。
2. 实机接线前先确认两侧逻辑电平和供电。不要将电脑 USB 的 5 V 接入主功率回路，也不要跨接隔离器两侧的地。
3. 选择与面板一致的地址和波特率。连接后默认只读。断开负载、关闭输出，在面板设定 5.00 V 和 1.000 A，核对限流单位后再尝试写入。

> **断开电脑不会自动关闭输出。** 通信异常时请在面板核实状态。75 W 是当前控制页的设定上限，整机持续输出能力仍须结合 PD 供电能力、线材和合盖温升实测。

## 装配与修改

![B 版的面板、可选面框、主壳与后盖](preview/04_assembly.png)

- [外壳与装配图](preview/) 包括 [A 版](preview/02_A.png)、[B 版](preview/02_B.png) 和 [拆下后盖的内部视图](preview/05_inside.png)。
- [几何脚本](source/geometry.py) 定义开孔、壁厚、支架和排盘。[Blender 场景](SX150C.blend) 中的电路板与控制面板为示意件。
- [验证记录](test/) 包含网格检查、三盘试切结果和控制页离线测试。运行 `node test/control.cjs` 即可复测控制逻辑，无需连接设备。

## 参考资料

尺寸和通信设计参考 [chuckie0329/power_module](https://github.com/chuckie0329/power_module) 的 [SX150C 模块资料](https://github.com/chuckie0329/power_module/tree/main/modules/SX150) 和 [寄存器处理实现](https://github.com/chuckie0329/power_module/blob/main/firmware/PowerModule/Sx150.cpp)。串口隔离器引脚见 [TI ISO7721 数据表](https://www.ti.com/lit/ds/symlink/iso7721.pdf)。
