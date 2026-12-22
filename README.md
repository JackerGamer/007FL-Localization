# 《007 初露锋芒》中文本地化修正

本项目旨在提升《007 First Light》（IO Interactive，Glacier 2 引擎）简体中文及繁体中文译本的质量。

当前对应游戏版本 1.4.1（Steam BuildID 27382578，2026-12-16）。

## 安装补丁

请前往 [Releases](https://github.com/JackerGamer/007FL-Localization/releases) 下载压缩包，按页面上的说明操作。Steam 验证文件完整性后补丁会失效，重新安装即可；游戏更新后请等新版补丁。

欢迎通过 Issue 或 Pull Request 报告和修正问题。

## 勘误表

[errata.csv](errata.csv) 列出全部更正，每处一行，共 9,153 条：

| 语言 | 译文错误 | 只差标点写法 | 合计 |
| --- | ---: | ---: | ---: |
| 简中 | 2,805 | 1,869 | 4,674 |
| 繁中 | 1,513 | 2,966 | 4,479 |

译文错误分为标签或按键、意思错误、内容遗漏、人称性别、不统一、音效标注、错别字、说话人名和标点，例如：

| 类别 | 英文 | 原译 | 更正 |
| --- | --- | --- | --- |
| 意思错误 | Since he signed with the Foreign Office. | 從他跟國防部簽約起就開始了 | 從他跟外交部簽約起就開始了 |
| 内容遗漏 | Alright, thanks, I'm sure she's around here somewhere. | 好，沒問題 | 好，謝了，她一定就在附近 |
| 人称性别 | Punching's no good. Block him. | 出拳不行，防住她的拳 | 出拳不行，防住他的拳 |
| 不统一 | That's St. John Smythe, my dear. | 是辛金·史密斯，亲爱的 | 是辛金·斯迈思，亲爱的 |
| 错别字 | How do I reach you? | 怎么和你汇合？ | 怎么和你会合？ |
| 说话人名 | MI6 Handler | 军情六处指挥官 | 军情六处联络员 |

`LOCR <资源> / <hash>` 是界面文本，`DLGE <资源> / <序号>` 是字幕。只差标点写法的，看类别即可，说明留空。文件由 `report.py` 生成，不要手改。

更正以英文原文为准，有配音的台词以配音为准；译法和标点见[风格指南](STYLE_GUIDE.md)，译名见[术语表](glossary.csv)。

现状与来源：

- 约 200 句配音与英文字幕不同，已按配音翻译；配音内容由语音识别得出。
- 繁中主要改了与简中相同的错误、检查规则发现的问题和不统一的译名。
- 有 614 句台词原来只有英文字幕，已补上简中和繁中；其中多数有配音。
- 部分更正参考了 [NoWindNoMoon 的模组](https://github.com/intergra/007FirstLight_SimplifiedChinese)，直接采用的译法在说明里标出。
- 2026 年 11 月已把勘误表链接发给官方客服。

## 工具

只依赖 Python 3，在项目根目录运行。游戏目录默认为 `D:\SteamLibrary\steamapps\common\007 First Light`，可用环境变量 `FL_GAME_DIR` 覆盖。

| 命令 | 作用 |
| --- | --- |
| `python -I tools\export.py` | 从游戏导出原文到 `text\original\`（克隆后先运行，游戏更新后重新运行） |
| `python -I tools\check.py` | 检查译文，各规则条数应为 0 |
| `python -I tools\fix.py ...` | 登记一条修改或确认（繁中加 `--tc`） |
| `python -I tools\report.py` | 生成勘误表 |
| `python -I tools\patch.py install` / `uninstall` | 安装 / 卸载补丁 |
| `python -I tools\patch.py package` | 打包给玩家的 `build\007FL-zh-Fix-<版本>.zip` |

```powershell
python -I tools\fix.py dialogue 011BD9B549AE1B87 0 --cn "你根本就不该在这儿！" --type 意思错误
```

```powershell
python -I tools\fix.py ui 01B4B8D71B46C3B8 299DD4EC --ok --note "专有名词，保留原文"
```

改动只写在 [text/fixes.json](text/fixes.json)：`cn` 新译文（分段字幕按行写，段数与原文一致），`type` 类别（取值见 `fix.py` 的 `TYPES`），`note` 说明（简体短句，句末不加句号；写原译错在哪里），`was` / `was_speaker` 自动记下原译，`ok` 表示确认原译无误。繁中的改动在顶层 `tc` 分区，字段相同。标点写法不用登记。

`text/original/`（游戏原文，版权归 IO Interactive，请勿上传）和 `build/` 都在本机生成，不进仓库。文件格式和安装原理见各脚本开头的说明，格式参考了 [RPKG-Tool](https://github.com/glacier-modding/RPKG-Tool) 和[乌克兰语本地化](https://www.nexusmods.com/007firstlight/mods/83)的致谢。

### 游戏更新后

1. 先 `patch.py uninstall`，再更新游戏。
2. `export.py` 重新导出。报错多半是密钥变了，找法见 `glacier.py` 中密钥处的注释。
3. 跑 `check.py`：“原文已变”列出官方改过或删掉的条目，逐条确认；官方已改好的删掉登记，否则按新原文重新登记。再 `patch.py install`。
4. 更新本文的版本和条数、`patch.py` 的 `RELEASE`，重新 `report.py` 和 `patch.py package`，发新 Release。

### 替换字体（未实现）

简中字体在资源 `01147D5803C66AF1`（GFXF，32.9 MB）：BIN1 头包裹的 Scaleform GFX v15，未压缩，GFX 数据从 0x54 开始。内含 3 个 DefineFont3（Noto Sans SC ExtraBold / SemiBold / Medium，各约 2.26 万字形）。

思路（[希腊语翻译](https://www.nexusmods.com/007firstlight/mods/55)说明可以换字体）：把 TTF/OTF 转成 DefineFont3（三次曲线先用 fontTools 的 `cu2qu` 转二次），替换对应 tag，再修正 GFX 头长度、BIN1 头和 rpkg 信息表里的大小。
