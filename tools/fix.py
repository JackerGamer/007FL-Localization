"""登记译文修改到 text/fixes.json（字段说明见 README）。标点写法不逐条登记，由 BULK 统一套用。

用法（项目根目录，繁中加 --tc）:
  python -I tools/fix.py ui <资源> <序号> --cn "新译文" --type 意思错误 [--note "说明"]
  python -I tools/fix.py dialogue <资源> <序号> --ok --note "说明" --tc
"""
import os, re, json, argparse

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FIXES = os.path.join(ROOT, 'text', 'fixes.json')
_orig = {}

# 类别，勘误表按此顺序排列；'说话人名' 由 report.py 自动填
TYPES = ['标签或按键', '意思错误', '内容遗漏', '人称性别', '不统一', '音效标注', '错别字', '说话人名', '标点']

# 语言：cn 简中、tc 繁中。原文里繁中在 tc / tc_speaker 字段，fixes.json 里在顶层 tc 分区，字段与简中相同
LANGS = {'cn': '简', 'tc': '繁'}

# 批量规则（也用于说话人名），简中按 GB/T 15834-2011，繁中参照台湾《重訂標點符號手冊》
FULL = '，。、；：！？…（）《》「」『』“”'
RULES = [  # (名称, 模式, 替换, 适用语言)；名称即勘误表的类别
    ('省略号', r'\.{2,}|。{2,}|…+', '……', ('cn', 'tc')),
    ('问叹号', '！？', '？！', ('cn', 'tc')),
    ('多余空格', rf'[ \u3000]+(?=[{FULL}])|(?<=[{FULL}])[ \u3000]+', '', ('cn', 'tc')),
    ('间隔号', r'(?<=[A-Z㐀-鿿])[・‧•．](?=[㐀-鿿])', '·', ('cn', 'tc')),
    ('破折号', r'─+|–{2,}', '——', ('tc',))]  # 只有繁中混用制表符“──”；数字范围的“–”不动
BULK = {lang: [(n, re.compile(p), rep) for n, p, rep, langs in RULES if lang in langs] for lang in LANGS}


def normalize(text, lang='cn'):
    old = None
    while text != old:  # 规则互相影响（如“... ...”），套到不再变化
        old = text
        for _, pat, rep in BULK[lang]:
            text = pat.sub(rep, text)
    return text


def original(kind, lang='cn'):
    """{资源: {序号: 条目}}；繁中的条目换成繁中文本，字段名与简中相同。"""
    if kind not in _orig:
        with open(os.path.join(ROOT, 'text', 'original', f'{kind}.json'), encoding='utf-8') as f:
            _orig[kind] = json.load(f)
    if lang == 'cn':
        return _orig[kind]
    if (kind, lang) not in _orig:
        _orig[kind, lang] = {r: {k: dict(v, cn=v['tc'], speaker=v.get('tc_speaker', '')) for k, v in d.items()}
                             for r, d in _orig[kind].items()}
    return _orig[kind, lang]


def section(fx, lang):
    """fixes.json 中某种语言的部分。"""
    return fx if lang == 'cn' else fx.setdefault(lang, {})


def load():
    if os.path.exists(FIXES):
        with open(FIXES, encoding='utf-8') as f:
            return json.load(f)
    return {}


def save(fx):
    def ordered(sec):
        return {k: ordered(v) if k in LANGS else {r: dict(sorted(e.items())) for r, e in sorted(v.items())}
                for k, v in sorted(sec.items()) if v}
    out = ordered(fx)
    with open(FIXES, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


def add(fx, kind, rid, key, cn=None, speaker=None, ok=False, note='', type=None, lang='cn'):
    o = original(kind, lang)[rid][key]
    e = {}
    ref = o['cn'] or o['en']  # 原译为空时按英文分段，时间轴也用英文的
    if cn is not None and kind == 'dialogue' and cn.count('\n') != ref.count('\n'):
        raise ValueError(f'{kind} {rid} {key}: 多段字幕要逐段改，各段用换行分隔，段数须与原文一致'
                         f'（原文 {ref.count(chr(10)) + 1} 段）')
    if cn is not None and normalize(cn, lang) != normalize(o['cn'], lang):  # 只差批量规则的不用登记
        cn = normalize(cn, lang)
        if type not in TYPES:
            raise ValueError(f'{kind} {rid} {key}: 改译文要注明类别（{" / ".join(TYPES)}）')
        e['cn'] = cn
        e['type'] = type
        e['was'] = o['cn']
    if speaker is not None and normalize(speaker, lang) != normalize(o.get('speaker', ''), lang):
        e['speaker'] = speaker
        e['was_speaker'] = o.get('speaker')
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
    ap.add_argument('kind', choices=['ui', 'dialogue'])
    ap.add_argument('rid')
    ap.add_argument('key')
    ap.add_argument('--cn')
    ap.add_argument('--type')
    ap.add_argument('--speaker')
    ap.add_argument('--ok', action='store_true')
    ap.add_argument('--note', default='')
    ap.add_argument('--tc', action='store_true', help='繁中')
    a = ap.parse_args()
    fx = load()
    print(add(fx, a.kind, a.rid, a.key, a.cn, a.speaker, a.ok, a.note, a.type, 'tc' if a.tc else 'cn'))
    save(fx)


if __name__ == '__main__':
    main()
