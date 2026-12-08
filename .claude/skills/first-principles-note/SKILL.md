---
name: first-principles-note
description: 강사 변경분(또는 자체 예제)으로 제1원리 5단계 복습 노트를 data/notes.json 형식으로 쓸 때 사용
---
# 제1원리 복습 노트

목적: 학습자가 내일 혼자 같은 문제를 다시 풀 수 있게 만든다.

입력: 동기화 결과의 변경 파일(비공개 작업 폴더에서만 읽음), 수업 날짜, 일차(경로에서 인식된 경우).

절차
1. 변경 파일을 주제별로 묶고 노트 1편 = 주제 1개. 일차가 확인되면 `day_label`에 숫자, 이름은 ‘주제-14일차’.
2. `kind`: 실제 그날 변경분 근거면 `lesson`, 다른 날 자료면 `legacy`, 자료 없이 만든 예제면 `standalone`(basis에 이유 명시).
3. 필드: problem(한 문장) → facts(입력·출력·아는 개념을 작은 값으로) → predict(선택지·정답·이유·표) → change(원인 하나만 바꿈) → code(배운 문법 위주, 처음 보는 함수는 입력·반환값부터) → exercise(힌트 여러 개·접힌 정답) → deep(선택 심화).
4. 노트마다 `fig` 하나를 넣는다(필수). 종류: bars {items:[[이름,값]], max?, ref?, ref_label?} · grids {panels:[[이름, 2차원 0~255]], nolabel?} · line {points:[[x,y]], xlabel, ylabel, step?} · scatter {points:[[x,y,0|1|2]], split?, legend} · flow {steps:[...]} · strip {values, pick} · boxes {boxes:[[이름,w,h]]} · table {rows, hi}. 그림 속 숫자도 실행해서 확인한 값만 쓴다.
5. 강사 코드·문장을 그대로 옮기지 않는다. 직접 다시 쓴 설명과 새 작은 예만 싣는다.
6. `data/days.json`에 새 수업일(day, date, areas)을 추가한다(이미 있으면 그대로).
7. 단어장: 그날 처음 나온 핵심 용어(보통 2~8개, 예: MAE·RMSE·R²)를 `site/data/words.json`에 추가한다. 형식 {g 묶음, w 단어, say '읽기 · 우리말', mean 초보자용 뜻 1~2문장, code?, out?, day 일차}. 이미 있는 단어(w)는 넣지 않는다. code가 있으면 실제 실행한 출력을 out에 그대로 쓰고 `python tools/words_check.py` → words ok를 확인한다. 줄바꿈은 LF.
8. 새 노트를 임시 파일로 쓰고 `state_tool.py merge-notes`로 병합(회고 필드 보존).

성공 기준: 숫자는 직접 실행해 확인, 공개 검사 통과, 노트에 강사 원문 블롭 없음.
