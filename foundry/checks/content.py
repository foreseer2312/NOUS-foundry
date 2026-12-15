"""內容檢查：試跑 checks.py 的 C1–C7，加上錯誤紀錄回流的新規則（C8–C11）。"""
from __future__ import annotations

import re
from collections import defaultdict

from . import Finding
from ..deps import explicit_links
from ..model import Hall, Item, Segment
from ..text import close, has_year, numbers, sentences, width, years, YEAR


class Ctx:
    def __init__(self, h: Hall, rules: dict):
        self.h, self.r = h, rules
        self.links = explicit_links(h)
        self.exempt = [re.compile(p) for p in rules.get('time_word_exempt', [])]
        self.forbidden = [(p, c.id) for c in h.cards.values() for p in c.forbidden]
        self.hall_numbers = [float(n) for c in h.cards.values() for n in c.numbers]
        self.param_pool: dict[str, list[float]] = defaultdict(list)
        for p in h.params:
            self.param_pool[p['unit']] += [float(v) for v in p['values'].values()]
            self.param_pool[p['unit']] += [float(v) for v in p['input'].values() if isinstance(v, (int, float))]
        self.teach_pool = []
        for t in h.teaching:
            self.teach_pool += [float(x) for x in t.get('numbers', [])]

    def scene_of(self, i: Item) -> str:
        """隔天驗收題所在情境的開場（proof[n].scene），題目給的數字常寫在這裡。"""
        m = re.match(r'(u\d+\.proof\[\d+\])', i.path)
        if not m:
            return ''
        uid = f'{i.page}:{m.group(1)}.scene'
        return next((s.text for s in self.h.segments if s.uid == uid), '')

    def cards_of(self, uid: str):
        return [self.h.cards[c] for c in dict.fromkeys(self.links.get(uid, [])) if c in self.h.cards]


def time_words(sentence: str, words: list[str], exempt: list[re.Pattern]) -> list[str]:
    masked = sentence
    for p in exempt:
        masked = p.sub(lambda m: '＿' * len(m.group(0)), masked)
    return [w for w in words if w in masked]


def check_segment(s: Segment, x: Ctx) -> list[Finding]:
    f: list[Finding] = []
    r, h = x.r, x.h
    F = lambda code, level, msg, rule='', fixable=False, cards=(): f.append(
        Finding(code, level, h.key, s.uid, msg, rule, fixable, list(cards), s.text[:160]))
    if s.kind == 'meta':
        return f
    linked = x.cards_of(s.uid)
    is_option = '.o[' in s.path or '.opts[' in s.path
    # C7 禁用寫法（錯過一次的說法，全館都不准再出現）
    for phrase, cid in x.forbidden:
        if phrase in s.text:
            F('C7', 'block', f'禁用寫法「{phrase}」', f'{cid} 的禁用寫法', cards=[cid])
    # C2 時效詞沒有年份；連到的卡都是「長」時放行（試跑的放行版）
    tw = r.get('time_words_kinds') or {}                 # 只在某些段落算時效詞的詞（例：「今天」在人物介紹裡多半不會過期）
    words = r['time_words'] + [w for w, kinds in tw.items() if s.kind in kinds]
    for sen in sentences(s.text):
        hit = time_words(sen, words, x.exempt)
        if hit and not has_year(sen):
            if linked and all(c.shelf == '長' for c in linked):
                continue
            F('C2', 'warn', f'時效詞「{"、".join(hit)}」沒有年份：{sen[:60]}', '研究規範 6；E-SEMI-01')
    fact = s.kind in r['fact_kinds'] and not is_option
    # C8 人物事蹟的強動詞（E-SEMI-09：人物介紹每一句都查）
    if s.kind in ('bio', 'challenge') or (fact and s.kind != 'case'):
        for sen in sentences(s.text):
            verbs = [v for v in r['strong_verbs'] if v in sen]
            if verbs and (s.kind == 'bio' or YEAR.search(sen)):
                backed = any(c.has_quote and any(y in sen for y in map(str, map(int, filter(lambda n: 1600 < n < 2100, c.numbers)))) for c in linked)
                F('C8', 'info' if backed else 'warn', f'「{"、".join(verbs)}」要對到來源原句：{sen[:60]}', 'E-SEMI-09')
    if not fact:
        return f
    nums = numbers(s.text)
    card_years = {int(n) for n in x.hall_numbers if float(n).is_integer() and 1600 <= n <= 2100}
    # C9 帶年份的說法沒有事實卡
    asof = {int(m) for m in re.findall(r'截至\s*(\d{4})\s*年', s.text)}      # 「截至 2026 年」：連到的卡那一年查過就算有根據
    checked = {int(c.snapshot_date[:4]) for c in linked if (c.snapshot_date or '')[:4].isdigit()}
    for y in years(s.text):
        if y not in card_years and not (y in asof and y in checked):
            F('C9', 'warn', f'{y} 年的說法，館裡沒有任何事實卡有這個年份', 'V2 全題檢查第 7 項')
    if linked:
        pool = [float(n) for c in linked for n in c.numbers] + x.param_pool.get(s.unit, []) + x.teach_pool
        small = r['c5_ignore']['small_int_max']
        # C5 數字對不到連到的卡
        specific = [c for c in linked if '*' not in c.used_in]   # 「全館通用」的常數卡不算真的連到
        if specific and s.kind not in r['c5_ignore']['kinds']:
            # 算式裡的數字由重算負責，不要求對到卡
            calc_nums = [n for sen in sentences(s.text) if re.search(r'[=≈×÷]', sen) for n in numbers(sen)]
            for n in nums:
                if any(n.text == c.text for c in calc_nums):
                    continue
                if n.decimals >= 99 or (n.value.is_integer() and (n.value <= small or 1600 <= n.value <= 2100)):
                    continue
                if not any(close(v, n) for v in pool):
                    # 案例是情境資料，數字對不到卡只提示；其他事實片段要對到卡
                    F('C5', 'info' if s.kind == 'case' else 'warn',
                      f'數字 {n.text} 對不到連到的事實卡（{"、".join(c.id for c in specific)}）', '研究規範 3',
                      cards=[c.id for c in specific])
        # C6 宣稱、推估的數字要寫出是誰說的
        for c in linked:
            if not c.is_claim:
                continue
            sig = [v for v in c.numbers if not (float(v).is_integer() and (v <= small or 1600 <= v <= 2100))]
            used = [n for n in nums if any(close(v, n, rel=0) for v in sig)]
            if used and not any(a in s.text for a in c.attribution):
                F('C6', 'warn', f'用了 {c.id} 的{c.type}數字 {used[0].text}，沒寫是誰說的（{"／".join(c.attribution)}）', 'E-SEMI-04', cards=[c.id])
        # C2b 現況、前沿的數字要帶年份（研究規範 1）
        for c in linked:
            if c.layer == '原理' or c.history:
                continue
            sig = [v for v in c.numbers if not (float(v).is_integer() and (v <= small or 1600 <= v <= 2100))]
            for sen in sentences(s.text):
                if any(close(v, n, rel=0) for n in numbers(sen) for v in sig) and not has_year(sen):
                    F('C2b', 'warn', f'用了{c.layer}層 {c.id} 的數字，句子沒有年份：{sen[:60]}', '研究規範 1', cards=[c.id])
                    break
    return f


