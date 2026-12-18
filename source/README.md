# 原始模型与重建

直接使用 A1 工程或查看 SX150C.blend 无需运行脚本。重建会覆盖同名设计文件，请在副本中操作。以下示例在 Windows PowerShell 中从仓库根目录执行。按实际安装位置调整 Blender 和 Bambu Studio 目录。

```powershell
$blenderDir = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.3'
$blender = Join-Path $blenderDir 'blender.exe'
$py = Join-Path $blenderDir '5.3\python\bin\python.exe'
$env:BAMBU_STUDIO_DIR = Join-Path $env:ProgramFiles 'Bambu Studio'

# Blender 5.3 自带 Python 3.13 和 NumPy。首次重建时将几何库安装到仓库内的临时目录。
& $py -m pip install --only-binary=:all: --no-deps --target .build\lib manifold3d==4.0.0

& $py source\geometry.py
& $blender --background --factory-startup --python-exit-code 1 -P source\render.py
& $py source\slice_check.py
node test\control.cjs
```

- 修改 geometry.py 开头的毫米尺寸后先检查终端是否有断言。脚本导出 print 下的 STL 和通用 3MF、source/assembly 下的装配坐标 STL、params.json 和 test/geometry.json。装配坐标的 Y 轴指向背面，X 指向右边，Z 向上。
- render.py 导出装配场景与 preview 目录内的示意图。H1、H2 按商品图绘制十字圆头，物体自定义属性记录头径、厚度与头下长度。只绘制螺丝头，不模拟自攻螺纹和咬合力。元件、端子、隔离板均为示意，未建模实际布线。Blender 的柔边修饰仅供显示，打印应使用 geometry.py 输出的零件。
- slice_check.py 读取 Bambu Studio 附带的 A1 与 Generic PETG 配置，导出 A1 目录下无 G-code 的工程，在 .build/slicing 文件夹生成独立的切片验证副本。可在命令末尾加上 `00_fit`、`A` 或 `B` 单独选择盘型。
- `& $py source\slice_check.py 00_fit` 同时生成 A1_materials 下 PLA Basic、PETG Basic 两份七件盘，并检查三个工程的切片结果。01B 只对 CTRL_wall、PD_wall 设置底部 8 层，检查这两件的实际路径包含实心填充，且没有桥接或稀疏填充。通用 3MF 和 STL 只保存摆放方向，需自行设置 0.20 mm 层高、底部 8 层和顶部 5 层。A、B 整壳工程不随试装盘重建。
- 控制网页不依赖 Node.js。离线测试用 Node.js 读取网页内嵌脚本，模拟串口及界面事件，未作硬件测试。
- [硬件工作单](../hardware/index.html) 与 [接线图](../hardware/wiring.svg) 是接线资料的源文件。修改后在已安装 Playwright 和 Edge 的环境运行 `node source/hardware.cjs`，即可同步生成 `hardware` 下的两份 CSV 和 `output/pdf` 下的 A4 工作单。可用 `PLAYWRIGHT_PACKAGE` 指定本机 Playwright 包目录，用 `BROWSER_CHANNEL` 指定本机浏览器通道。脚本离线检查线号、隔离器引脚、紧固件数量、伸入深度与余量、窄屏宽度和分页。检查不包含真实电平、绝缘、负载或螺纹强度。
- [U4 大字版工程](../hardware/uart-isolator/MPS-U4/) 用嘉立创 EDA 专业版打开，整份目录一同保留。改板后重新导出原理图、正反面图和 [制板 ZIP](../output/U4-silk/MPS-U4_RevA_LargeText_Gerber.zip)，核对 [U4 物料表](../hardware/uart-isolator/BOM.csv) 和接线表。Blender 内部视图用于说明安装位置，板边和焊盘以 EDA 工程为准。
- 参考项目见 [PowerModule](https://github.com/chuckie0329/power_module)。尺寸和寄存器取自对应资料，未重新打包其固件、客户端、厂商图片或说明书。
