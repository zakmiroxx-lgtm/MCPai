@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"
if not exist ".venv\Scripts\python.exe" (
  echo Installing dependencies...
  uv sync
)
powershell -ExecutionPolicy Bypass -File "%ROOT%windows\Install-MCPaiBridge.ps1"
start "" "chrome://extensions"
echo.
echo Load the extension folder as unpacked, then keep this window open.
.venv\Scripts\agents.exe serve .