def check_item(i: Item, x: Ctx) -> list[Finding]:
    f: list[Finding] = []
    r, h = x.r, x.h
    F = lambda code, level, msg, rule='', fixable=False, cards=(): f.append(
        Finding(code, level, h.key, i.uid, msg, rule, fixable, list(cards), i.stem[:160]))
    opts = [o for o in i.options if o]
    if len(opts) >= 2 and i.type not in r['options_exempt_types']:
        w = [width(o) for o in opts]
        if max(w) - min(w) > r['options_max_width_diff']:
            F('C1', 'warn', f'選項長度差 {max(w) - min(w):g}（{"、".join(f"{v:g}" for v in w)}）', '試跑 C1', fixable=True)
    # C11 數值題的答案寫在題目裡（研究規範 7：正解可以從題目旁抄到）
    if i.type == 'G2' and isinstance(i.answer, (int, float)) and i.answer:
        for n in numbers(i.stem):
            if abs(n.value - i.answer) <= abs(i.answer) * r['answer_leak_rel'] and n.decimals < 99:
                unit = (i.unit_label or '').strip()
                after = i.stem[i.stem.find(n.text) + len(n.text):][:6]
                if not unit or unit in after:
                    F('C11', 'warn', f'答案約 {i.answer:.4g} {unit}，題目裡就寫了 {n.text}', '研究規範 7')
                    break
    # C10 計分題用到現況層的數字
    # 題目直接給的現況數字沒問題；要學習者從選項裡「認出」現況數字才算依賴
    if i.kind in r['scored_kinds']:
        given = numbers(i.stem + ' ' + x.scene_of(i))
        for c in x.h.cards.values():
            if c.layer != '現況' or c.history or not any(i.path.startswith(p.split('.')[0] + '.') for p in c.used_in):
                continue
            sig = [v for v in c.numbers if not (float(v).is_integer() and (v <= 12 or 1600 <= v <= 2100))]
            for o in opts:
                hit = [n for n in numbers(o) for v in sig if close(v, n, rel=0) and not any(close(v, g, rel=0) for g in given)]
                if hit:
                    F('C10', 'warn', f'計分題的選項用到現況層 {c.id} 的數字 {hit[0].text}，題目沒有直接給；現況數字要由題目給（研究規範 1）',
                      '研究規範 1', cards=[c.id])
                    break
    # 每日一猜：正解選項裡的數字也要對到卡（試跑 C5 的範圍）
    if i.kind == 'daily' and isinstance(i.answer, int) and 0 <= i.answer < len(opts):
        linked = x.cards_of(f'{i.page}:{i.path}.why') or x.cards_of(f'{i.page}:{i.path}.more')
        if linked:
            pool = [float(n) for c in linked for n in c.numbers]
            for n in numbers(opts[i.answer]):
                if not (n.value.is_integer() and n.value <= 12) and not any(close(v, n) for v in pool):
                    F('C5', 'warn', f'正解選項的數字 {n.text} 對不到事實卡', '研究規範 3', cards=[c.id for c in linked])
    return f


def run(h: Hall, rules: dict) -> list[Finding]:
    x = Ctx(h, rules)
    out: list[Finding] = []
    for s in h.segments:
        out += check_segment(s, x)
    for i in h.items:
        out += check_item(i, x)
    return out
