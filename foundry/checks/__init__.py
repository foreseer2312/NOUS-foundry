"""檢查關卡。每一項檢查回傳 Finding；level 決定能不能過關：

- block：必過關卡擋下，CI 失敗（數字算錯、禁用寫法、和官方規格衝突又沒寫明是教學值、卡片缺必填欄位）
- warn：放行前要處理；交給分流決定是程式可修、agent 再查，還是送人
- info：留紀錄，不影響放行
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class Finding:
    code: str
    level: str
    hall: str
    target: str          # 卡號或「頁:路徑」
    msg: str
    rule: str = ''       # 規範出處或錯誤紀錄編號
    fixable: bool = False  # 程式可以直接修（例如選項長度、補單位），不必查證
    cards: list[str] = field(default_factory=list)
    text: str = ''

    def to_dict(self) -> dict:
        return asdict(self)


CODES = {
    'I1': '卡片缺必填欄位或格式不對', 'I2': '宣稱或推估的卡沒有原句', 'I3': '沒有網址或快照日',
    'I4': '下次查核日和保存期限對不上', 'I5': '只有單一來源', 'I6': '來源只有第三級',
    'C1': '選項長度差太多', 'C2': '時效詞沒有年份', 'C2b': '現況數字沒有年份', 'C5': '數字對不到事實卡',
    'C6': '用了宣稱的數字，沒寫是誰說的', 'C7': '禁用寫法', 'C8': '人物事蹟的強動詞要對到原句',
    'C9': '帶年份的說法沒有事實卡', 'C10': '計分題用到現況層的數字', 'C11': '數值題的答案寫在題目裡',
    'R1': '文字裡的算式算不對', 'R2': '公式重算和頁面不一致', 'R3': '和官方規格不一致', 'R4': '文字算式讀不懂',
    'P0': '教學值沒有參考範圍', 'P1': '教學值和公開量測差一個數量級以上',
}
