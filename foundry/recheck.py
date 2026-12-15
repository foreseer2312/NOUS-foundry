"""獨立重查：把送審（C、needs=recheck）的項目打包給另一家模型，答案收回來比對。

三種包：
- card：一張事實卡。重查者只拿到卡的說法、來源與網址，判斷正確／不精確／過期／缺歸屬／錯誤／查不到，附原句。
- text：一段沒有卡、或卡有疑慮的內容，連同連到的卡。
- blind：選擇題盲答。只給題幹與選項、不給答案，答完和答案比對（試跑沒做的 107 題盲答）。

provider：gemini（REST，金鑰在環境變數）或 manual（匯出 JSONL，人或其他工具填完再匯入）。
重查一致就結案；不一致、查不到（E-SEMI-07 要第二個讀者）或盲答答錯，就產生決策卡草稿給專家。
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import time
import urllib.request
from pathlib import Path

from . import yamlio
from .model import ROOT, Hall, load_rules
from .triage import Unit

VERDICTS = ['正確', '不精確', '過期', '缺歸屬', '錯誤', '查不到']

PROMPT_CARD = """你是獨立的事實查核者。只根據你讀得到的原始來源判斷下面這個說法，不要相信說法本身。
今天是 {today}。

說法：{claim}
頁面上怎麼寫（卡片標題只是主題，要查的是這些寫法裡用到這張卡的數字與說法；寫得簡短本身不算問題）：
{uses}
層級：{layer}（原理＝不太會變；現況＝會隨時間變，要帶年份；前沿＝研究中）
類型：{type}{attribution}
說法裡的數字：{numbers}
起草者列的來源：{sources}
起草者列的網址：{url}
起草者讀到的原句：{quote}

請只回一個 JSON 物件：
{{"verdict": "正確|不精確|過期|缺歸屬|錯誤|查不到", "quote": "你在來源裡讀到、支持你判斷的原句（原文照抄）",
  "source": "原句出自哪裡（網址或書目）", "problems": ["不是正確時，每個具體問題一句話（哪個數字、哪個字錯）"],
  "year": "這個說法成立的年份", "fix": "如果不是正確，建議怎麼改寫（繁體中文）",
  "confidence": 0 到 1 之間的數字}}
「查不到」只能在你確實找過原始來源、仍找不到時使用。"""

PROMPT_CARD_OFFLINE = """你是獨立的事實查核者，但這次不能上網。請只用兩件事判斷下面這個說法，不要相信說法本身：
(1) 說法和「起草者讀到的原句」是否一致：數字、單位、年份、主詞（誰做的）、動詞強度（證明／發現／提出／量到……）；
(2) 依你自己所知，這個說法對不對、是否過期。你不確定的部分，就說不確定，不要猜。
今天是 {today}。

說法：{claim}
頁面上怎麼寫（卡片標題只是主題，要查的是這些寫法裡用到這張卡的數字與說法；寫得簡短本身不算問題）：
{uses}
層級：{layer}（原理＝不太會變；現況＝會隨時間變，要帶年份；前沿＝研究中）
類型：{type}{attribution}
說法裡的數字：{numbers}
起草者列的來源：{sources}
起草者列的網址：{url}
起草者讀到的原句：{quote}

請只回一個 JSON 物件：
{{"verdict": "正確|不精確|過期|缺歸屬|錯誤|查不到", "basis": "原句|自己所知|兩者",
  "quote": "支持你判斷的原句（從上面的原句照抄；沒有就留空）", "source": "原句出處",
  "problems": ["每個問題一句話"], "year": "這個說法成立的年份", "fix": "如果不是正確，建議怎麼改寫（繁體中文）",
  "confidence": 0 到 1 之間的數字}}
「查不到」用在：原句沒有、你自己也不確定的時候。"""


PROMPT_TEXT = """你是獨立的事實查核者。下面是一段要給高中生讀的內容，以及起草者認為它根據的事實卡。
今天是 {today}。請逐句檢查：事實、數字、年份、人名與動詞（證明、發明、率先、第一個……）是否都對得上原始來源；
會隨時間改變的說法是否帶了年份；宣稱是否寫了是誰說的。

