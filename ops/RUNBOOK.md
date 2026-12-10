# 평일 실행 절차 (Asia/Seoul 월~금 21:00, Claude Code 클라우드 예약 작업)

사이트는 이 저장소의 `site/`이고, main에 푸시하면 `.github/workflows/pages.yml`이 테스트·공개 검사를 거쳐 GitHub Pages로 배포한다.
데일리 마감 기준은 20:00 KST이고, 21:00 실행은 그날 20시 마감판을 만든다. 월요일 1면은 금요일 20:00 이후 소식부터.

## 0. 준비
1. 이 저장소의 main 최신 상태에서 시작한다(`git pull --ff-only`). `ops/skills/*`는 `.claude/skills/*`에도 있다.
2. `bash ops/tests/run_tests.sh` — 실패하면 커밋·푸시하지 말고 원인을 보고.
3. 수업 저장소 미러·감지 결과 JSON은 이 저장소 **밖**의 작업 폴더(예: `../W`)에만 둔다. 절대 커밋하지 않는다.

## 1. 수업 단계 (lesson-sync 스킬) — 읽기 전용
- 대상: 예약 작업 지시문에 적힌 수업 저장소 하나만(이 공개 파일에는 이름을 적지 않음). 푸시·커밋·코드 실행 없음.
- `watch_course.py --repo <지시문의 주소> --workdir ../W --last-sha <state.lesson.last_source_sha> --trust-after <지시문의 값> --out ../W/course.json`
- `repo_unreachable` → `checkpoint --stage lesson --status repo_unreachable` (변경 없음 아님) 후 2단계로.
- `no_change` → `checkpoint --status no_change --source-sha <head>`.
- `changed` → commits의 class_date(실제 수업일)·day(일차)로 묶어 수업일당 노트 1편(first-principles-note) → 그날 새 용어를 단어장 `site/data/words.json`에 추가(`python3 tools/words_check.py` → words ok) → merge-notes → 그 다음에만 `checkpoint --stage lesson --status note_written --source-sha <head> --source-time <head_time>`.

## 2. 뉴스 단계 (official-daily 스킬) — 네 면(정부 지침·LLM 기업 프로젝트·한국 테크·해외 규제), 수업 결과와 무관
- `state_tool.py plan` → `news_needed`가 false면 건너뜀(중복 발행 방지).
- 편집한 edition을 `merge-daily` 후 `checkpoint --stage news --status ok|empty|failed`.

## 3. 커밋과 배포
1. `PRIVATE_TERMS=<지시문의 비공개 단어 목록> python3 -I ops/scripts/check_public.py --site site --mirror ../W/course.git --rev HEAD` — 실패하면 커밋하지 않는다.
2. 커밋 대상은 바뀐 `site/data/*.json`. 새 노트가 있는 실행(`note_written`)은 `tools/lab/lab.src.html`·`site/lab.html`(build.py 결과)·`site/index.html`(`LAB_IDS` 등 필요한 부분)도 같은 커밋에 넣는다 — `bash ops/tests/run_tests.sh`와 lab 검증(harness·runpy·exhaust·ui)을 통과한 경우에만. 새 노트가 없는 실행(`no_change` 등)은 lab 파일을 건드리지 않는다. `lab.html`·`index.html`의 테마·레이아웃(색·머리글·본문 폭·타이포)은 바꾸지 않는다.
3. `record-deploy --at <now UTC>`로 state.json의 deploy 시각을 갱신해 같은 커밋에 넣는다.
4. main에 푸시. 거부되면 `git pull --rebase`로 최신을 받아 같은 merge 명령을 다시 적용(멱등)하고 재시도.
5. state.json에 실행 기록(runs)·오류 상세·저장소 이름을 쓰지 않는다(공개 파일).

## 4. 보고
수업 단계 결과(실패면 원인과 사용자가 할 한 단계), 데일리 마감판 날짜·면별 건수·링크, 푸시한 커밋과 배포 결과, 다음 실행 시각(다음 평일 21:00 KST). 회고는 방문자 브라우저에만 있으므로 자동 실행과 무관하다.
