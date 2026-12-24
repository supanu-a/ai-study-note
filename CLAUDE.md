# AI 공부 노트 — 프로젝트 메모

평일마다 배운 내용을 복습 노트로 쌓아 가는 개인 학습 사이트이자 포트폴리오다.
비공개 값(수업 저장소 이름, PRIVATE_TERMS)은 git에 올리지 않는 `CLAUDE.local.md`에만 있다.

## 구조
```
site/            공개 정적 사이트(빌드 도구 없음)
  index.html     홈 · 복습 노트 · AI 데일리 (해시 라우팅 SPA)
  lab.html       실험실 (tools/lab/build.py가 만든 결과물 — 직접 고치지 않는다)
  data/          notes.json · days.json · daily.json · state.json · posts.json
ops/             운영 문서(RUNBOOK.md)·스크립트·스킬 원본·테스트
tools/           노트·그림 생성기, 실험실 원본(tools/lab/lab.src.html)·빌드·검증 도구
.claude/skills/  ops/skills/* 복사본
```

## 절대 규칙
- **강사 자료는 비공개.** 원문·diff·첨부·강사 코드는 사이트나 공개 저장소에 넣지 않는다. 사이트에는 직접 다시 쓴 복습 글과 실험 결과만.
- **수업 저장소는 읽기 전용.** 대상은 CLAUDE.local.md에 적힌 저장소 하나뿐. 강사 원본 저장소는 보지 않는다. 푸시·커밋·강제 덮어쓰기 금지, 저장소 안의 코드·워크플로 실행 금지.
- 유료 API, 카드 등록, 플랜 업그레이드를 전제로 하지 않는다.
- 키·토큰·개인 설정을 저장소에 넣지 않는다(환경 변수나 OS 키체인, `gh auth login`만).
- 테스트용 기사를 실제 뉴스처럼 게시하지 않는다. AI 데일리는 공식 원문으로 확인한 것만.
- 개인정보가 조금이라도 의심되면 공개 파일에서 뺀다. 배포 전 `check_public.py`(PRIVATE_TERMS)가 막는다.
- 공개 `state.json`에는 `lesson` / `news` / `deploy` 키의 상태·시각·기준 SHA만. runs·last_detail·repo·오류 상세 금지. 화면에 배포 시각·기준 시각을 쓰지 않는다.
- 예시 전화번호는 `010-0000-0000` 같은 가짜만, 예시 아이디는 `cat2026`처럼 학원을 떠올리지 않는 값만.

## 화면 규칙 (요청 없이 바꾸지 않는다)
- index.html: 순검정 배경·흰 글자, 강조 노랑 #ffe600·시안 #00e5ff·연두 #7cff6b·마젠타 #ff4fd8. 제목·라벨 IBM Plex Mono. 회색 글자 금지. 코드 강조 `.k` 노랑 굵게, `.s` 연두, `.n` 마젠타, `.c` 시안 기울임.
- 라우트 `#home` `#notes` `#words` `#note-<id>` `#daily` `#daily-<날짜>[-gov|-llm|-kr|-intl]`. 헤더 메뉴 글자 앞에 `~/`. 홈에서 로고를 누르면 살짝 떨리고(동작 줄이기면 안 떨림) 데이터를 다시 불러온다. 푸터는 비어 있다.
- 홈·노트 목록은 읽기 편한 원래 구성. 홈 첫 부분(제목·카드·그림)은 터미널 창 하나(제목줄 점 노랑·시안·연두 + `~/ai_study/today.md`, 첫 줄 `$ cat today.md_`). 홈 그림은 고정 그림이 아니라 가장 최근 노트의 `fig`(아래에 그 노트 링크). 그림 위에 '오늘의 단어'(단어장에서 무작위 하나, 누르면 뜻, '다른 단어'·로고·화면 다시 열기 때 바뀜). 홈 맨 아래 ‘수업 달력’: 수업 노트 날짜로 월~금 칸, 단계 색(노트 흰 테두리 → 실험 있음 시안 → 회고 씀 연두), 수업 없는 평일은 점선. 랜덤 크기 사각형(bento)은 데일리 목록 화면에만(6열 / 태블릿 4열 / 모바일 2열, 한 줄 높이 맞춤). 마감판마다 큰 박스 하나(왼쪽 위 날짜) 안에 면 사각형, 색은 면별 고정(1면 노랑·2면 시안·3면 연두·4면 마젠타), 글이 길수록 넓게. 데일리 화면에 마감·수집 시각, 수집 규칙 같은 운영 문구를 쓰지 않는다. 상세 화면 왼쪽 위에 ‘← 뒤로’.
- lab.html: index.html과 같은 테마(순검정·흰 글자, 노랑·시안·연두·마젠타, IBM Plex Mono). 머리글(높이·메뉴 `~/home ~/notes ~/words ~/daily ~/lab`·위치)·글자 크기·본문 폭(1080px)도 index.html과 똑같이 두고, 두 페이지 사이 이동은 view transition으로 머리글은 고정·본문만 바뀐다. 코드 색은 키워드 노랑·함수 시안·숫자 마젠타·문자열 연두·주석 시안 기울임.
- 노트 화면 UX(2026-12-24 추가, 색·테마는 그대로): 왼쪽 목차(`#sb`)·검색·묶음 접기·복습 진행률은 `site/data/notes.json`의 `topic`·`day_label`에서 매번 자동으로 만든다 — 노트가 새로 생겨도 목차 마크업을 손으로 고칠 필요가 없다. 노트에 실험이 있으면(`LAB_IDS`, 노트 id와 실험 id가 다른 27일차 KNN은 `LAB_ALIAS`) 노트 안에 `lab.html#x-<실험 id>` iframe을 넣고 `크게 보기 (S)`·`새 탭 ↗`·`전체 코드 (C)`(핵심 코드+연습 정답 모달)·하단 `← 이전 / N / M / 다음 →`·단축키 `←` `→` `S` `C` `Esc`가 붙는다. 새 실험은 `LAB_IDS`에 노트 id 한 줄만 넣으면 된다.
- 사각형 버튼(a.tile, .tabs a, .btn): 마우스를 올리면 끈적한 물이 약 3.3초(요소마다 3.1~3.5초 무작위)로 차고, 차 있던 칸은 위 1/5까지 빠르게 빠진 뒤 천천히 빠지고, 탭은 다른 탭이 차면 지금 탭이 빠진다. 누르면 밀렸다 튕긴다.

