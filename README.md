# 007 First Light Localization

《007 初露锋芒》（IO Interactive，Glacier 2 引擎）简体中文本地化修正项目。

- **安装补丁**：到 [Releases](https://github.com/JackerGamer/007FL-Localization/releases/latest) 下载压缩包，按页面上的说明安装。
- **查看更正**：[`Errata.csv`](Errata.csv)（译文错误）和 [`Errata-Style.csv`](Errata-Style.csv)（省略号和问叹号写法）。

当前对应游戏 1.4.0（Steam BuildID 27297822，2026-12-11）。补丁已在游戏中确认生效：启动时的光敏癫痫警告比原版多出“即使是……”一句。

## 勘误表

- [`Errata.csv`](Errata.csv)：566 处错误。2026 年 11 月已把本文件链接发给官方，1.4.0 已改正其中 22 处（已从表中移除）。
- [`Errata-Style.csv`](Errata-Style.csv)：1,931 条只差省略号、问叹号写法的译文，按 GB/T 15834-2011 统一为“……”和“？！”。译文另有错误的只列在 `Errata.csv`；说话人名的更正单独算，同一条台词可能两张表都有。

两张表的列相同，按类别排序；都是 UTF-8 带 BOM，Excel 可直接打开；由 `report.py` 整个重写，不要手改。`ID` 中 `LOCR <资源> / <字符串 hash>` 是界面文本，`DLGE <资源> / <元素序号>` 是字幕。分段字幕每段一行（单元格内换行）。说话人名的更正单独一行，译文两列填的是说话人名。

主要的错误类型：

- **错译**：一词多义（armed 是“已激活”，不是“有枪”）、缺上下文（菜单 Back 译成“后退”）、挑战和教程的条件说明有误。
- **不统一**：Takedown（击倒，原译“处决”）、Agency（特工能力）等术语，以及说话人 MI6 Handler（军情六处联络员，原译“指挥官”）。
- **漏译**：光敏癫痫警告漏句、教学提示漏了“按住”。
- **标签与按键**：按键占位符错误、显示内部字符串 ID。
- **其他**：人称性别、错别字、未翻译的音效标注、标点。

### 判断原则

每条都对照过英文，必要时也对照繁中、日、法、德：

- 简中和英文差别大、但繁中（以及日 / 法）意思相同的，多半是中文版依据了另一版台本（配音），**不改**。
- 分段字幕判断是否漏译要看全部段落：各语言的分段位置常常不同，合并或错开都不是漏译。

## 工具

只依赖 Python 3。游戏目录默认为 `D:\SteamLibrary\steamapps\common\007 First Light`，可用环境变量 `FL_GAME_DIR` 覆盖。以下命令都在项目根目录运行。仓库不含游戏原文，克隆后先运行 `export.py`。

| 命令 | 作用 |
| --- | --- |
| `python -I tools\export.py` | 从游戏导出简中原文（附英文）到 `text\original\`，克隆后和游戏更新后运行 |
| `python -I tools\check.py` | 按 8 条规则检查译文，问题逐条打印，最后一行是各规则条数（当前都是 0） |
| `python -I tools\fix.py ...` | 登记一条修改或确认到 `text\fixes.json` |
| `python -I tools\report.py` | 生成两张勘误表 |
| `python -I tools\patch.py install` | 打包补丁并安装到游戏 |
| `python -I tools\patch.py uninstall` | 卸载补丁，还原游戏 |
| `python -I tools\patch.py package` | 打包给玩家的 `build\007FL-zh-Hans-Fix-<版本>.zip`，发到 Release |

登记示例：

```powershell
python -I tools\fix.py dialogue 011BD9B549AE1B87 0 --cn "你根本就不该在这儿！" --type 错译 --note "译文与原文无关"
```

```powershell
python -I tools\fix.py ui 01FF8FD1D37DB622 6262E0D0 --ok --note "各语言都只有人名"
```

改动只写在 [`text/fixes.json`](text/fixes.json)：

- `type` 是类别，改译文时必填（取值见 `fix.py` 的 `TYPES`）；`note` 只写为什么改。
- `was` / `was_speaker` 自动记下原译和原说话人名；`ok` 表示确认原译无误，检查时跳过。
- 省略号和问叹号不逐条登记，由 `fix.py` 的 `BULK` 规则统一套用；检查、打包、勘误表用的都是“原文 + 更正 + 批量规则”后的文本。
- 分段字幕的 `cn` 也按行写，段数必须和原文一致。

`text/original/`（游戏原文）和 `build/` 都在本机生成，不进仓库。游戏原文版权归 IO Interactive，请勿上传。

文件格式、安装原理、字体替换方法和**游戏更新后的处理步骤**见 [docs/TECHNICAL.md](docs/TECHNICAL.md)。
