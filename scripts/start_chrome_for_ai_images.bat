@echo off
chcp 65001 >nul
set PROFILE=%LOCALAPPDATA%\ai-image-chrome-debug
set CHROME=%ProgramFiles%\Google\Chrome\Application\chrome.exe
if not exist "%CHROME%" set CHROME=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe

echo ========================================
echo  AI 이미지용 Chrome (포트 9223)
echo  프로필: %PROFILE%
echo ========================================
echo.
echo [안내] 최초 1회 Gemini / ChatGPT에 직접 로그인하세요.
echo       캡차·2단계 인증이 나오면 브라우저에서 완료하면 됩니다.
echo       이후에는 세션이 유지되어 자동 이미지 생성에 사용됩니다.
echo.

start "" "%CHROME%" --remote-debugging-port=9223 --user-data-dir="%PROFILE%" https://gemini.google.com/app
timeout /t 2 /nobreak >nul
start "" "%CHROME%" --remote-debugging-port=9223 --user-data-dir="%PROFILE%" https://chatgpt.com/
