# Mini Power Station

基于 SX150C 的双 USB-C 桌面可调电源。背面 **PD IN** 接充电器，右侧 **CTRL** 接电脑，前面板保留旋钮、按键和一对 4 mm 香蕉插座。只接 PD 即可用面板调节。接入电脑后，浏览器可读取状态、设置电压与限流、开关主输出。

![A 版左侧上下排列端子，B 版屏幕下方并排端子](preview/01_AB.png)

**v0.1 试装版** · 两款外壳已通过几何检查和 Bambu Studio 试切片，控制页已通过离线模拟测试。SX150C 已通过试框验证。红色香蕉座试装合适，黑座待按[相同方式](#香蕉座安装对比)复测。两片 USB-C 孔板采用 01B 方案，用 PLA Basic 单独打印时成形良好。两块小板的配合、串口电平、带载表现和温升尚待验证。

[淘宝购买链接](#物料选购与尺寸核对) · [七件试装图解](A1_materials/打印前请看.md#00_fit-七件怎么用) · [下载 A1 试装图解版打印包](https://github.com/christingde/Mini-Power-Station/raw/refs/heads/main/A1_materials/SX150C_A1_试装图解版.zip) · [下载整个项目](https://github.com/christingde/Mini-Power-Station/archive/refs/heads/main.zip) · [Blender 工程](SX150C.blend) · [重建与测试](source/README.md)

## 物料选购与尺寸核对

以下四个链接来自 [power_module 的采购清单](https://github.com/chuckie0329/power_module)。同一商品页可能包含多个型号，下单前请核对所选规格。试件编号对应[七件位置图](A1_materials/00_fit.png)。

| 物料 | 用量 | 购买链接 | 选型与试装要点 |
| --- | --- | --- | --- |
| SX150C 可调电源模块 | 1 块 | [淘宝 · 电源模块](https://item.taobao.com/item.htm?id=862021442751) | 选 SK150C 款，详情图标为 ZK-SK150C。试框 ① 的主开口为 78.4 × 44.4 mm，已试装合适。 |
| 4 mm 香蕉母座 | 红黑各 1 个 | [淘宝 · 香蕉插座](https://item.taobao.com/item.htm?id=909723612339) | 选“4mm 香蕉插座”。4 mm 是插接孔径。试片 ② 有 Ø8.0 和 Ø8.1 mm 两孔，先确认两片绝缘件分别贴在面板两侧。 |
| Mini PD3.1 USB-C 诱骗板 | 1 块 | [天猫 · PD 诱骗板](https://item.taobao.com/item.htm?id=1067224413274) | 背面 PD IN 用，商品标称 13 × 10 × 4 mm。用 ⑤ ＋ ⑥ 核对母座位置和供电线插入深度。 |
| CH340E USB 转串口板 | 1 块 | [淘宝 · 串口板](https://item.taobao.com/item.htm?id=967672205574) | 选紫色 Type-C 款，用于右侧 CTRL。支架暂按 16 × 17 mm 设计，紫色板尺寸待用 ③ ＋ ④ 复核。 |

[下载物料尺寸核对表（HTML）](https://github.com/christingde/Mini-Power-Station/raw/refs/heads/main/物料尺寸核对.html)，用浏览器打开即可打印并填写实测数据。也可下载整个项目，在根目录打开 [物料尺寸核对.html](物料尺寸核对.html)，直接跳转到试装图解和制作说明。

## 先打印试装件

按手中的耗材选一行，先打印 `00_fit`。A、B 两款外壳共用这七件。打印包内含下表六个 3MF 工程、两张示意图、香蕉座试装实拍和离线说明。解压后可用浏览器打开 `A1_materials/00_fit_试装说明.html`。

| 拓竹 A1 耗材 | 试装盘与试切估算 | 横版 · 端子在左 | 高版 · 端子在下 |
| --- | --- | --- | --- |
| PLA Basic | [00_fit](A1_materials/PLA_Basic/SX150C_PLA_Basic_00_fit.3mf) · 14.1 g，49 分钟 | [A](A1_materials/PLA_Basic/SX150C_PLA_Basic_A.3mf) | [B](A1_materials/PLA_Basic/SX150C_PLA_Basic_B.3mf) |
| PETG Basic | [00_fit](A1_materials/PETG_Basic/SX150C_PETG_Basic_00_fit.3mf) · 13.4 g，58 分钟 | [A](A1_materials/PETG_Basic/SX150C_PETG_Basic_A.3mf) | [B](A1_materials/PETG_Basic/SX150C_PETG_Basic_B.3mf) |

**已打过旧盘，只需补打 ③ `CTRL_wall` 和 ⑥ `PD_wall`。** 已有 01B 两片的可以直接配原支架试装。新版七件盘保留原位置和尺寸，两片孔板的字和沉槽朝上，平整内面贴床。A1 工程已为这两件设好底部 8 层、顶部 5 层。以工程方式打开，保持原朝向。使用通用 3MF 或 STL 时需自行设置。

新版整盘已试切。02 右侧壁竖打仍待验证，A、B 整壳和后盖保持原打印方向。

**全程断电试装。** 对照[七件位置图](A1_materials/00_fit.png)和 [USB-C 内外侧装配图](A1_materials/00_fit_USB.png)，按[逐件检查表](A1_materials/打印前请看.md#00_fit-七件怎么用)检查卡扣、香蕉座、两组 USB-C 和后盖螺丝。确认配合后再打印整壳，换材料时复测。

### 香蕉座安装对比

**两只母座都按右侧红座的方式安装。** 薄绝缘圈留在插口侧，厚绝缘套从机壳内侧装回，两者夹住白色试片。照片左侧黑座的两件都叠在外侧，需要重新装配。

<img src="A1_materials/00_fit_Posts.png" width="320" alt="香蕉座试装实拍，左侧黑座的绝缘件叠在板外，右侧红座的绝缘件分居白色试片两侧。">

照片只对比装法。比较松紧时，用同一只母座依次试两个孔。正式外壳的红黑孔均保留 Ø8.1 mm。详见[拆装顺序和复测方法](A1_materials/打印前请看.md#香蕉座安装对比)。

## 外壳尺寸与原版 A1 工程

下表保留原版 PETG 预设的试切数据。PLA Basic 和 PETG Basic 的整壳耗时见[材料版打印说明](A1_materials/打印前请看.md)。下载并解压整个项目后，在本地浏览器打开 [制作说明.html](制作说明.html)，可查看采购清单、接线图、装配顺序和首次通电步骤。

| 拓竹 A1 工程 | 主体宽 × 高 × 深 | 端子布局与用途 | PETG 估算 |
| --- | --- | --- | --- |
| [00_fit · 试装](A1/00_fit.3mf) | 共 7 件 | 两版共用，含 01B 孔板、支架及螺丝试块 | 13.8 g · 59 分钟 |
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
- [验证记录](test/) 包含网格检查、三种耗材预设的试装盘试切结果、A/B 外壳试切结果和控制页离线测试。运行 `node test/control.cjs` 即可复测控制逻辑，无需连接设备。

## 参考资料

尺寸和通信设计参考 [chuckie0329/power_module](https://github.com/chuckie0329/power_module) 的 [SX150C 模块资料](https://github.com/chuckie0329/power_module/tree/main/modules/SX150) 和 [寄存器处理实现](https://github.com/chuckie0329/power_module/blob/main/firmware/PowerModule/Sx150.cpp)。串口隔离器引脚见 [TI ISO7721 数据表](https://www.ti.com/lit/ds/symlink/iso7721.pdf)。
