# Blog — 네이버 블로그 자동화

네이버 블로그 관리자 페이지를 Playwright(CDP)로 탐색·수정하는 스크립트 모음입니다.

## 사전 준비

1. Chrome을 원격 디버깅 모드로 실행합니다.

```bash
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

2. 네이버 블로그 관리자에 로그인한 상태의 탭을 열어 둡니다.

3. Python 의존성을 설치합니다.

```bash
cd c:\Users\user\blog
pip install -r requirements.txt
playwright install chromium
```

## 스크립트

| 파일 | 용도 |
|------|------|
| `tmp_probe_admin.py` | 블로그 메인·관리 링크·iframe 구조 탐색 |
| `tmp_probe_basicinfo.py` | 기본 정보(프로필) 관리 페이지 탐색 |
| `tmp_apply_basicinfo.py` | 블로그명·별명·소개글 일괄 수정 |
| `tmp_probe_category.py` | 카테고리 관리 페이지 탐색 |
| `tmp_probe_skin.py` | 스킨 목록 페이지 탐색 |
| `tmp_probe_remocon.py` | 리모컨(위젯) 설정 페이지 탐색 |

모든 스크립트는 `CDP = "http://127.0.0.1:9222"`로 이미 열린 Chrome에 연결합니다.

## 실행 예시

```bash
python tmp_probe_admin.py
python tmp_apply_basicinfo.py
```

## 설정 변경

각 스크립트 상단의 `blogId`, `URL`, `NEW_NAME` 등 값을 본인 블로그에 맞게 수정한 뒤 실행하세요.

## 주의

- 네이버 이용약관·로봇 정책을 준수하세요.
- 자동화 스크립트는 개인 운영용이며, 계정 정보는 저장소에 커밋하지 마세요.
