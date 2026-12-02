#!/usr/bin/env python3
"""사이트 데이터의 중복 방지·체크포인트·병합 (결정적 작업).

  plan          --state S --daily D [--source-sha X] [--now ISO]
  merge-daily   --daily D --edition E.json
  merge-notes   --notes N --new NEW.json
  checkpoint    --state S --stage news|lesson --status ST [--source-sha X] [--source-time T] [--detail ..]
  record-deploy --state S --at ISO --version V [--source-time T]
  add-post      --posts P --date YYYY-MM-DD --title .. --summary .. --link URL
  merge-state   --state S --other S2      (동시 실행 대비: 두 상태를 손실 없이 합침)
모든 병합은 멱등이다. 같은 입력을 두 번 넣어도 결과가 같다.
"""
import argparse, json, sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def edition_date(now):
    """한국 시간 20:00 마감판 날짜: now 이전의 가장 최근 20:00 KST."""
    k = now.astimezone(KST)
    cut = k.replace(hour=20, minute=0, second=0, microsecond=0)
    if k < cut:
        cut -= timedelta(days=1)
    return cut.strftime("%Y-%m-%d"), (cut - timedelta(days=1)).isoformat(), cut.isoformat()


def cmd_plan(a):
    st = load(a.state, {})
    daily = load(a.daily, {"editions": []})
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    d, start, end = edition_date(now)
    done = any(e["date"] == d and e.get("status") in ("ok", "empty") for e in daily["editions"])
    lesson = st.get("lesson", {})
    lesson_needed = bool(a.source_sha) and a.source_sha != lesson.get("last_source_sha")
    print(json.dumps({"edition_date": d, "window_start": start, "window_end": end,
                      "news_needed": not done, "lesson_needed": lesson_needed,
                      "source_sha": a.source_sha or None}, ensure_ascii=False))


def cmd_merge_daily(a):
    daily = load(a.daily, {"editions": []})
    new = load(a.edition, None)
    if not new or "date" not in new:
        sys.exit("edition 파일이 비어 있음")
    if new.get("status") not in ("ok", "empty", "failed"):
        sys.exit("status는 ok|empty|failed")
    if "faces" not in new:                       # 옛 형식(items) → 1면으로
        new["faces"] = {"gov": {"items": new.pop("items", [])}}
    CAP = {"gov": 3, "llm": 6, "kr": 5, "intl": 4}
    total = 0
    for face, f in new["faces"].items():
        if face not in CAP:
            sys.exit(f"알 수 없는 면: {face} (gov|llm|kr|intl)")
        seen = {}
        for it in f.get("items", []):
            for s_ in [it.get("gov"), it.get("corp"), it.get("background"), it]:
                if s_ and s_.get("url") and not s_["url"].startswith("https://"):
                    sys.exit(f"원문 링크는 https만 허용: {s_['url']}")
            for p in (it.get("press") or []) + (it.get("links") or []):   # 매체 보도·관련 원문 [이름, url(, 날짜)]
                if len(p) < 2 or not str(p[1]).startswith("https://"):
                    sys.exit(f"보도·관련 링크는 [이름, https 주소] 형식만 허용: {it.get('id')}")
            if face != "gov" and not (it.get("url") and it.get("date")):
                sys.exit(f"{face} 항목에는 발표일(date)과 공식 원문(url)이 필요: {it.get('id')}")
            if face == "intl" and not (it.get("why") and it.get("korea_impact")):
                sys.exit(f"intl 항목에는 왜 중요한가(why)와 한국 영향(korea_impact)이 필요: {it.get('id')}")
            key = (it.get("gov") or {}).get("url") or it.get("url") or it["id"]
            seen.setdefault(key, it)
        f["items"] = list(seen.values())[:CAP[face]]
        total += len(f["items"])
    if new["status"] == "ok" and total == 0:
        sys.exit("ok인데 항목이 없음: empty로 표시하라")
    eds = daily["editions"]
    old = next((e for e in eds if e["date"] == new["date"]), None)
    if old is None:
        eds.append(new)
        res = "added"
    elif old.get("status") == "failed" and new["status"] != "failed":
        eds[eds.index(old)] = new
        res = "replaced_failed"
    elif old.get("status") == "failed" and new["status"] == "failed":
        old["attempts"] = old.get("attempts", 1) + 1
        old["collected_at"] = new.get("collected_at")
        res = "failed_again"
    else:
        res = "kept_existing"  # 중복 발행 방지
    eds.sort(key=lambda e: e["date"], reverse=True)
    save(a.daily, daily)
    print(res)


