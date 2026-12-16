"""登记译文修改到 text/fixes.json（字段说明见 README）。省略号和问叹号不逐条登记，由 BULK 统一套用。

用法（项目根目录）:
  python -I tools/fix.py ui <资源> <序号> --cn "新译文" --type 错译 --note "原因"
  python -I tools/fix.py dialogue <资源> <序号> --ok --note "原因"
"""
import os, re, json, argparse

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FIXES = os.path.join(ROOT, 'text', 'fixes.json')
_orig = {}

# 类别，勘误表按此顺序排列；'说话人名' 由 report.py 自动填
TYPES = ['标签或按键', '错译', '漏译', '人称性别', '不统一', '音效标注', '错别字', '说话人名', '标点']

# 批量规则（GB/T 15834-2011）：(名称, 模式, 替换)
BULK = [('省略号', re.compile(r'\.{3,}|。{2,}|…+'), '……'),
        ('问叹号', re.compile('！？'), '？！')]


def normalize(text):
    for _, pat, rep in BULK:
        text = pat.sub(rep, text)
    return text


def original(kind):
    if kind not in _orig:
        with open(os.path.join(ROOT, 'text', 'original', f'{kind}.json'), encoding='utf-8') as f:
            _orig[kind] = json.load(f)
    return _orig[kind]


def load():
    if os.path.exists(FIXES):
        with open(FIXES, encoding='utf-8') as f:
            return json.load(f)
    return {}


def save(fx):
    out = {k: {r: dict(sorted(v.items())) for r, v in sorted(fx[k].items())} for k in sorted(fx)}
    with open(FIXES, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


def add(fx, kind, rid, key, cn=None, speaker=None, ok=False, note='', type=None):
    o = original(kind)[rid][key]
    e = {}
    if cn is not None and kind == 'dialogue' and cn.count('\n') != o['cn'].count('\n'):
        raise ValueError(f'{kind} {rid} {key}: 多段字幕要逐段改，各段用换行分隔，段数须与原文一致'
                         f'（原文 {o["cn"].count(chr(10)) + 1} 段）')
    if cn is not None and normalize(cn) != normalize(o['cn']):  # 只差批量规则的不用登记
        if type not in TYPES:
            raise ValueError(f'{kind} {rid} {key}: 改译文要注明类别（{" / ".join(TYPES)}）')
        e['cn'] = cn
        e['type'] = type
        e['was'] = o['cn']
    if speaker is not None and speaker != o.get('speaker'):
        e['speaker'] = speaker
        e['was_speaker'] = o.get('speaker')
    if ok:
        e['ok'] = True
    if not e:
        raise ValueError(f'{kind} {rid} {key}: 没有任何改动')
    if note:
        e['note'] = note
    fx.setdefault(kind, {}).setdefault(rid, {})[key] = e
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
    a = ap.parse_args()
    fx = load()
    print(add(fx, a.kind, a.rid, a.key, a.cn, a.speaker, a.ok, a.note, a.type))
    save(fx)


if __name__ == '__main__':
    main()
