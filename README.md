# 《007 初露锋芒》中文本地化修正

修正《007 初露锋芒》（*007 First Light*）简体中文和繁体中文的误译、漏译、译名不统一和标点问题，提供补丁和勘误表。

当前对应游戏版本 1.4.1（Steam BuildID 27382578，2026-12-16）。

## 安装补丁

请前往 [Releases](https://github.com/JackerGamer/007FL-Localization/releases) 下载压缩包，按页面上的说明操作。

## 勘误表

[errata.csv](errata.csv) 列出全部更正，每处一行，共 10,464 条。“文本类型”分界面、字幕和说话人名；各错误类型的条数和例子如下：

| 错误类型 | 简中 | 繁中 | 例子 | 建议 |
| --- | ---: | ---: | --- | --- |
| 标签或按键 | 28 | 24 | Enter<br>回车键 | 进入 |
| 意思不符 | 1,363 | 816 | Since he signed with the Foreign Office.<br>從他跟國防部簽約起就開始了 | 從他跟外交部簽約起就開始了 |
| 内容遗漏 | 837 | 667 | Alright, thanks, I'm sure she's around here somewhere.<br>好，沒問題 | 好，謝了，她一定就在附近 |
| 人称性别 | 10 | 2 | Punching's no good. Block him.<br>出拳不行，防住她的拳 | 出拳不行，防住他的拳 |
| 不统一 | 908 | 475 | That's St. John Smythe, my dear.<br>是辛金·史密斯，亲爱的 | 是辛金·斯迈思，亲爱的 |
| 措辞不当 | 184 | 7 | Clubber<br>泡夜总会的人 | 夜店常客 |
| 音效标注 | 30 | 7 | [Earpiece chatter]<br>（耳机噪音） | [耳机噪音] |
| 错别字 | 75 | 7 | How do I reach you?<br>怎么和你汇合？ | 怎么和你会合？ |
| 标点 | 1,978 | 3,046 | Is that...!?<br>那是......！？ | 那是……？！ |
| 合计 | 5,413 | 5,051 | | |

`LOCR <资源> / <hash>` 是界面文本，`DLGE <资源> / <序号>` 是字幕和说话人名。文件由 `report.py` 生成，不要手改。

### 范围和来源

翻译依据、规则和标点见[风格指南](STYLE_GUIDE.md)，译名见[术语表](glossary.csv)。

- 约 200 句配音与英文字幕不同，已按配音翻译；配音内容由语音识别得出。
- 繁中主要改了与简中相同的错误、检查规则发现的问题和不统一的译名。
- 有 614 句台词原来只有英文字幕，已补上简中和繁中；其中多数有配音。
- 部分更正参考了 [NoWindNoMoon 的模组](https://github.com/intergra/007FirstLight_SimplifiedChinese)，直接采用的译法在说明里标出。

## 反馈

欢迎通过 Issue 或 Pull Request 报告和修正问题。2026 年 11 月已把勘误表链接发给官方客服。

## 维护

### 脚本

游戏使用 Glacier 2 引擎。脚本只依赖 Python 3，在项目根目录运行。游戏目录默认为 `D:\SteamLibrary\steamapps\common\007 First Light`，可用环境变量 `FL_GAME_DIR` 覆盖。

| 命令 | 作用 |
| --- | --- |
| `python -I tools/export.py` | 从游戏导出原文到 `text/original/`（克隆后先运行，游戏更新后重新运行） |
| `python -I tools/check.py` | 检查译文，各规则条数应为 0 |
| `python -I tools/fix.py ...` | 登记一条修改或确认（繁中加 `--tc`） |
| `python -I tools/report.py` | 生成勘误表 |
| `python -I tools/patch.py install` / `uninstall` | 安装 / 卸载补丁 |
| `python -I tools/patch.py package` | 打包给玩家的 `build/007FL-zh-Fix-<版本>.zip` |

`text/original/`（游戏原文，版权归 IO Interactive，请勿上传）和 `build/` 都在本机生成，不进仓库。文件格式和安装原理见各脚本开头的说明，格式参考了 [RPKG-Tool](https://github.com/glacier-modding/RPKG-Tool) 和[乌克兰语本地化](https://www.nexusmods.com/007firstlight/mods/83)的致谢。

### 登记修改

改动用 `fix.py` 登记到 [text/fixes.json](text/fixes.json)；标点写法由脚本自动统一，不用登记：

```powershell
python -I tools/fix.py dialogue 011BD9B549AE1B87 0 --text "你根本就不该在这儿！" --type 意思不符 --note "原译与原文无关"
```

```powershell
python -I tools/fix.py ui 01B4B8D71B46C3B8 299DD4EC --ok --note "专有名词，保留原文"
```

`fixes.json` 顶层分 `sc`（简中）和 `tc`（繁中），字段相同：

- `text`、`speaker`：新译文、新说话人名。分段字幕按行写，段数与原文一致。
- `type`：错误类型，取值见 `fix.py` 的 `TYPES`；译文和说话人名都改时指译文。
- `note`：说明，用简体直接写原译错在哪里，如“armed 指炸弹已激活”“takedown 统一为‘击倒’”“漏译‘按住’”。多个原因用“；”隔开，不用冒号，句末不加句号，不超过 25 字（英文和数字算半字）。
- `was`、`was_speaker`：原译，自动记下。
- `ok`：确认原译无误。

### 游戏更新后

1. 先 `patch.py uninstall`，再更新游戏。
2. 运行 `export.py` 重新导出。报错多半是密钥变了，找法见 `glacier.py` 中密钥处的注释。
3. 运行 `check.py`：“原文已变”列出官方改过或删掉的条目，逐条确认；官方已改好的删掉登记，否则按新原文重新登记。再 `patch.py install`。
4. 更新本文的版本和条数、`patch.py` 的 `RELEASE`，重新运行 `report.py` 和 `patch.py package`，发新 Release。

### 替换字体（未实现）

简中字体在资源 `01147D5803C66AF1`（GFXF，32.9 MB）：BIN1 头包裹的 Scaleform GFX v15，未压缩，GFX 数据从 0x54 开始。内含 3 个 DefineFont3（Noto Sans SC ExtraBold / SemiBold / Medium，各约 2.26 万字形）。

思路（[希腊语翻译](https://www.nexusmods.com/007firstlight/mods/55)说明可以换字体）：把 TTF/OTF 转成 DefineFont3（三次曲线先用 fontTools 的 `cu2qu` 转二次），替换对应 tag，再修正 GFX 头长度、BIN1 头和 rpkg 信息表里的大小。
