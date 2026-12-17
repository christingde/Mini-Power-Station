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
- render.py 导出装配场景与 preview 目录内的示意图。控制面板、元件、脚垫、螺钉和隔离板是外观占位。Blender 的柔边修饰仅供显示，打印应使用 geometry.py 输出的零件。
- slice_check.py 读取 Bambu Studio 附带的 A1 与 Generic PETG 配置，导出 A1 目录下无 G-code 的工程，在 .build/slicing 文件夹生成独立的切片验证副本。可在命令末尾加上 `00_fit`、`A` 或 `B` 单独选择盘型。
- `& $py source\slice_check.py 00_fit` 同时生成 A1_materials 下 PLA Basic、PETG Basic 两份七件盘，并检查三个工程的切片结果。01B 只对 CTRL_wall、PD_wall 设置底部 8 层，检查这两件的实际路径包含实心填充，且没有桥接或稀疏填充。通用 3MF 和 STL 只保存摆放方向，需自行设置 0.20 mm 层高、底部 8 层和顶部 5 层。A、B 整壳工程不随试装盘重建。
- 控制网页不依赖 Node.js。离线测试用 Node.js 读取网页内嵌脚本，模拟串口及界面事件，未作硬件测试。
- 参考项目见 [PowerModule](https://github.com/chuckie0329/power_module)。尺寸和寄存器取自对应资料，未重新打包其固件、客户端、厂商图片或说明书。