PRESERVE = ("retro", "my_results", "tried")


def cmd_merge_notes(a):
    notes = load(a.notes, {"notes": []})
    new = load(a.new, {"notes": []})
    by = {n["id"]: n for n in notes["notes"]}
    out = []
    for n in new["notes"]:
        old = by.get(n["id"])
        if old:
            for k in PRESERVE:
                if k in old:
                    n[k] = old[k]
        by[n["id"]] = n
        out.append(n["id"])
    notes["notes"] = sorted(by.values(), key=lambda n: (n["date"], n["id"]), reverse=True)
    save(a.notes, notes)
    print(json.dumps({"upserted": out}, ensure_ascii=False))


def cmd_checkpoint(a):
    st = load(a.state, {})
    s = st.setdefault(a.stage, {})
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    s["last_attempt_at"] = now
    s["last_status"] = a.status
    ok = a.status in ("ok", "empty", "no_change", "first_copy", "initialized", "updated",
                      "merged_with_user_changes", "note_written", "first_read", "first_scan")
    if ok:
        s["last_success_at"] = now
        if a.stage == "lesson" and a.source_sha:
            s["last_source_sha"] = a.source_sha
            if a.source_time:
                s["last_source_time"] = a.source_time
    save(a.state, st)
    print(json.dumps(s, ensure_ascii=False))


def cmd_record_deploy(a):
    st = load(a.state, {})
    d = st.setdefault("deploy", {})
    d["last_success_at"] = a.at
    d["version"] = a.version
    save(a.state, st)
    print("ok")


def cmd_add_post(a):
    posts = load(a.posts, {"posts": []})
    if any(p["date"] == a.date for p in posts["posts"]):
        print("kept_existing")
        return
    posts["posts"].insert(0, {"date": a.date, "title": a.title, "summary": a.summary, "link": a.link})
    save(a.posts, posts)
    print("added")


def cmd_merge_state(a):
    st, other = load(a.state, {}), load(a.other, {})
    for stage in ("news", "lesson", "deploy"):
        x, y = st.get(stage, {}), other.get(stage, {})
        newer_try = x if x.get("last_attempt_at", "") >= y.get("last_attempt_at", "") else y
        newer_ok = x if x.get("last_success_at", "") >= y.get("last_success_at", "") else y
        merged = dict(newer_try)
        for k in ("last_success_at", "last_source_sha", "last_source_time", "version"):
            if k in newer_ok:
                merged[k] = newer_ok[k]
        if merged:
            st[stage] = merged
    st.pop("runs", None)
    for k, v in other.items():
        if k not in ("runs", "site_url"):
            st.setdefault(k, v)
    save(a.state, st)
    print("merged")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--state", required=True); p.add_argument("--daily", required=True)
    p.add_argument("--source-sha", default=""); p.add_argument("--now", default="")
    p = sub.add_parser("merge-daily"); p.add_argument("--daily", required=True); p.add_argument("--edition", required=True)
    p = sub.add_parser("merge-notes"); p.add_argument("--notes", required=True); p.add_argument("--new", required=True)
    p = sub.add_parser("checkpoint"); p.add_argument("--state", required=True); p.add_argument("--stage", required=True, choices=["news", "lesson"])
    p.add_argument("--status", required=True); p.add_argument("--source-sha", default=""); p.add_argument("--source-time", default=""); p.add_argument("--detail", default="")
    p = sub.add_parser("record-deploy"); p.add_argument("--state", required=True); p.add_argument("--at", required=True); p.add_argument("--version", required=True)
    p = sub.add_parser("add-post"); p.add_argument("--posts", required=True); p.add_argument("--date", required=True)
    p.add_argument("--title", required=True); p.add_argument("--summary", required=True); p.add_argument("--link", required=True)
    p = sub.add_parser("merge-state"); p.add_argument("--state", required=True); p.add_argument("--other", required=True)
    a = ap.parse_args()
    {"plan": cmd_plan, "merge-daily": cmd_merge_daily, "merge-notes": cmd_merge_notes, "checkpoint": cmd_checkpoint,
     "record-deploy": cmd_record_deploy, "add-post": cmd_add_post, "merge-state": cmd_merge_state}[a.cmd](a)


if __name__ == "__main__":
    main()
