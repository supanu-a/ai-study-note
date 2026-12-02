#!/usr/bin/env bash
# 시나리오 테스트: 최초 실행, 변경 없는 재실행, 파일 이름 변경, 읽기 전용, 저장소 접근 실패, 뉴스 출처 장애/빈 상태, 중복 발행 방지, 개인 회고 보존, 공개 빌드 검사.
set -u
export PYTHONUTF8=1  # Windows(cp949)에서도 한글 JSON을 UTF-8로 읽게 한다
HERE="$(cd "$(dirname "$0")/.." && pwd)"
S="$HERE/scripts"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
PASS=0; FAIL=0
ok(){ echo "PASS $1"; PASS=$((PASS+1)); }
ng(){ echo "FAIL $1"; FAIL=$((FAIL+1)); }
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
status(){ python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["status"])' "$1"; }
field(){ python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get(sys.argv[2]))' "$1" "$2"; }

# 수업 저장소(읽기 전용 감지)
git init -q -b main "$T/c-w"; : > "$T/c-w/.sync-initializing"; git -C "$T/c-w" add -A; git -C "$T/c-w" commit -qm "Initialize private course archive"
printf '| 날짜 | 제목 | 링크 |\n| 2026-11-30 15:50 | 동전 통계 처리 | x |\n| 2026-12-01 09:49 | 머신러닝의 특징 | x |\n' > "$T/c-w/INSTRUCTOR_COMMITS.md"
git -C "$T/c-w" add -A; git -C "$T/c-w" commit -qm "강사 수업 커밋 기록 정리"; git -C "$T/c-w" rm -q INSTRUCTOR_COMMITS.md; git -C "$T/c-w" commit -qm "기록 정리"
mkdir -p "$T/c-w/06_ML"; echo 'print(1)' > "$T/c-w/06_ML/01_ml.py"; git -C "$T/c-w" add -A; git -C "$T/c-w" commit -qm "머신러닝의 특징"
git clone -q --bare "$T/c-w" "$T/course.git"; mkdir -p "$T/w"
W(){ python3 -I "$S/watch_course.py" --repo "file://$T/course.git" --workdir "$T/w" --last-sha "${1:-}" --out "$T/c.json" >/dev/null 2>&1; }
before=$(git -C "$T/course.git" rev-parse main)
W; python3 -c 'import json,sys;r=json.load(open(sys.argv[1]));c=[x for x in r["commits"] if x["title"]=="머신러닝의 특징"][0];assert r["status"]=="first_scan" and c["class_date"]=="2026-12-01" and c["day"]==2,c' "$T/c.json" \
  && ok "최초 실행: 기록으로 실제 수업일·일차 복원" || ng "최초 실행"
HEAD=$(field "$T/c.json" head)
W "$HEAD"; [ "$(status "$T/c.json")" = no_change ] && ok "변경 없는 재실행" || ng "변경 없는 재실행"
git -C "$T/c-w" mv 06_ML/01_ml.py 06_ML/01_first.py; git -C "$T/c-w" commit -qm "이름 변경"; git -C "$T/c-w" push -q "$T/course.git" main
before=$(git -C "$T/course.git" for-each-ref); W "$HEAD"; python3 -c 'import json,sys;r=json.load(open(sys.argv[1]));assert r["status"]=="changed" and any(x["status"]=="R" for x in r["changes"]),r["changes"]' "$T/c.json" && ok "파일 이름 변경 감지(R)" || ng "이름 변경"
[ "$(git -C "$T/course.git" for-each-ref)" = "$before" ] && ok "감지기는 저장소에 쓰지 않음" || ng "읽기 전용"
python3 -I "$S/watch_course.py" --repo "file://$T/nope.git" --workdir "$T/w2" --out "$T/c.json" >/dev/null 2>&1; rc=$?
[ "$(status "$T/c.json")" = repo_unreachable ] && [ $rc -ne 0 ] && ok "저장소 접근 실패 구분(변경 없음 아님)" || ng "접근 실패"

