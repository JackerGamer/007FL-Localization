"""登记译文修改到 text/fixes.json（字段说明见 README）。RULES 能自动统一的标点和空格不用登记。

用法（项目根目录，繁中加 --tc）:
  python -I tools/fix.py ui <资源> <序号> --text "新译文" --type 意思不符 --note "说明"
  python -I tools/fix.py dialogue <资源> <序号> --ok --note "说明" --tc
"""
import os, re, json, argparse

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FIXES = os.path.join(ROOT, 'text', 'fixes.json')
ORIGINAL = os.path.join(ROOT, 'text', 'original')
_orig = {}

# 文本种类和对应的资源类型
KINDS = {'ui': 'LOCR', 'dialogue': 'DLGE'}

# 错误类型，勘误表按此顺序排列
TYPES = ['标签或按键', '意思不符', '内容遗漏', '人称性别', '不统一', '措辞不当', '音效标注', '错别字', '标点']

# 语言代号，也是 fixes.json 的顶层分区名、原文里的字段名（说话人名为 sc_speaker、tc_speaker）
LANGS = {'sc': '简中', 'tc': '繁中'}

# 批量规则（也用于说话人名），简中按 GB/T 15834-2011，繁中参照台湾《重訂標點符號手冊》
FULL = '，。、；：！？…（）《》「」『』“”'
CJK = '㐀-鿿'
WIDE = str.maketrans(',.?!:;', '，。？！：；')
SUBTITLE = lambda kind, rid: kind == 'dialogue'
NOT_SPACED = lambda kind, rid: rid not in ('01179467BC0E9F2F', '01F4BF8CBAB6F264')  # 法律条款、制作人员名单除外
RULES = [  # (说明, 模式, 替换, 适用语言, 适用范围)；说明写进勘误表，范围为 None 时不限
    ('半角标点改为全角', rf'(?<=[{CJK}])(?:[,?!:;]|\.(?![\w.]))|[,?!:;](?=[{CJK}])', lambda m: m[0].translate(WIDE),
     ('sc', 'tc'), SUBTITLE),  # 界面里有用半角逗号分隔的月份、星期列表
    ('半角括号改为全角', rf'\(([^()]*[{CJK}][^()]*)\)', r'（\1）', ('sc', 'tc'), None),
    ('半角引号改为中文引号', rf'(?<!=)"([^"<>]*[{CJK}][^"<>]*)"', r'“\1”', ('sc',), None),
    ('半角引号改为中文引号', rf'(?<!=)"([^"<>]*[{CJK}][^"<>]*)"', r'「\1」', ('tc',), None),
    ('省略号应为“……”', r'\.{2,}|。{2,}|…+', '……', ('sc', 'tc'), None),
    ('“！？”应为“？！”', '！？', '？！', ('sc', 'tc'), None),
    ('有多余空格', rf'[ \u3000]+(?=[{FULL}])|(?<=[{FULL}])[ \u3000]+', '', ('sc', 'tc'), None),
    ('间隔号应为“·”', rf'(?<=[A-Z{CJK}])[・‧•．](?=[{CJK}])', '·', ('sc', 'tc'), None),
    ('破折号应为“——”', r'─+|–{2,}', '——', ('tc',), None),  # 只有繁中混用制表符“──”；数字范围的“–”不动
    ('句末有多余句号', '。$', '', ('sc',), SUBTITLE),
    ('中文与英文、数字之间有多余空格',  # 第一组照原样保留：游戏名、网址
     rf'(007 初露锋芒| ?(?:https?://|[a-z]+\.)[\w./]+ ?)|(?<=[{CJK}]) (?=[A-Za-z0-9])|(?<=[A-Za-z0-9%]) (?=[{CJK}])', r'\1',
     ('sc',), NOT_SPACED),
    ('中文与英文、数字之间缺空格',  # “他X的”等代替脏字的 X 除外
     rf'(?<=[{CJK}])(?!X(?![A-Za-z0-9]))(?=[A-Za-z0-9])|(?<=[A-Za-z0-9%])(?<![{CJK}]X)(?=[{CJK}])', ' ', ('tc',), None)]
