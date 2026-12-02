#!/usr/bin/env python3
"""수업 저장소 변경 감지 — 읽기 전용. 저장소 주소는 --repo로만 받는다.

  python3 -I watch_course.py --repo URL --workdir W --last-sha SHA --class-days a,b,c --out W/course.json
- 저장소에 아무것도 쓰지 않는다(fetch만). 코드·워크플로도 실행하지 않는다.
- last-sha 이후 커밋과 바뀐 파일(이름 변경은 R)을 낸다.
- 커밋 날짜(KST)로 수업일을 묶고, class-days 목록을 이어서 일차를 매긴다.
- INSTRUCTOR_COMMITS.md 기록이 이력에 있으면 커밋 제목으로 실제 수업 일시를 찾는다.
status: repo_unreachable | no_change | changed | first_scan
결과 JSON은 작업 폴더에만 둔다(공개 금지).
"""
import argparse, json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
ROW = re.compile(r"^\| (\d{4}-\d{2}-\d{2}) \d{2}:\d{2} \| (.+?) \| ")


def git(repo, *a, check=True):
    p = subprocess.run(["git", "-c", "core.quotePath=false", *a], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                       env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    if check and p.returncode != 0:
        raise RuntimeError(p.stderr.strip())
    return p.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--last-sha", default="")
    ap.add_argument("--class-days", default="")
    ap.add_argument("--trust-after", default="2026-12-02T13:02:00+09:00",
                    help="이 시각 이후 커밋은 커밋 날짜를 수업일로 믿는다(저장소 재구성 시각)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {"checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "repo": a.repo}

    def finish(status, code=0, **kw):
        res.update(status=status, **kw)
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(json.dumps({"status": status, "head": res.get("head"), "commits": len(res.get("commits", []))}, ensure_ascii=False))
        sys.exit(code)

    repo = os.path.join(a.workdir, "course.git")
    if not os.path.isdir(repo):
        p = subprocess.run(["git", "clone", "-q", "--bare", a.repo, repo], capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        if p.returncode != 0:
            finish("repo_unreachable", 2, detail=p.stderr.strip()[:300])
    else:
        try:
            git(repo, "fetch", "-q", "origin", "+refs/heads/*:refs/heads/*")
        except RuntimeError as e:
            finish("repo_unreachable", 2, detail=str(e)[:300])
    head = git(repo, "rev-parse", "HEAD")
    res.update(head=head, head_time=git(repo, "log", "-1", "--format=%cI", "HEAD"))

    # 강사 커밋 기록(오래된 순). 다시 만든 커밋과 제목을 순서대로 맞춰 실제 수업일을 찾는다(중복 제목 대응).
    record = []
    rec = git(repo, "log", "--format=%H", "--all", "--", "INSTRUCTOR_COMMITS.md", check=False).splitlines()
    for sha in rec[-1:]:
        for line in git(repo, "show", f"{sha}:INSTRUCTOR_COMMITS.md", check=False).splitlines():
            m = ROW.match(line)
            if m:
                record.append((m.group(2).strip(), m.group(1)))
    record.reverse()
    res["record_days"] = sorted({d for _, d in record})

    if a.last_sha == head:
        finish("no_change", commits=[], changes=[])
    # 전체 이력을 순서대로 맞춘 뒤 이번 범위만 낸다
    pos, matched = 0, {}
    for line in git(repo, "log", "--reverse", "--format=%H|%s", "HEAD").splitlines():
        sha, title = line.split("|", 1)
        for j in range(pos, len(record)):
            if record[j][0] == title.strip():
                matched[sha] = record[j][1]; pos = j + 1
                break
    rng = f"{a.last_sha}..{head}" if a.last_sha else head
    commits = []
    for line in git(repo, "log", "--reverse", "--format=%H|%aI|%s", rng).splitlines():
        sha, when, title = line.split("|", 2)
        kst = datetime.fromisoformat(when).astimezone(KST)
        if sha in matched:
            cd = matched[sha]
        elif a.trust_after and kst >= datetime.fromisoformat(a.trust_after):
            cd = kst.strftime("%Y-%m-%d")   # 재구성 이후 새로 올라온 커밋
        else:
            cd = None                        # 일괄 가져오기·정리 커밋 → 기존 자료
        files = [l for l in git(repo, "show", "--name-status", "-M", "--format=", sha).splitlines() if l]
        commits.append({"sha": sha, "title": title, "class_date": cd, "files": files})
    days = sorted(set([d for d in a.class_days.split(",") if d] or res["record_days"]) |
                  {c["class_date"] for c in commits if c["class_date"]})
    for c in commits:
        c["day"] = days.index(c["class_date"]) + 1 if c["class_date"] else None
    old = a.last_sha or git(repo, "hash-object", "-t", "tree", "/dev/null")
    changes = []
    for l in git(repo, "diff", "--name-status", "-M", old, head).splitlines():
        p = l.split("\t")
        changes.append({"status": p[0][0], "path": p[-1], **({"from": p[1]} if p[0][0] == "R" else {})})
    finish("changed" if a.last_sha else "first_scan", commits=commits, changes=changes, class_days=days)


if __name__ == "__main__":
    main()
