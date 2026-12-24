"""检查 原文 + fixes.json 后的简中和繁中，问题逐条打印，最后两行是各规则条数。

用法（项目根目录）:  python -I tools/check.py [> check.txt]
规则:
  原文已变  登记时的原译（was / was_speaker）与当前原文不同或条目已消失：游戏更新后要重新确认
  缺失      英文有内容、中文为空
  占位符    {0}、<br/>、%s 等标记与英文不一致
  乱码      替换符、控制字符
  未翻译    没有中文且与英文相同，或带英文方括号标注
  异体字    简中里的繁体字、繁中里的简体字、日文假名、韩文
  标点      半角标点或引号、另一种语言的引号、汉字间空格、标点连用、括号引号不配对
  长度      与英文长度差异悬殊（可能错位或截断）
"""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import fix

CJK = fix.CJK + '\uf900-\ufaff'  # 加上兼容汉字
RE_CJK = re.compile(f'[{CJK}]')
RE_PH = re.compile(r'\{[^{}\s]{0,60}\}|<[^<>]{1,80}>|%[0-9]*[sdif]|\$[A-Za-z_]\w*|\\n')
RE_KANA = re.compile(r'[぀-ヿㇰ-ㇿ]')
RE_HANGUL = re.compile(r'[가-힯ᄀ-ᇿ]')
RE_HALF_PUNCT = re.compile(f'(?<=[{CJK}])[,.?!:;]|[,?!:;](?=[{CJK}])')
RE_CJK_SPACE = re.compile(f'(?<=[{CJK}])[ \u3000]+(?=[{CJK}])')
QUOTES = {'sc': '「」『』', 'tc': '“”'}  # 简中用“”‘’，繁中用「」『』
RE_ADJ = re.compile('[，。、；：！？…][，。、；：]|[，、；：][。！？]')  # “？！”“……”不算
RE_EN_TAG = re.compile(r"\[[A-Za-z][A-Za-z ,'\-]*\]")
RE_BAD = re.compile(r'[�\x00-\x08\x0b\x0c\x0e-\x1f]')
# 常见的、两种字形不同的字：简中里不应出现繁体，繁中里不应出现简体
VARIANT = {'sc': ('繁体', set('這個們說過來時對會還與為從後發國問現點應進動種開關當經長門頭電話聽讓認識體機標務氣樣東車邊軍隊員聯網營處將準確實際義讀書買賣錢錯誤殺號碼記錄設計劃請謝裡麼嗎麗愛學習結選擇慣歡幫歲歷響變顯戰鬥護衛擊傷險槍彈藥導艦飛場廳樓層鑰鎖證據報權級較隱廣頻訊資檔環節顏')),
           'tc': ('简体', set('这个们说过来时对会还与为从发国问现点应进动种开关当经长门头电话听让认识机标务气样东车边军队员联网营处将确实际义读书买卖钱错误杀号码记录设计请谢吗丽爱学习结选择惯欢帮岁历响变显战护卫击伤险枪弹药导舰飞场厅楼层钥锁证报权级较隐广频讯资档环节颜'))}

PAIRS = [('（', '）'), ('(', ')'), ('《', '》'), ('“', '”'), ('「', '」'), ('【', '】'), ('[', ']')]


def effective(lang='sc', fixes=None):
    """产出 (ui 或 dialogue, 资源, 序号, 条目, 修改记录或 None)；条目已套用修改和批量规则。"""
    sec = fix.section(fixes or fix.load(), lang)
    for kind in fix.KINDS:
        fx = sec.get(kind, {})
        for rid, items in fix.original(kind, lang).items():
            for k, v in items.items():
                f = fx.get(rid, {}).get(k)
                e = dict(v, text=fix.normalize(f['text'] if f and 'text' in f else v['text'], lang, kind, rid))
                if 'speaker' in v:
                    e['speaker'] = fix.normalize(f['speaker'] if f and 'speaker' in f else v['speaker'], lang, kind, rid)
                yield kind, rid, k, e, f


def stale(o, f):
    """修改记录 f 登记时的原译与当前原文 o 不符（游戏更新改了这条）。"""
    return f and ('was' in f and f['was'] != o['text'] or 'was_speaker' in f and f['was_speaker'] != o.get('speaker'))


def norm_ph(t):
    """/NoGesture（不显示手势图标）与 <br/> 写法各语言混用，视为等价。"""
    return t.replace('/NoGesture', '').replace('<br/>', '<br>').replace('<br />', '<br>')