RULES = [(n, re.compile(p), *rest) for n, p, *rest in RULES]


def rules(lang, kind, rid):
    """适用于某条文本的批量规则 [(说明, 模式, 替换), ...]。"""
    return [(n, pat, rep) for n, pat, rep, langs, where in RULES if lang in langs and (where is None or where(kind, rid))]


def normalize(text, lang, kind, rid):
    old = None
    while text != old:  # 规则互相影响（如“... ...”），套到不再变化
        old = text
        for _, pat, rep in rules(lang, kind, rid):
            text = pat.sub(rep, text)
    return text


def original(kind, lang='sc'):
    """某种语言的 {资源: {序号: {en, text, en_speaker, speaker}}}，界面文本没有说话人名。"""
    if kind not in _orig:
        with open(os.path.join(ORIGINAL, f'{kind}.json'), encoding='utf-8') as f:
            _orig[kind] = json.load(f)
    if (kind, lang) not in _orig:
        names = {'en': 'en', lang: 'text', 'en_speaker': 'en_speaker', f'{lang}_speaker': 'speaker'}
        _orig[kind, lang] = {r: {k: {new: v[old] for old, new in names.items() if old in v} for k, v in d.items()}
                             for r, d in _orig[kind].items()}
    return _orig[kind, lang]


def section(fx, lang):
    """fixes.json 中某种语言的部分。"""
    return fx.setdefault(lang, {})


def load():
    if os.path.exists(FIXES):
        with open(FIXES, encoding='utf-8') as f:
            return json.load(f)
    return {}


def save(fx):
    out = {lang: {kind: {r: dict(sorted(d.items())) for r, d in sorted(v.items())} for kind, v in sorted(sec.items()) if v}
           for lang, sec in sorted(fx.items())}
    with open(FIXES, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


def add(fx, kind, rid, key, text=None, speaker=None, ok=False, note='', type=None, lang='sc'):
    o = original(kind, lang)[rid][key]
    norm = lambda t: normalize(t, lang, kind, rid)
    e = {}
    ref = o['text'] or o['en']  # 原译为空时按英文分段，时间轴也用英文的
    if text is not None and kind == 'dialogue' and text.count('\n') != ref.count('\n'):
        raise ValueError(f'{kind} {rid} {key}: 多段字幕要逐段改，各段用换行分隔，段数须与原文一致'
                         f'（原文 {ref.count(chr(10)) + 1} 段）')
    if text is not None and norm(text) != norm(o['text']):  # 只差批量规则的不用登记
        e['text'] = norm(text)
        e['was'] = o['text']
    if speaker is not None and norm(speaker) != norm(o.get('speaker', '')):
        e['speaker'] = norm(speaker)
        e['was_speaker'] = o.get('speaker')
    if e:
        if type not in TYPES or not note:
            raise ValueError(f'{kind} {rid} {key}: 改动要用 --type 注明错误类型（{" / ".join(TYPES)}），用 --note 说明原因')
        e['type'] = type
    if ok:
        e['ok'] = True
    if not e:
        raise ValueError(f'{kind} {rid} {key}: 没有任何改动')
    if note:
        e['note'] = note
    section(fx, lang).setdefault(kind, {}).setdefault(rid, {})[key] = e
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('kind', choices=list(KINDS))
    ap.add_argument('rid')
    ap.add_argument('key')
    ap.add_argument('--text')
    ap.add_argument('--type')
    ap.add_argument('--speaker')
    ap.add_argument('--ok', action='store_true')
    ap.add_argument('--note', default='')
    ap.add_argument('--tc', action='store_true', help='繁中')
    a = ap.parse_args()
    fx = load()
    print(add(fx, a.kind, a.rid, a.key, a.text, a.speaker, a.ok, a.note, a.type, 'tc' if a.tc else 'sc'))
    save(fx)


if __name__ == '__main__':
    main()