# 8. 뉴스: 실패 -> 재시도로 교체, 성공은 중복 발행 안 함, ok인데 빈 항목 거부
D="$T/daily.json"; echo '{"editions":[]}' > "$D"
echo '{"date":"2026-12-01","status":"failed","items":[],"error":"timeout"}' > "$T/e1.json"
echo '{"date":"2026-12-01","status":"ok","items":[{"id":"a","title":"x","source":{"url":"https://example.gov/1"}}]}' > "$T/e2.json"
echo '{"date":"2026-12-01","status":"ok","items":[]}' > "$T/e3.json"
r1=$(python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/e1.json")
r2=$(python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/e2.json")
r3=$(python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/e2.json")
python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/e3.json" >/dev/null 2>&1; r4=$?
[ "$r1" = added ] && [ "$r2" = replaced_failed ] && [ "$r3" = kept_existing ] && [ $r4 -ne 0 ] && ok "뉴스 장애·중복 방지·빈 ok 거부" || ng "뉴스 ($r1 $r2 $r3 $r4)"
echo '{"date":"2026-12-02","status":"empty","items":[],"note":"확인된 소식 없음"}' > "$T/e4.json"
[ "$(python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/e4.json")" = added ] && ok "확인된 소식 없음(빈 상태)" || ng "빈 상태"

# 8b. 세 면(정부·LLM·한국) 형식
echo '{"date":"2026-12-03","status":"ok","faces":{"gov":{"items":[]},"llm":{"items":[{"id":"x","company":"A","title":"t","date":"2026-12-03"}]},"kr":{"items":[]}}}' > "$T/f1.json"
echo '{"date":"2026-12-03","status":"ok","faces":{"gov":{"items":[]},"llm":{"items":[{"id":"x","company":"A","title":"t","date":"2026-12-03","url":"https://a.example/1"}]},"kr":{"items":[{"id":"k","company":"B","title":"t","date":"2026-12-02","url":"https://b.example/2"}]}}}' > "$T/f2.json"
python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/f1.json" >/dev/null 2>&1; r5=$?
r6=$(python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/f2.json")
[ $r5 -ne 0 ] && [ "$r6" = added ] && ok "세 면 형식: 원문 없는 항목 거부, 정상 항목 추가" || ng "세 면 ($r5 $r6)"

# 8c. 4면(해외 규제)과 매체 보도 링크
echo '{"date":"2026-12-04","status":"ok","faces":{"intl":{"items":[{"id":"i","region":"EU","title":"t","date":"2026-12-04","url":"https://e.example/1","why":"w","korea_impact":"k","press":[["Reuters","http://r.example/1","2026-12-04"]]}]}}}' > "$T/g1.json"
echo '{"date":"2026-12-04","status":"ok","faces":{"intl":{"items":[{"id":"i","region":"EU","title":"t","date":"2026-12-04","url":"https://e.example/1","why":"w","korea_impact":"k","press":[["Reuters","https://r.example/1","2026-12-04"]]}]}}}' > "$T/g2.json"
python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/g1.json" >/dev/null 2>&1; r7=$?
r8=$(python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/g2.json")
[ $r7 -ne 0 ] && [ "$r8" = added ] && ok "4면 형식: http 보도 링크 거부, 정상 항목 추가" || ng "4면 ($r7 $r8)"
echo '{"date":"2026-12-07","status":"ok","faces":{"intl":{"items":[{"id":"j","region":"EU","title":"t","date":"2026-12-07","url":"https://e.example/2"}]}}}' > "$T/g3.json"
python3 -I "$S/state_tool.py" merge-daily --daily "$D" --edition "$T/g3.json" >/dev/null 2>&1; r9=$?
[ $r9 -ne 0 ] && ok "4면: 한국 영향·중요성 없는 항목 거부" || ng "4면 해설 누락 허용"

# 9. 마감판 날짜 계산
p=$(python3 -I "$S/state_tool.py" plan --state "$T/s.json" --daily "$D" --now 2026-12-02T02:00:00+00:00)
python3 -c 'import json,sys;p=json.loads(sys.argv[1]);assert p["edition_date"]=="2026-12-01" and p["news_needed"] is False' "$p" && ok "11시 실행은 12-01 마감판·이미 있으면 건너뜀" || ng "plan $p"
p=$(python3 -I "$S/state_tool.py" plan --state "$T/s.json" --daily "$D" --now 2026-12-02T11:00:00+00:00)
python3 -c 'import json,sys;p=json.loads(sys.argv[1]);assert p["edition_date"]=="2026-12-02" and p["news_needed"] is False' "$p" && ok "20시 실행 마감판" || ng "plan2 $p"

# 10. 개인 회고 보존
N="$T/notes.json"; echo '{"notes":[{"id":"n1","date":"2026-12-02","title":"old","retro":"내가 쓴 회고"}]}' > "$N"
echo '{"notes":[{"id":"n1","date":"2026-12-02","title":"new"}]}' > "$T/nn.json"
python3 -I "$S/state_tool.py" merge-notes --notes "$N" --new "$T/nn.json" >/dev/null
python3 -c 'import json,sys;n=json.load(open(sys.argv[1]))["notes"][0];assert n["retro"]=="내가 쓴 회고" and n["title"]=="new"' "$N" && ok "개인 회고 보존" || ng "회고 보존"

# 11. 동시 실행 상태 병합
echo '{"news":{"last_attempt_at":"2026-12-02T11:00:01","last_success_at":"2026-12-02T11:00:01","last_status":"ok"},"runs":[{"run_id":"b"}]}' > "$T/s1.json"
echo '{"news":{"last_attempt_at":"2026-12-02T11:00:05","last_status":"failed","last_success_at":"2026-12-01T11:00:00"},"runs":[{"run_id":"a"}]}' > "$T/s2.json"
python3 -I "$S/state_tool.py" merge-state --state "$T/s1.json" --other "$T/s2.json" >/dev/null
python3 -c 'import json,sys;s=json.load(open(sys.argv[1]));assert s["news"]["last_success_at"]=="2026-12-02T11:00:01" and "runs" not in s' "$T/s1.json" && ok "동시 실행 상태 병합" || ng "상태 병합"

# 12. 공개 빌드 검사
mkdir -p "$T/site/data"; echo '<!DOCTYPE html>' > "$T/site/index.html"; echo '{}' > "$T/site/data/notes.json"
python3 -I "$S/check_public.py" --site "$T/site" --mirror "$T/course.git" --rev main >/dev/null && ok "공개 빌드 통과" || ng "공개 빌드"
git -C "$T/course.git" show main:06_ML/01_first.py > "$T/site/data/leak.json"
python3 -I "$S/check_public.py" --site "$T/site" --mirror "$T/course.git" --rev main >/dev/null 2>&1 && ng "강사 원본 혼입 탐지" || ok "강사 원본 혼입 탐지"
echo "secret-owner-x" > "$T/site/data/notes.json"; rm -f "$T/site/data/leak.json"
PRIVATE_TERMS="secret-owner-x" python3 -I "$S/check_public.py" --site "$T/site" >/dev/null 2>&1 && ng "비공개 단어 차단" || ok "비공개 단어 차단"
if [ -n "${SITE_DIR:-}" ]; then python3 -I "$S/check_public.py" --site "$SITE_DIR" >/dev/null && ok "실제 사이트 공개 검사" || ng "실제 사이트 공개 검사"; fi

echo "결과: PASS $PASS / FAIL $FAIL"; [ $FAIL -eq 0 ]
