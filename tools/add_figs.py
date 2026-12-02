#!/usr/bin/env python3
"""노트마다 그림(fig) 데이터를 붙인다. 모든 숫자는 실행해 확인한 값."""
import json, math

def fare(km):
    return 1400 if km <= 10 else 1400 + math.ceil((km - 10) / 5) * 100

blank = [[0] * 10 for _ in range(10)]
before = [row[:] for row in blank]
for r in range(2, 7):
    for c in range(2, 7):
        before[r][c] = 255
before[8][8] = 255
after = [[0] * 10 for _ in range(10)]
for r in range(3, 6):
    for c in range(3, 6):
        after[r][c] = 255
spot = [[0] * 5 for _ in range(5)]; spot[2][2] = 255
blur = [[0] * 5 for _ in range(5)]
for r in range(1, 4):
    for c in range(1, 4):
        blur[r][c] = 28
chess = [[255 if (r + c) % 2 == 0 else 0 for c in range(8)] for r in range(8)]

FIG = {
 "d01": {"type": "bars", "title": "나이별 요금 (원)", "items": [["0~7세", 0], ["8~13세", 5000], ["14~64세", 12000], ["65세 이상", 6000]]},
 "d02": {"type": "bars", "title": "날마다 스쿼트 개수 — 7일 합계 175", "items": [[f"{d}일", 10 + 5 * (d - 1)] for d in range(1, 8)]},
 "d03": {"type": "bars", "title": "점수와 평균선 77.5 — 선보다 긴 막대가 ‘평균 초과’", "items": [["70", 70], ["85", 85], ["90", 90], ["65", 65]], "ref": 77.5, "ref_label": "평균 77.5", "max": 100},
 "d04": {"type": "strip", "title": "nums[1:4] — 1번부터 4번 앞까지", "values": [5, 3, 9, 1, 7], "pick": [1, 2, 3]},
 "d05": {"type": "bars", "title": "1,870원 거스름돈 — 동전별 개수 (모두 9개)", "items": [["500원", 3], ["100원", 3], ["50원", 1], ["10원", 2]]},
 "d06": {"type": "flow", "title": "아이디 패턴을 조각으로 읽기", "steps": ["[a-z] 소문자 1글자", "[a-z0-9]{4,11} 소문자·숫자 4~11글자", "합계 5~12글자, 그 밖의 글자 불가"]},
 "d07": {"type": "bars", "title": "인기투표 결과 d = {'김': 3, '이': 2, '박': 1}", "items": [["김", 3], ["이", 2], ["박", 1]]},
 "d08": {"type": "flow", "title": "숫자가 CSV를 지나가는 길", "steps": ["{'score': 90} 숫자", "파일 안: 90 (글자)", "읽기: '90' 문자열", "int('90') → 90 숫자"]},
 "d09": {"type": "grids", "title": "uint8 픽셀에 +10", "panels": [["원본", [[250, 100]]], ["uint8 그대로 +10", [[4, 110]]], ["int16 → clip", [[255, 110]]]]},
 "d10": {"type": "grids", "title": "(r + c) % 2 == 0 인 칸만 255 → 흰 칸 32개", "panels": [["8×8 체스판", chess]], "nolabel": True},
 "d11": {"type": "grids", "title": "흰 점 하나에 3×3 블러", "panels": [["원본", spot], ["평균 블러: 28로 번짐", blur], ["중간값 블러: 사라짐", [[0] * 5 for _ in range(5)]]]},
 "d12": {"type": "grids", "title": "침식 3×3 전후 — 윤곽선 2개 → 1개", "panels": [["원본 (흰 26칸)", before], ["침식 후 (흰 9칸)", after]], "nolabel": True},
 "d14": {"type": "grids", "title": "경계 한 줄에 샤프닝 — 100|150 이 50|200 으로 벌어짐", "panels": [["원본", [[100, 100, 100, 150, 150, 150]]], ["샤프닝 후", [[100, 100, 50, 200, 150, 150]]]]},
 "d15": {"type": "line", "title": "거리별 요금 — 5km마다 계단처럼 오른다", "points": [[k, fare(k)] for k in range(0, 31)], "xlabel": "km", "ylabel": "원", "step": True},
 "d16": {"type": "flow", "title": "독립 if 세 개 → 오류를 모두 모음", "steps": ["아이디 규칙 검사", "비밀번호 8자 검사", "두 비밀번호 비교", "errors 리스트 → 비었으면 통과"]},
 "d17": {"type": "boxes", "title": "상자 안에 비율을 지켜 넣기", "boxes": [["원본 1200×800", 1200, 800], ["상자 300×300", 300, 300], ["결과 300×200", 300, 200]]},
 "d18": {"type": "bars", "title": "같은 255라도 흑백 밝기는 다르다 (평균이면 모두 85)", "items": [["빨강", 76], ["초록", 150], ["파랑", 29]], "max": 255, "ref": 85, "ref_label": "단순 평균 85"},
 "d19": {"type": "table", "title": "df[df[\"점수\"] >= 80] → 강조한 2행만 남는다", "rows": [["이름", "점수", "반"], ["가", "72", "1"], ["나", "88", "2"], ["다", "95", "1"], ["라", "60", "2"]], "hi": [2, 3]},
 "d20": {"type": "bars", "title": "지점별 합계 vs 평균 (만 원)", "items": [["강남 합계", 300], ["홍대 합계", 200], ["강남 평균", 100], ["홍대 평균", 100]]},
 "d21": {"type": "bars", "title": "[10, 빈칸, 30]의 평균 — 처리 방법에 따라", "items": [["그대로 (빈칸 제외)", 20], ["dropna()", 20], ["fillna(0)", 13.33]], "max": 30},
 "d22": {"type": "line", "title": "월별 매출 (만 원) — 꺾은선은 변화를 보여 준다", "points": [[11, 210], [12, 290]], "xlabel": "월", "ylabel": "만 원"},
 "d23": {"type": "bars", "title": "원형도 — 기준 0.85 아래는 동전 아님", "items": [["원 r=50", 1.0], ["정사각형", 0.785]], "max": 1.0, "ref": 0.85, "ref_label": "기준 0.85"},
 "d24": {"type": "scatter", "title": "사과 6개와 모델이 찾은 선: 무게 130", "points": [[150, 15, 1], [140, 14.5, 1], [160, 16, 1], [110, 10, 0], [120, 11.5, 0], [100, 9.5, 0], [131, 13, 2]], "split": 130, "xlabel": "무게(g)", "ylabel": "크기(cm)", "legend": ["불량", "양품", "새 사과 131g"]},
 "d25": {"type": "bars", "title": "테스트 4줄 안의 ‘이상’ 개수 (전체 비율이면 1)", "items": [["stratify=y", 1], ["stratify 없음, seed 0", 0], ["stratify 없음, seed 1", 1], ["stratify 없음, seed 5", 0]], "max": 2},
 "gini": {"type": "bars", "title": "나눈 뒤 지니 불순도 (낮을수록 잘 가름)", "items": [["나누기 전", 0.5], ["분할 A", 0], ["분할 B", 0.5]], "max": 0.5},
}

p = "site/data/notes.json"
d = json.load(open(p, encoding="utf-8"))
for n in d["notes"]:
    key = "gini" if "gini" in n["id"] else ("d%02d" % n["day_label"] if n.get("day_label") else None)
    if n["id"].endswith("ml-24-fit-predict"): key = "d24"
    if n["id"].endswith("ml-25-stratify"): key = "d25"
    if key in FIG:
        n["fig"] = FIG[key]
missing = [n["id"] for n in d["notes"] if "fig" not in n]
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("missing:", missing)
