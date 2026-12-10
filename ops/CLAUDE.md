# AI 공부 사이트 — 프로젝트 메모

## 저장소 역할
- 수업 원본(읽기 전용, 비공개): 저장소 주소는 이 공개 파일에 적지 않는다. 예약 작업 지시문에만 있다. fetch만 하고 쓰거나 코드를 실행하지 않는다.
- 이력 속 INSTRUCTOR_COMMITS.md(강사 커밋 기록)로 커밋 제목 → 실제 수업일을 찾는다. 제목이 겹치면 순서대로 맞춘다. 재구성 시각 이후 새 커밋은 커밋 날짜를 믿는다(`--trust-after`). 일차표는 `data/days.json`.
- 사이트 + 운영 키트: 이 공개 저장소(site/ 는 GitHub Pages로 배포). 회고·직접 해 봄 기록은 방문자 브라우저(localStorage)에만 있고 자동 실행은 건드리지 않는다.

## 공개 범위
- 이 아티팩트의 모든 파일(data/*.json, ops/**)은 공유하면 누구나 열 수 있다. 저장소 이름·계정 이름·사람 이름·학원 이름·토큰·오류 상세·실행 기록을 쓰지 않는다.
- 비공개: 수업 저장소 파일·diff·첨부·감지 결과 JSON(작업 폴더에만). 노트에는 직접 다시 쓴 설명과 새 작은 예만.
- data/state.json에는 중복 방지에 필요한 값(상태·시각·기준 SHA)만 둔다. runs·last_detail·repo 필드를 쓰지 않는다.

## 화면 규칙
- 고대비 코딩 테마: 순검정 바탕, 흰 글자, 강조는 노랑 #ffe600·시안 #00e5ff·연두 #7cff6b·마젠타 #ff4fd8. 제목·라벨은 IBM Plex Mono. 회색 글자 쓰지 않음.
- 실험실(lab.html)은 별도 차콜 테마의 단일 파일. 노트 하나당 실험 하나, 코드와 실행 결과는 실제 Python 결과와 같아야 함. 새 수업 노트가 추가된 실행(note_written)은 그 일차 실험을 tools/lab/lab.src.html에 추가하고 `python tools/lab/build.py`로 site/lab.html을 다시 만들며, site/index.html은 LAB_IDS에 id를 넣는 등 필요한 부분만 고친다 — 테스트(run_tests.sh·lab 검증)를 통과하면 같은 커밋에 넣어 푸시하고, 테마·레이아웃(색·머리글·본문 폭·타이포)은 바꾸지 않는다. 새 노트가 없는 실행(no_change 등)은 lab 파일을 건드리지 않는다.

## AI 데일리
- 마감판 하나 = 네 면: 1면 정부 지침(24시간), 2면 LLM 기업 프로젝트(회사별 최신 현황), 3면 한국 테크 기업(최근 3일), 4면 해외 규제(최근 3일, 공식 원문 + 주요 매체 보도 링크). 모든 항목에 왜 중요한가, 4면에는 한국 기업·사회 영향 해설을 붙인다. 형식은 `ops/skills/official-daily/SKILL.md`.

## 학습자 수준
- 초급(파이썬 기초 → NumPy/OpenCV/Tkinter/pandas → 머신러닝). 변수·조건문·반복문·함수 중심 설명, 처음 보는 함수는 입력·반환값부터. 심화는 접어 둔다.

## 명령
- 테스트: `bash ops/tests/run_tests.sh` (SITE_DIR=site 를 주면 실제 사이트 공개 검사 포함)
- 수업 자료 확인: `python3 -I ops/scripts/watch_course.py --repo <예약 작업 지시문의 수업 저장소 주소> --workdir W --last-sha SHA --out W/course.json` 
- 계획/중복 방지: `python3 -I ops/scripts/state_tool.py plan --state data/state.json --daily data/daily.json --source-sha SHA`
- 공개 검사: `python3 -I ops/scripts/check_public.py --site SITE [--mirror W/course.git --rev HEAD]`
- 매일 절차: `ops/RUNBOOK.md`
