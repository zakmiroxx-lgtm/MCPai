@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"
if not exist ".env" copy ".env.example" ".env" >nul
if not exist ".venv\Scripts\python.exe" (
  echo Installing dependencies...
  uv sync
)
if not exist ".venv\Scripts\agents.exe" (
  echo Agent CLI not found. Run uv sync and try again.
  pause
  exit /b 1
)
powershell -ExecutionPolicy Bypass -File "%ROOT%windows\Install-MCPaiBridge.ps1"
echo.
echo Open chrome://extensions manually in Chrome.
echo Enable Developer mode and choose Load unpacked for the extension folder.
echo Keep this window open while using MCPai.
echo.
.venv\Scripts\agents.exe serve .
echo.
echo Agent stopped. Press any key to close.
pause
