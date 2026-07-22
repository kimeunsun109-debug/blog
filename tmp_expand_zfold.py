# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(__file__).resolve().parent / "scripts" / "blog_posts_templates_1_4.py"
t = p.read_text(encoding="utf-8")
old = "와.. 좋은데?? 하는 순간이 제일 위험해요. 24시간만 식히면 카드값이 울어요… 엉엉\n</p>"
new = (
    "와.. 좋은데?? 하는 순간이 제일 위험해요. 24시간만 식히면 카드값이 울어요… 엉엉<br><br>\n"
    "직접 표로 적어보면 생각보다 단순해져요. 저도 처음엔 앱 다섯 개 열어놓고 멘탈 나갔는데,<br>\n"
    '결국 <b style="color:#2B6DE5;">최종가 / 약정 / 수령일</b> 세 줄만 남기니까 결정이 빨라졌습니다.<br>\n'
    "예약 오픈 전에는 구폰 외관 사진·IMEI·멤버십 포인트만 미리 준비해 두세요. 당일엔 손이 빨라야 하거든요 ㅋㅋ\n"
    "</p>"
)
if old not in t:
    raise SystemExit("anchor not found")
p.write_text(t.replace(old, new, 1), encoding="utf-8")
print("ok")
