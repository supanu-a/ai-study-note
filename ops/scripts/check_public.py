#!/usr/bin/env python3
"""공개 빌드 검사: 강사 원본·diff·첨부가 사이트에 섞이지 않았는지 확인.

  python3 -I check_public.py --site SITE_DIR [--mirror BARE_REPO --rev REF]
검사
1) 허용 목록 밖 파일 금지(index.html, lab.html, knn.html, quartile.html, regression.html, linreg.html, metrics.html, logistic.html, bce.html, sims/*.html, sitemap.xml, robots.txt, google<16진수>.html, data/*.json, ops/**).
2) 사이트 텍스트에 diff 흔적(diff --git, @@ -, +++ b/) 금지.
3) 환경변수 PRIVATE_TERMS(쉼표 구분)에 든 단어가 공개 파일에 있으면 실패 — 단어 목록은 공개 파일에 두지 않는다. 사이트 자기 주소(https://supanu-a.github.io/ai-study-note/)는 예외로 본다(canonical·og:url·sitemap·robots에 어쩔 수 없이 들어간다).
4) --mirror가 있으면 원본 트리의 모든 blob 해시/경로와 비교해 동일 파일이 있으면 실패.
"""
import argparse, hashlib, os, re, subprocess, sys

ALLOWED = re.compile(r"^(index\.html|lab\.html|knn\.html|quartile\.html|regression\.html|linreg\.html|metrics\.html|logistic\.html|bce\.html|sims/[a-z0-9-]+\.html|sitemap\.xml|robots\.txt|google[0-9a-f]+\.html|data/[a-z0-9_-]+\.json|ops/[A-Za-z0-9_./-]+)$")
DIFF_MARK = re.compile(r"^(diff --git |@@ -\d|\+\+\+ b/)", re.M)
SITE_SELF_URL = re.compile(r"https?://supanu-a\.github\.io/ai-study-note/", re.I)


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    ap.add_argument("--mirror")
    ap.add_argument("--rev")
    a = ap.parse_args()
    errors, files = [], {}
    for root, _, names in os.walk(a.site):
        for n in names:
            full = os.path.join(root, n)
            rel = os.path.relpath(full, a.site).replace(os.sep, "/")
            data = open(full, "rb").read()
            files[rel] = data
            if not ALLOWED.match(rel):
                errors.append(f"허용되지 않은 파일: {rel}")
            if DIFF_MARK.search(data.decode("utf-8", "ignore")):
                errors.append(f"diff 흔적: {rel}")
    terms = [t.strip().lower() for t in os.environ.get("PRIVATE_TERMS", "").split(",") if t.strip()]
    for rel, data in files.items():
        low = data.decode("utf-8", "ignore").lower()
        low = SITE_SELF_URL.sub("", low)
        for t in terms:
            if t in low:
                errors.append(f"비공개 단어 포함: {rel} (목록 {terms.index(t) + 1}번)")
    if a.mirror and a.rev:
        out = subprocess.run(["git", "ls-tree", "-r", a.rev], cwd=a.mirror, capture_output=True, text=True, encoding="utf-8", check=True).stdout
        src_blobs, src_paths = set(), set()
        for line in out.splitlines():
            meta, path = line.split("\t", 1)
            src_blobs.add(meta.split()[2]); src_paths.add(path)
        for rel, data in files.items():
            if blob_sha(data) in src_blobs and len(data) > 0:
                errors.append(f"강사 원본과 동일한 파일: {rel}")
            if rel in src_paths:
                errors.append(f"강사 원본과 같은 경로: {rel}")
    if errors:
        print("\n".join(errors)); sys.exit(1)
    print(f"public check ok ({len(files)} files)")


if __name__ == "__main__":
    main()
