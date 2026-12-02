# 매일 실행 절차 (Asia/Seoul 20:00, Claude Code 예약 작업)

사이트 아티팩트 slug: `316478f9-8cb2-4dc6-b540-04be072fe5b0`  · 공개 주소: `https://claude.ai/artifact/76kgirFkUxYmwRQEMXoSDd`

## 0. 복원
1. 아티팩트 파일 목록 확인(버전) → index.html, data/*.json, ops/** 를 작업 폴더 `site/`에 같은 경로로 저장(`.py.txt`·`.sh.txt`는 끝의 `.txt`를 떼서 저장). `ops/skills/*` 는 `.claude/skills/*`에도 복사. `ops/CLAUDE.md`를 읽는다.
2. `bash site/ops/tests/run_tests.sh` — 실패하면 배포하지 말고 원인 기록.
3. run_id = `<UTC ISO>-<scheduled|manual>`.

## 1. 수업 단계 (lesson-sync 스킬) — 읽기 전용
- 대상: 예약 작업 지시문에 적힌 수업 저장소 하나만(이 공개 파일에는 이름을 적지 않음). 푸시·커밋·코드 실행 없음.
- 먼저 `add_repo`(지시문의 owner·repo, access read)로 이 실행에 저장소를 붙인다. 그다음 `watch_course.py --last-sha <state.lesson.last_source_sha>`.
- `repo_unreachable` → `checkpoint --stage lesson --status repo_unreachable --detail ..` (변경 없음 아님) 후 2단계로.
- `no_change` → `checkpoint --status no_change --source-sha <head>`.
- `changed` → commits의 class_date(실제 수업일)·day(일차)로 묶어 수업일당 노트 1편(first-principles-note) → merge-notes → 그 다음에만 `checkpoint --stage lesson --status note_written --source-sha <head> --source-time <head_time>`.

## 2. 뉴스 단계 (official-daily 스킬) — 세 면(정부 지침·LLM 기업 프로젝트·한국 테크), 수업 결과와 무관, 주말 포함
- `state_tool.py plan` → `news_needed`가 false면 건너뜀(중복 발행 방지).
- 편집한 edition을 `merge-daily` 후 `checkpoint --stage news --status ok|empty|failed`.

## 3. 배포
1. `PRIVATE_TERMS=<지시문의 비공개 단어 목록> python3 -I site/ops/scripts/check_public.py --site site` --mirror W/course.git --rev HEAD.
2. 바뀐 data/*.json(필요 시 index.html, ops/**)만 patch로 올린다. 스크립트는 `.py.txt`/`.sh.txt` 이름으로. 결과 JSON·미러·수업 저장소 파일은 절대 올리지 않는다.
3. conflict → 최신 data를 다시 받아 같은 merge 명령을 다시 적용(멱등)하고 재시도. state는 `merge-state`로 합친다.
4. 성공 후 `record-deploy --at <now UTC> --version <새 버전>` → state.json만 다시 배포.
5. state.json에 실행 기록(runs)·오류 상세·저장소 이름을 쓰지 않는다(공개 파일). 보고는 SendUserMessage로만.

## 4. 보고
SendUserMessage로: 수업 단계 결과(실패면 원인과 사용자가 할 한 단계), 데일리 마감판 날짜·건수·링크, 배포 시각 vs 원본 기준 시각, 다음 실행 20:00 KST. 회고(db)는 절대 쓰지 않는다.
