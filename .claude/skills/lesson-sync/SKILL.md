---
name: lesson-sync
description: 수업 저장소(예약 작업 지시문에 명시)의 새 커밋을 읽기 전용으로 감지해 노트 대상을 정할 때 사용
---
# 수업 변경 감지

목적: 새로 올라온 수업 파일을 찾아 날짜·일차별 노트 대상을 정한다. 저장소에는 아무것도 쓰지 않는다.

사용 시점: 매일 실행의 첫 단계, 또는 사용자가 수업 노트 갱신을 요청할 때.

입력: `data/state.json`의 `lesson.last_source_sha`.

절차
1. `add_repo`(지시문의 수업 저장소, read). 실패하면 `checkpoint --stage lesson --status repo_unreachable`(변경 없음 아님) 후 종료. --detail에는 저장소 이름·토큰 등을 쓰지 않는다.
2. `watch_course.py --last-sha <last_source_sha>` 실행. 강사 코드·노트북·워크플로는 실행하지 않는다(읽기만).
3. `no_change`면 노트 생략하고 `checkpoint --status no_change --source-sha <head>`.
4. `changed`면 commits를 class_date(실제 수업일)·day(일차)로 묶어 first-principles-note 스킬로 수업일당 노트 1편. 과거 날짜 커밋은 그 날짜로, 날짜를 모르면 legacy.
5. 노트를 merge-notes로 넣은 뒤에만 `checkpoint --stage lesson --status note_written --source-sha <head> --source-time <head_time>`.

성공 기준: 저장소 무변경, 노트 숫자는 직접 실행해 확인, 공개 검사 통과.