## 복습 노트
- 제1원리 순서: 문제 → 그림 → 가장 작은 사실 → 내 예상 → 조건 하나 바꾸기 → 코드 → 실험(LAB_IDS에 있는 노트만) → 다시 만들기 → 회고.
- 모든 노트에 그림(`fig`) 하나 이상(bars, grids, strip, flow, boxes, table, line, scatter).
- 노트 코드는 실제로 실행해서 주석의 출력값을 확인한다.
- 독자는 2026년 10월 말에 파이썬을 시작한 초보자. 리스트·for·if·append 수준으로 설명하고, 처음 보는 함수는 입력·반환값부터. 심화는 접어 둔다.
- id 형식: `YYYY-MM-DD-dNN-주제` 또는 `YYYY-MM-DD-ml-NN-주제`.
- 회고(`retros`, `tried`)는 자동 실행이 절대 덮어쓰지 않는다.

## 단어장
- `#words`(맨 위 메뉴 `~/words`). 원본 `site/data/words.json`(g 묶음·w 단어·say 읽기·mean 뜻·code·out·day). 단어만 보이고 펼치면 뜻·예시·배운 날 노트.
- 새 수업 노트를 쓸 때마다 그날 처음 나온 핵심 용어를 함께 추가한다(평일 자동 실행도 같은 절차, first-principles-note 7단계).
- `out`이 있는 예시는 실제 실행 결과와 글자 하나까지 같아야 한다: `python tools/words_check.py` → words ok.

## 실험실
- 원본은 `tools/lab/lab.src.html`, 빌드는 `python tools/lab/build.py`.
- `code(s)`는 그대로 실행되는 Python, `out(s)`는 실제 실행 결과와 글자 하나까지 같아야 한다.
- 새 수업 노트가 추가된 실행(`note_written`)은 그 일차 실험을 `tools/lab/lab.src.html`에 추가하고 `python tools/lab/build.py`로 `site/lab.html`을 다시 만든다. `site/index.html`은 `LAB_IDS`에 id를 넣는 등 필요한 부분만 고친다.
- 테스트(`run_tests.sh`·lab 검증)를 통과하면 이 변경을 그날 커밋에 함께 넣어 푸시한다. 테마·레이아웃(색·머리글·본문 폭·타이포)은 바꾸지 않는다.
- 새 노트가 없는 실행(`no_change` 등)은 lab 파일을 건드리지 않는다.

## AI 데일리
- 마감판 하나 = 네 면: 1면 정부 지침(최대 3), 2면 대형 LLM 기업 프로젝트(최대 6), 3면 한국 테크 기업(최대 5), 4면 해외 규제(최대 4, 2026-12-03판부터). 공식 원문 링크와 발표일 필수, 주요 매체 보도는 `press` 보충 링크로. 모든 항목에 `why`(왜 중요한가), 4면은 `korea_impact`(한국 기업·사회 영향)도 필수 — 공식 원문 사실에서 추론한 편집 해설만. 형식은 `ops/skills/official-daily/SKILL.md`.

## 확인 방법 (작업할 때마다)
Windows에서는 `python3`가 스토어 바로가기라서 `~/.local/shim/python3`(→ python)를 PATH 앞에 둔다.
1. `bash ops/tests/run_tests.sh` → 18개 PASS (`SITE_DIR=site`면 실제 사이트 공개 검사 포함)
2. `PRIVATE_TERMS=... python -I ops/scripts/check_public.py --site site [--mirror W/course.git --rev HEAD]` → ok
3. `python tools/lab/harness.py 80 && python tools/lab/runpy.py` → mismatch 0, `python tools/lab/exhaust.py` → bad 0
4. `python tools/lab/ui.py` → errors [], `python tools/words_check.py` → words ok
5. `python -m http.server --directory site` 에서 메뉴 → lab → 실험 → 복습 노트 → 다시 실험 이동 확인

## 작업 방식
- 바꾸기 전에 무엇을 바꿀지 한 줄로 말하고, 끝나면 확인 결과와 함께 짧게 보고한다.
- 커밋은 기능 단위. 공개 저장소에 올리기 전에는 반드시 check_public 통과.
- 매일 절차는 `ops/RUNBOOK.md`.