內容：{text}

起草者的事實卡：
{cards}

請只回一個 JSON 物件：
{{"verdict": "正確|不精確|過期|缺歸屬|錯誤|查不到", "problems": ["每個問題一句話"], "quote": "支持你判斷的來源原句",
  "source": "原句出處", "fix": "建議的改寫（繁體中文，只改有問題的地方）", "confidence": 0 到 1 之間的數字}}"""

PROMPT_BLIND = """下面是一題給高中生的選擇題。請作答，並說明理由。只回一個 JSON 物件：
{{"answer": 選項的編號（從 0 開始的整數）, "why": "一兩句理由", "ambiguous": true 或 false（是否有兩個以上選項都說得通）}}

題目：{stem}
選項：
{options}"""


def _tools(cfg: dict) -> list[str]:
    g = cfg.get('gemini', {})
    return list(g.get('tools') or []) + (['google_search'] if g.get('google_search') else [])


def _with_context(h: Hall, s) -> str:
    """片段單獨看會缺主詞的，補上前後文：人物卡的事蹟補上是誰。"""
    m = re.match(r'(.+\.hero)\.(.+)$', s.path)
    if not m or m.group(2) in ('name', 'en'):
        return s.text
    base = m.group(1)
    f = {x.path[len(base) + 1:]: x.text for x in h.segments
         if x.page == s.page and x.path.startswith(base + '.') and '@v' not in x.path}
    who = '，'.join(v for v in (f.get('name'), f.get('en'), f.get('yrs'), f.get('role')) if v)
    return f'（人物卡「{who}」的一句）{s.text}' if who else s.text


def _answer_text(i) -> str:
    a = i.answer
    if isinstance(a, int) and not isinstance(a, bool) and i.options and 0 <= a < len(i.options):
        return f'（答案：{i.options[a]}）'
    if isinstance(a, float):
        return f'（答案：約 {a:.3g}）'
    return f'（答案：{a}）' if a not in (None, '') else ''


def _page_uses(h: Hall | None, c, n: int = 4, width: int = 300) -> str:
    """這張卡在頁面上怎麼被用：依 used_in 找題目與片段（附答案），用到卡上數字或關鍵詞的排前面。
    沒標 used_in 的卡不反查（數字巧合會抓到無關段落，例如 1.8 V 對上 1.8 兆美元）。"""
    if h is None:
        return '（沒有附上）'
    from .deps import _matches
    from .text import close, numbers
    pre = [p for p in c.used_in if p != '*']
    if not pre:
        return '（起草者沒標這張卡用在頁面哪裡：請只查說法本身）'
    cand = []   # (顯示的文字, 拿來比對的文字)
    for i in h.items:
        if '@v' not in i.path and any(_matches(i.path, p) for p in pre):
            line = (f'〔題目〕{i.stem}' + ('（選項：' + '／'.join(map(str, i.options)) + '）' if i.options else '')
                    + _answer_text(i) + (f'（說明：{i.why}）' if i.why else ''))
            cand.append((line, line))
    for x in h.segments:
        if '@v' not in x.path and any(_matches(x.path, p) for p in pre) and not any(x.text in t for t, _ in cand):
            cand.append((_with_context(h, x), x.text))   # 題目的題幹、說明本身也是片段：已經附在題目裡就不重複

    def score(raw: str) -> int:
        found = numbers(raw)
        return (sum(1 for v in c.numbers if any(close(float(v), f) for f in found))
                + sum(1 for k in c.keywords if k and k in raw))
    scored = [(score(raw), k, t) for k, (t, raw) in enumerate(dict.fromkeys(cand))]
    if any(sc for sc, _, _ in scored):   # 有用到卡上數字或關鍵詞的，只送這些（used_in 標的是整個單元時很重要）
        scored = [x for x in scored if x[0]]
    out = [t if len(t) <= width else t[:width] + '…' for _, _, t in sorted(scored, key=lambda x: (-x[0], x[1]))]
    return '\n'.join(f'- {o}' for o in out[:n]) or '（沒有找到用在哪裡）'


def _card_prompt(c, today: str, h: Hall | None = None) -> str:
    # 不能上網時（例如免費金鑰沒有搜尋額度），改問「說法和原句是否一致＋依自己所知」
    tmpl = PROMPT_CARD if _tools(load_rules('recheck')) else PROMPT_CARD_OFFLINE
    return tmpl.format(
        today=today, claim=c.title, uses=_page_uses(h, c), layer=c.layer, type=c.type,
        attribution=f'（說的人：{"、".join(c.attribution)}）' if c.attribution else '',
        numbers='、'.join(map(str, c.numbers)) or '（無）', sources='；'.join(c.sources) or '（無）',
        url=c.url or '（無）', quote=c.quote or '（無）')


def _teaching_text(h: Hall, t: dict, around: int = 160) -> str:
    """教學值送重查：頁面上用到它的那段原文（前後各取一段）＋可讀的參考說明，不送 YAML 原樣。"""
    lines = [f'起草者設定的教學值（編號 {t["id"]}，只是代號）：{t.get("name", "")}，頁面取 {t.get("value", "")}']
    for s in h.segments:
        m = t.get('find') and re.search(t['find'], s.text)
        if m and (not t.get('unit') or s.unit == t['unit']):
            a, b = max(0, m.start() - around), min(len(s.text), m.end() + around)
            lines.append('頁面上的原文：' + ('…' if a else '') + s.text[a:b] + ('…' if b < len(s.text) else ''))
            break
    ref, why = t.get('reference') or {}, []
    if 'min' in ref or 'max' in ref:
        why.append(f'合理範圍 {ref.get("min", "?")}～{ref.get("max", "?")}')
    for k in ('note', 'source'):
        if ref.get(k):
            why.append(str(ref[k]))
    if why:
        lines.append('起草者的參考：' + '；'.join(why))
    return '\n'.join(lines)


def packets(h: Hall, units: list[Unit], today: str, blind_all: bool = False) -> list[dict]:
    """把要重查的單位打包。blind_all=True 時，所有選擇題都送盲答（不只送審的）。"""
    out = []
    seg = {s.uid: s for s in h.segments}
    items = {i.uid: i for i in h.items}
    for u in units:
        if u.route != 'C' or u.needs != 'recheck':
            continue
        if u.kind == 'card':
            out.append({'id': u.id, 'kind': 'card', 'prompt': _card_prompt(h.cards[u.id], today, h), 'why': u.why})
        elif u.kind == 'item':
            i = items[u.id]
            text = i.stem + ('\n選項：' + '／'.join(i.options) if i.options else '') + (f'\n說明：{i.why}' if i.why else '')
            out.append({'id': u.id, 'kind': 'text', 'why': u.why,
                        'prompt': PROMPT_TEXT.format(today=today, text=text, cards=_cards_text(h, u.cards))})
        else:
            s = seg.get(u.id)
            if s is None:   # 教學值
                t = next((t for t in h.teaching if u.id.endswith(':' + t['id'])), None)
                text = _teaching_text(h, t) if t else u.label
            else:
                text = _with_context(h, s)
            out.append({'id': u.id, 'kind': 'text', 'why': u.why,
                        'prompt': PROMPT_TEXT.format(today=today, text=text, cards=_cards_text(h, u.cards))})
    for i in h.items:
        if '@v' in i.path or i.type not in ('G4', 'daily') or not isinstance(i.answer, int) or len(i.options) < 2:
            continue
        if not blind_all and not any(u.id == i.uid and u.route == 'C' for u in units):
            continue
        out.append({'id': i.uid, 'kind': 'blind', 'answer_key': i.answer,
                    'prompt': PROMPT_BLIND.format(stem=i.stem, options='\n'.join(f'{k}. {o}' for k, o in enumerate(i.options)))})
    return out


def _cards_text(h: Hall, ids: list[str]) -> str:
    lines = []
    for cid in ids:
        c = h.cards.get(cid)
        if c:
            lines.append(f'- {c.id}｜{c.title}｜{c.layer}／{c.type}｜來源：{"；".join(c.sources) or "（無）"}｜原句：{c.quote or "（無）"}')
    return '\n'.join(lines) or '（這段沒有事實卡）'


# ---------- 送出 ----------
def _parse_json(text: str) -> dict:
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        raise ValueError('回覆裡沒有 JSON')
    return json.loads(m.group(0))


QUOTA_MSG = '每日額度用完：沒送，隔天用 --retry 補'


class DailyQuota(RuntimeError):
    """每天的額度用完（免費層級每個模型每天 20 次）：再退避也沒用，要等隔天重置。"""


def _send_with_retry(req, tries: int = 6) -> str:
    """429 與 5xx 退避重試；每日額度用完直接丟 DailyQuota；其他錯誤直接丟出。"""
    import urllib.error
    for i in range(tries):
        try:
            return urllib.request.urlopen(req, timeout=180).read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                body = e.read().decode(errors='ignore')
                if 'PerDay' in body:
                    raise DailyQuota(QUOTA_MSG) from e
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
        except (TimeoutError, urllib.error.URLError):
            if i == tries - 1:
                raise
        time.sleep(min(60, 10 * 2 ** i))
    raise RuntimeError('unreachable')


def ask_gemini(prompt: str, cfg: dict, transport=None) -> dict:
    g = cfg['gemini']
    key = os.environ.get(g['key_env'])
    if not key:
        raise RuntimeError(f'沒有 {g["key_env"]}：GitHub 排程在 repo 的 Actions secrets 設；Claude 雲端環境把金鑰存成網路密鑰，'
                           f'再把 {g["key_env"]} 設成任意佔位字（例如 proxy），由 proxy 換成真的金鑰')
    body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': {'temperature': 0}}
    tools = _tools(cfg)
    if tools:
        body['tools'] = [{t: {}} for t in dict.fromkeys(tools)]
    else:
        body['generationConfig']['responseMimeType'] = 'application/json'
    req = urllib.request.Request(g['endpoint'].format(model=g['model']), data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': key})
    send = transport or _send_with_retry
    data = json.loads(send(req))
    cand = (data.get('candidates') or [{}])[0]
    parts = (cand.get('content') or {}).get('parts')
    if not parts:   # 例如 finishReason＝MAX_TOKENS、SAFETY：沒有內容，記下原因，之後 --retry
        raise RuntimeError(f'Gemini 沒有回內容（finishReason：{cand.get("finishReason", "?")}）')
    text = ''.join(p.get('text', '') for p in parts if not p.get('thought'))
    return _parse_json(text)


def stand_in(root: Path = ROOT) -> dict | None:
    """Gemini 暫停、由別的模型代答的設定（rules/recheck.yaml 的 stand_in）；沒開就回 None。"""
    s = load_rules('recheck', root).get('stand_in') or {}
    return s if s.get('active') else None


def provider_for(asked: str | None, default: str = 'gemini', root: Path = ROOT, say=print) -> str:
    """要叫 Gemini、但代答開著 → 改成 manual（匯出代答包）。"""
    p = asked or default
    s = stand_in(root)
    if p == 'gemini' and s:
        say(f'Gemini 暫停（{s.get("why", "")}）：改匯出代答包，由 {s.get("by", "claude")} 工作階段填答後匯入')
        return 'manual'
    return p


def run(h: Hall, pk: list[dict], provider: str | None = None, out_dir: Path | None = None, transport=None) -> Path:
    """送出並存檔。manual：只匯出，等人填 response 欄位。"""
    cfg = load_rules('recheck')
    provider = provider or cfg.get('provider', 'manual')
    out_dir = out_dir or ROOT / 'recheck' / h.key
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f'{dt.date.today().isoformat()}-{provider}.jsonl'
    # 同一天再跑：已經拿到回覆的包沿用，不重送（中途停掉或額度用完後接著跑）
    old = {_key(r): r for r in load_results(path) if r.get('response')} if path.exists() else {}
    rows, quota = [], False
    for p in pk[: cfg.get('max_packets', 80)]:
        row = dict(p, provider=provider, model=cfg.get(provider, {}).get('model', ''))
        if provider == 'manual' and stand_in():
            row['stand_in'] = stand_in()['by']           # 代 Gemini 答的：Gemini 恢復後重做
        if _key(row) in old:
            row = old.pop(_key(row))
        elif provider == 'gemini':
            quota = _ask_into(row, cfg, transport, quota)
        rows.append(row)
        _write(path, rows + list(old.values()))   # 跑很久：寫一包存一包，中途停掉也留得住
    _write(path, rows)
    return path


def _key(r: dict) -> tuple:
    # 換了模型就重送：同一份結果檔只放同一個模型的回覆
    return r['id'], r.get('kind'), r.get('prompt'), r.get('model')


def _write(path: Path, rows: list[dict]) -> None:
    path.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')


def _ask_into(row: dict, cfg: dict, transport, quota: bool) -> bool:
    """送一包，結果寫進 row；回傳每日額度是否已用完（用完後其餘的包不送，直接記下）。"""
    if quota:
        row['error'] = QUOTA_MSG
        return True
    try:
        row['response'] = ask_gemini(row['prompt'], cfg, transport)
        row.pop('error', None)
    except DailyQuota:
        row['error'] = QUOTA_MSG
        return True
    except Exception as e:
        row['error'] = str(e)[:300]
    if transport is None and cfg.get('gemini', {}).get('pause_seconds'):
        time.sleep(cfg['gemini']['pause_seconds'])
    return False


def retry(path: Path, transport=None, cfg: dict | None = None) -> tuple[int, int]:
    """只重送檔案裡失敗（有 error、沒 response）的那幾包，其餘原樣留著；回傳（重送幾包，還剩幾包失敗）。
    免費額度常回 429：整批跑完再補，不必整批重來。"""
    cfg = cfg or load_rules('recheck')
    rows = load_results(path)
    tried, quota = 0, False
    for row in rows:
        if row.get('response') or not row.get('error') or row.get('provider') != 'gemini':
            continue
        if not quota:
            tried += 1
        quota = _ask_into(row, cfg, transport, quota)
        _write(path, rows)
    return tried, sum(1 for r in rows if r.get('error') and not r.get('response'))


# ---------- 判讀 ----------
def judge(row: dict, h: Hall, cfg: dict | None = None) -> dict:
    """一包重查結果 → close（結案）／expert（做成決策卡）／second_reader（查不到，要另一個讀者）／pending。"""
    cfg = cfg or load_rules('recheck')
    r = row.get('response')
    if not r:
        return {'id': row['id'], 'result': 'pending', 'why': row.get('error', '還沒有重查結果')}
    if row['kind'] == 'blind':
        ok = r.get('answer') == row['answer_key'] and not r.get('ambiguous')
        return {'id': row['id'], 'result': 'close' if ok else 'expert',
                'why': '盲答和答案一致' if ok else f'盲答選 {r.get("answer")}，答案是 {row["answer_key"]}'
                + ('；重查者認為題目有歧義' if r.get('ambiguous') else '')}
    v = r.get('verdict')
    if v not in VERDICTS:
        return {'id': row['id'], 'result': 'expert', 'why': f'看不懂的結論：{v}'}
    if v == '查不到':
        res = 'second_reader' if cfg.get('not_found_needs_second_reader', True) else 'expert'
        return {'id': row['id'], 'result': res, 'why': '重查者查不到；要另一個讀者重讀來源才能下結論（E-SEMI-07）'}
    if v in cfg['close_when']['verdicts']:
        card = h.cards.get(row['id'])
        if card and card.is_claim and cfg['close_when'].get('claims_need_quote') and not r.get('quote'):
            return {'id': row['id'], 'result': 'expert', 'why': '說是正確，但宣稱或推估沒附原句（E-SEMI-08）'}
        return {'id': row['id'], 'result': 'close', 'why': f'獨立重查：{v}', 'quote': r.get('quote', ''), 'source': r.get('source', '')}
    probs = '；'.join(str(x).strip().rstrip('。；') for x in r.get('problems') or [] if str(x).strip())
    return {'id': row['id'], 'result': 'expert', 'why': f'獨立重查：{v}' + (f'。{probs}' if probs else ''),
            'fix': r.get('fix', ''), 'quote': r.get('quote', ''), 'source': r.get('source', '')}


def draft_decisions(h: Hall, judged: list[dict], start: int = 1) -> list[dict]:
    """重查不一致的項目 → 決策卡草稿（append 到 decisions.yaml 由人看過再存）。"""
    out = []
    n = start
    seg = {x.uid: x for x in h.segments}
    for j in judged:
        if j['result'] not in ('expert', 'second_reader'):
            continue
        path = j['id'].split(':', 1)[1] if ':' in j['id'] else ''
        s = seg.get(j['id'])
        # 送的是頁面上的一段、又有建議改寫：專家選「照建議改」時，直接開這段的變更單
        change = {'1': [{'page': s.page, 'old': s.text, 'new': j['fix']}]} if s and j.get('fix') and j['fix'] != s.text else None
        out.append({
            'id': f'R{n}', 'to': '專家' if j['result'] == 'expert' else '第二位讀者（重讀來源）',
            'title': f'{j["id"]}：' + ('獨立重查和原文不一致' if j['result'] == 'expert' else '獨立重查找不到根據'),
            'brief': '。'.join(x.rstrip('。；') for x in (
                f'原文：「{s.text}」' if s else (f'卡片：{h.cards[j["id"]].title}' if j['id'] in h.cards else ''),
                j['why'], f'重查者建議改成：{j["fix"]}' if j.get('fix') else '',
                f'來源原句：「{j["quote"]}」（{j.get("source", "")}）' if j.get('quote') else '') if x) + '。',
            'options': [{'key': '1', 'label': '照重查的建議改（開變更單）'}, {'key': '2', 'label': '維持原文（重查者錯了）'},
                        {'key': '3', 'label': '再找一個讀者重讀來源'}],
            'covers': [path] if path else [], 'cards': [j['id']] if j['id'] in h.cards else [],
            'status': 'pending', 'origin': 'recheck', 'source': j['id']} | ({'change': change} if change else {}))
        n += 1
    return out


def load_results(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()]


DECISIONS_HEAD = """# 給真人的決策卡。covers：這張卡蓋到的內容路徑；決定前，這些內容在分流裡一律是「送專家」
# R 開頭的由獨立重查判讀後建立（foundry recheck <館> --judge <結果檔> --save）；change：選這個選項就開的變更單
"""


def save_decisions(h: Hall, drafts: list[dict]) -> list[str]:
    """把草稿接在 decisions.yaml 後面：不重寫原有內容（保留人寫的註解與格式）；同一個項目已有決策卡就跳過。"""
    p = h.root / 'decisions.yaml'
    cur = yamlio.read(p, []) or []
    have = {d['id'] for d in cur}
    seen = {d.get('source') for d in cur if d.get('source')}
    new = []
    for d in drafts:
        if d.get('source') in seen:   # 同一個項目已經有決策卡（重複判讀同一份結果）
            continue
        while d['id'] in have:
            d['id'] = f'R{int(d["id"][1:]) + 1}'
        have.add(d['id'])
        seen.add(d.get('source'))
        new.append(d)
    if new:
        text = p.read_text(encoding='utf-8') if p.exists() else ''
        if not cur:   # 空檔（或只有 []）：只留註解
            text = ''.join(l for l in text.splitlines(keepends=True) if l.startswith('#')) or DECISIONS_HEAD
        if text and not text.endswith('\n'):
            text += '\n'
        p.write_text(text + yamlio.dump(new), encoding='utf-8')
    return [d['id'] for d in new]
