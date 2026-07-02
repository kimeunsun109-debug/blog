# AGENTS.md

## Cursor Cloud specific instructions

This repo is a set of standalone Python + Playwright scripts (`tmp_*.py`) that automate
the Naver Blog admin pages by attaching to an **already-running Chrome over CDP**
(`http://127.0.0.1:9222`). There is no local backend/frontend, no database, and no
lint/test suite configured.

### Environment
- Python 3.12 with a virtualenv at `.venv` (the update script creates it and installs deps).
  Activate with `. .venv/bin/activate` before running anything.
- Playwright's Chromium browser is installed via `playwright install --with-deps chromium`
  (handled by the update script).

### Running the scripts (requires a running Chrome on port 9222)
Every script hardcodes `CDP = "http://127.0.0.1:9222"` and expects Chrome to already be
open. In this cloud VM there is no GUI Chrome, so launch the Playwright Chromium headless
with remote debugging first:

```bash
/home/ubuntu/.cache/ms-playwright/chromium-*/chrome-linux64/chrome \
  --headless=new --no-sandbox --remote-debugging-port=9222 \
  --user-data-dir=/tmp/chrome-cdp-profile about:blank &
# verify: curl -s http://127.0.0.1:9222/json/version
python tmp_probe_admin.py
```

### Non-obvious caveats
- **Full end-to-end automation of the real Naver pages requires an authenticated Naver
  login** in the attached Chrome profile. Without a logged-in Naver session the probe
  scripts will land on a login page and the `apply` script's target iframe
  (`AdminUserBasic.naver`) will not be found. There is no way to supply this without
  Naver credentials.
- The scripts are Windows-oriented in the README (Chrome path, `c:\Users\...`), but the
  Python/Playwright code is cross-platform; only the Chrome launch command differs.
- Before running against your own blog, edit the `blogId` / `URL` / `NEW_*` values at the
  top of each script.
