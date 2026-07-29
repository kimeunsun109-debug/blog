#!/usr/bin/env python3
"""네이버 SmartEditor용 일반 텍스트 초안을 임시저장합니다 (HTML 붙여넣기 없음).

사용:
  1) Chrome CDP(9222) + 네이버 로그인
  2) python3 scripts/draft_plain_to_naver.py drafts/오늘글.txt ...

환경: CDP_URL, BLOG_ID
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# reuse tmp_apply_draft helpers via env DRAFT_FILE
import subprocess


def main() -> int:
    files = [Path(a) for a in sys.argv[1:]]
    if not files:
        # default: today's drafts
        files = sorted((ROOT / "drafts").glob("*.txt"))
    if not files:
        print(json.dumps({"ok": False, "error": "no draft txt files"}, ensure_ascii=False))
        return 1

    failed = 0
    results = []
    for path in files:
        if not path.is_file():
            results.append({"file": str(path), "ok": False, "error": "missing"})
            failed += 1
            continue
        env = os.environ.copy()
        env.pop("DRAFT_HTML", None)
        env["DRAFT_FILE"] = str(path.resolve())
        print(f"[plain-draft] {path.name}")
        rc = subprocess.call([sys.executable, str(ROOT / "tmp_apply_draft.py")], env=env, cwd=str(ROOT))
        results.append({"file": str(path), "ok": rc == 0, "exit": rc})
        if rc != 0:
            failed += 1
    print(json.dumps({"ok": failed == 0, "results": results}, ensure_ascii=False))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