def problems(e, lang='sc'):
    """返回条目 e 的 [(规则, 说明), ...]。"""
    en, text = e['en'], e['text']
    out = []
    if en.strip() and not text.strip():
        return [('缺失', '')]
    if not text:
        return []
    a = collections.Counter(map(norm_ph, RE_PH.findall(en)))
    b = collections.Counter(map(norm_ph, RE_PH.findall(text)))
    if a != b:
        miss, extra = a - b, b - a
        out.append(('占位符', f'缺 {list(miss.elements())} 多 {list(extra.elements())}'))
    if RE_BAD.search(text):
        out.append(('乱码', repr(RE_BAD.findall(text))))
    if not RE_CJK.search(text) and re.search(r'[A-Za-z]{3,}.*\s.*[A-Za-z]{3,}', text) and text.strip() == en.strip():
        out.append(('未翻译', ''))
    tags = RE_EN_TAG.findall(text)
    if tags:
        out.append(('未翻译', '英文标注 ' + ' '.join(tags)))
    name, chars = VARIANT[lang]
    t = sorted(set(text) & chars)
    if t:
        out.append(('异体字', f'{name} ' + ''.join(t)))
    if RE_KANA.search(text):
        out.append(('异体字', '假名 ' + ''.join(sorted(set(RE_KANA.findall(text))))))
    if RE_HANGUL.search(text):
        out.append(('异体字', '韩文'))
    p = []
    body = re.sub(r'<[^<>]*>', '', text)  # 去掉标签后的正文
    if RE_HALF_PUNCT.search(text):
        p.append('半角 ' + ''.join(sorted(set(RE_HALF_PUNCT.findall(text)))))
    if '"' in body and RE_CJK.search(text):
        p.append('半角引号')
    q = sorted(set(body) & set(QUOTES[lang]))
    if q:
        p.append('引号 ' + ''.join(q))
    if RE_CJK_SPACE.search(text):
        p.append('汉字间空格')
    if RE_ADJ.search(text):
        p.append('连用 ' + ' '.join(m.group() for m in RE_ADJ.finditer(text)))
    for l, r in PAIRS:
        if body.count(l) != body.count(r):
            p.append(f'不配对 {l}{r}')
    if text != text.strip() and en == en.strip():
        p.append('首尾空白')
    if p:
        out.append(('标点', '；'.join(p)))
    le, lt = len(en.strip()), len(text.strip())
    if le >= 60 and lt * 8 < le:
        out.append(('长度', f'英文 {le} 字符，中文仅 {lt} 字'))
    elif le and le <= 20 and lt >= 30 and lt > le * 2.5:
        out.append(('长度', f'英文仅 {le} 字符，中文 {lt} 字'))
    return out


ORDER = ['原文已变', '缺失', '占位符', '乱码', '未翻译', '异体字', '标点', '长度']


def main():
    if not sys.stdout.isatty():  # 重定向到文件时用 UTF-8，避免 GBK 编不了的字符
        sys.stdout.reconfigure(encoding='utf-8')
    fixes = fix.load()
    summary = []
    for lang, name in fix.LANGS.items():
        found = collections.defaultdict(list)
        total = 0
        sec = fix.section(fixes, lang)
        for kind, rid, k, e, f in effective(lang, fixes):
            total += 1
            if stale(fix.original(kind, lang)[rid][k], f):
                found['原文已变'].append((kind, rid, k, e, f"登记时原译为 {f.get('was', f.get('was_speaker'))!r}"))
            if f and f.get('ok'):  # 人工确认无需修改
                continue
            for rule, info in problems(e, lang):
                found[rule].append((kind, rid, k, e, info))
        for kind in fix.KINDS:  # 游戏更新后资源或元素没了，这些修改不会再生效
            for rid, ks in sec.get(kind, {}).items():
                for k, f in ks.items():
                    if k not in fix.original(kind, lang).get(rid, {}):
                        found['原文已变'].append((kind, rid, k, {'en': '', 'text': f.get('text', '')}, '原文里已没有这一条'))
        for r in ORDER:
            for kind, rid, k, e, info in found[r]:
                sp = f" [{e.get('speaker')}]" if e.get('speaker') else ''
                print(f"[{name}·{r}] {kind} {rid} {k}{sp} {info}\n  EN: {e['en']!r}\n  {lang.upper()}: {e['text']!r}")
        summary.append(f'{name} {total} 条：' + '，'.join(f'{r} {len(found[r])}' for r in ORDER))
    print('\n'.join(summary))


if __name__ == '__main__':
    main()
