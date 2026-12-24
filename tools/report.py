"""生成勘误表 errata.csv：简中、繁中原文与有效文本（fixes.json 的更正 + 批量规则）的全部差异。

用法（项目根目录）:  python -I tools/report.py
每处更正一行，按前四列排序。只差批量标点规则的，错误类型为“标点”，说明由规则名拼成。
"""
import os, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import check, fix

OUT = os.path.join(fix.ROOT, 'errata.csv')
COLS = ['语言', '文本类型', '错误类型', 'ID', '英文原文', '现有译文', '建议译文', '说明']
TEXT_TYPES = ['界面', '字幕', '说话人名']


def orig_speaker(kind, rid, k, lang):
    """原说话人名，去掉编号占位符。"""
    return fix.original(kind, lang)[rid][k].get('speaker', '').replace('{0}', '')


def collect():
    rows = []
    for lang, name in fix.LANGS.items():
        items = list(check.effective(lang))
        # 只改说话人名的条目；同时改了正文的条目，type 和 note 只说明正文，说话人名的从这里取
        names = {orig_speaker(kind, rid, k, lang): f for kind, rid, k, _, f in items if f and 'speaker' in f and 'text' not in f}
        for kind, rid, k, e, f in items:
            o = fix.original(kind, lang)[rid][k]
            base = {'ID': f'{fix.KINDS[kind]} {rid} / {k}', '语言': name}
            for field in ('text', 'speaker'):  # 译文、说话人名各占一行，英文原文相应为台词、英文说话人名
                if e.get(field, '') == o.get(field, ''):
                    continue
                row = dict(base, 文本类型='说话人名' if field == 'speaker' else '界面' if kind == 'ui' else '字幕',
                           英文原文=o['en' if field == 'text' else 'en_speaker'], 现有译文=o[field], 建议译文=e[field])
                if f and field in f:
                    g = f if field == 'text' or 'text' not in f else names[orig_speaker(kind, rid, k, lang)]
                    typ, note = g['type'], g['note']
                else:  # 只差批量规则
                    hits, t = [], o[field]
                    for n, pat, rep in fix.rules(lang, kind, rid):  # 依次套用，后一条规则可能因前一条才生效
                        new = pat.sub(rep, t)
                        if new != t:
                            hits.append(n)
                            t = new
                    typ, note = '标点', '；'.join(hits)
                rows.append(dict(row, 错误类型=typ, 说明=note))
    langs = list(fix.LANGS.values())
    rows.sort(key=lambda r: (langs.index(r['语言']), TEXT_TYPES.index(r['文本类型']), fix.TYPES.index(r['错误类型']), r['ID']))
    return rows


def main():
    rows = collect()
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'共 {len(rows)} 条 -> errata.csv')
    for (lang, t), n in collections.Counter((r['语言'], r['错误类型']) for r in rows).items():
        print(f'  {lang} {t}: {n}')


if __name__ == '__main__':
    main()
