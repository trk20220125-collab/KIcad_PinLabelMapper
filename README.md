
# KiCad Pin Label Mapper / KiCad 引脚标签映射器

<img width="1208" height="746" alt="Screenshot from 2026-12-01 20-43-10" src="https://github.com/user-attachments/assets/db4c2efd-42bd-41fa-8d73-1cec97058fd2" />

English | [中文](#中文)

---

## English

### Overview

**KiCad Pin Label Mapper** is a Tkinter GUI application that joins a CSV pin list ("List 1") with FPGA symbol pin data and exports a mapping CSV plus KiCad-ready global labels for pasting into the schematic editor.

Although the defaults (GUI title, default symbol path `pincacheXCKU040.txt`, output `ddr4_mapping.csv`) were originally tuned for Xilinx XCKU040 / DDR4, the parsing logic is generic and works with any symbol file containing `(symbol ...)`, `(pin ...)`, `(name ...)`, `(number ...)`, and `(at x y ...)` blocks.

### Preparing the symbol file

The symbol file is a plain text file that you create by copying symbol text from your source (for example, KiCad's symbol editor or a symbol library text view) and pasting it into a `.txt` file. The app parses blocks containing `(symbol ...)`, `(pin ...)`, `(name ...)`, `(number ...)`, and `(at x y ...)` to extract each pin's number, name, bank, type, and X/Y coordinates.

### Key Features

- **Import List 1 CSV** — reads pin number, pin name, and connected label; auto-detects and skips header rows
- **Parse symbol file** — extracts pin number, name, bank, type, and X/Y coordinates from symbol text blocks
- **Join by pin number** — matches CSV entries to symbol pins and flags name mismatches
- **Two sort orders** — library order (Y ascending) or visual order (schematic top-to-bottom)
- **Preview table** — sortable, scrollable tree view with mismatch (red) and unconnected (gray) highlighting
- **Export mapping CSV** — bank, pin number, symbol pin name, label, X, Y, match status
- **Export to KiCad** — copies KiCad `global_label` S-expressions to the clipboard for pasting into the schematic editor

### Packaging

Distributed as a Debian package (`ddr4-mapper_1.0_all.deb`) installing:

- `/usr/bin/ddr4-mapper` — launcher script
- `/usr/share/ddr4-mapper/` — application source
- `/usr/share/applications/ddr4-mapper.desktop` — desktop entry (Utility;Development)

**Dependencies:** `python3`, `python3-tk`

### Usage

1. Run `ddr4-mapper` (or `python3 deepseek_python_20261201_a7fdb5.py`)
2. Select your List 1 CSV and symbol file
3. Click **Run** to build the mapping
4. Review the preview table (mismatches highlighted in red, unconnected in gray)
5. Click **Export CSV** to save the mapping, or **Export to KiCad Label** to copy KiCad global labels to the clipboard

### Files

| File | Purpose |
|------|---------|
| `deepseek_python_20261201_a7fdb5.py` | Main application source (Tkinter GUI + parsing logic) |
| `pkg/ddr4-mapper_1.0/DEBIAN/control` | Debian package metadata |
| `pkg/ddr4-mapper_1.0/usr/bin/ddr4-mapper` | Executable launcher |
| `pkg/ddr4-mapper_1.0/usr/share/applications/ddr4-mapper.desktop` | Desktop menu entry |
| `pkg/ddr4-mapper_1.0_all.deb` | Built Debian package |

---

## 中文

### 概述

**KiCad 引脚标签映射器 (KiCad Pin Label Mapper)** 是一个基于 Tkinter 的图形界面应用程序，用于将 CSV 引脚列表（“List 1”）与 FPGA 符号引脚数据进行关联，并导出映射 CSV 以及可直接粘贴到 KiCad  schematic 编辑器中的全局标签（global label）。

虽然默认值（GUI 标题、默认符号文件路径 `pincacheXCKU040.txt`、输出文件 `ddr4_mapping.csv`）最初是针对 Xilinx XCKU040 / DDR4 调整的，但解析逻辑是通用的，适用于任何包含 `(symbol ...)`、`(pin ...)`、`(name ...)`、`(number ...)` 和 `(at x y ...)` 块的符号文件。

### 准备符号文件

符号文件是一个纯文本文件，你需要从来源（例如 KiCad 符号编辑器或符号库文本视图）复制符号文本，然后粘贴到 `.txt` 文件中。应用程序会解析包含 `(symbol ...)`、`(pin ...)`、`(name ...)`、`(number ...)` 和 `(at x y ...)` 的块，以提取每个引脚的编号、名称、银行 (bank)、类型和 X/Y 坐标。

### 主要功能

- **导入 List 1 CSV** — 读取引脚编号、引脚名称和连接标签；自动检测并跳过标题行
- **解析符号文件（symbol file)** — 从符号文本块中提取引脚编号、名称、通道(bank)、类型和 X/Y 坐标
- **按引脚编号关联** — 将 CSV 条目与符号引脚匹配，并标记名称不匹配项
- **两种排序方式** — 库顺序（Y 升序）或视觉顺序（原理图从上到下）
- **预览表格** — 可排序、可滚动的树形视图，不匹配项高亮显示为红色，未连接项显示为灰色
- **导出映射 CSV** — 包含银行、引脚编号、符号引脚名称、标签、X、Y、匹配状态
- **导出到 KiCad** — 将 KiCad `global_label` S 表达式复制到剪贴板，以便粘贴到原理图编辑器中

### 打包

作为 Debian 软件包 (`ddr4-mapper_1.0_all.deb`) 分发，安装以下内容：

- `/usr/bin/ddr4-mapper` — 启动脚本
- `/usr/share/ddr4-mapper/` — 应用程序源代码
- `/usr/share/applications/ddr4-mapper.desktop` — 桌面条目 (Utility;Development)

**依赖项：** `python3`, `python3-tk`

### 使用方法

1. 运行 `ddr4-mapper`（或 `python3 deepseek_python_20261201_a7fdb5.py`）
2. 选择你的 List 1 CSV 和符号文件(symbol file)
3. 点击 **Run** 构建映射
4. 查看预览表格（不匹配项高亮为红色，未连接项为灰色）
5. 点击 **Export CSV** 保存映射，或点击 **Export to KiCad Label** 将 KiCad 全局标签复制到剪贴板

### 文件

| 文件 | 用途 |
|------|------|
| `deepseek_python_20261201_a7fdb5.py` | 主应用程序源代码（Tkinter GUI + 解析逻辑） |
| `pkg/ddr4-mapper_1.0/DEBIAN/control` | Debian 软件包元数据 |
| `pkg/ddr4-mapper_1.0/usr/bin/ddr4-mapper` | 可执行启动器 |
| `pkg/ddr4-mapper_1.0/usr/share/applications/ddr4-mapper.desktop` | 桌面菜单项 |
| `pkg/ddr4-mapper_1.0_all.deb` | 构建好的 Debian 软件包 |
