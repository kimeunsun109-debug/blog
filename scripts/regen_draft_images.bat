@echo off
chcp 65001 >nul
cd /d "%~dp0\.."
echo === SuN 임시저장 글 이미지 재생성 (Gemini/ChatGPT) ===
echo 1) 먼저 scripts\start_chrome_for_ai_images.bat 실행
echo 2) 브라우저에서 Gemini 또는 ChatGPT 로그인
echo 3) 이 창에서 재생성 시작
echo.
set BLOG_IMAGE_PROVIDER=web
set BLOG_IMAGE_WEB_PROVIDER=auto
python scripts\blog_regen_draft_images.py %*
echo.
pause
