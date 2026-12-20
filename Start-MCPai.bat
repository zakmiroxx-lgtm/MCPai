@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"
set "UV="
for /f "delims=" %%I in ('where uv 2^>nul') do set "UV=%%I"
if not defined UV if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV=%USERPROFILE%\.local\bin\uv.exe"
if not defined UV if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "UV=%USERPROFILE%\.cargo\bin\uv.exe"
if not defined UV (
  echo Installing uv...
  powershell -ExecutionPolicy Bypass -c "irm https://astral.sh/uv/install.ps1 | iex"
  if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV=%USERPROFILE%\.local\bin\uv.exe"
  if not defined UV if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "UV=%USERPROFILE%\.cargo\bin\uv.exe"
)
if not defined UV (
  echo uv installation failed. Install it from https://docs.astral.sh/uv/getting-started/installation/
  pause
  exit /b 1
)
if not exist ".env" copy ".env.example" ".env" >nul
if not exist ".venv\Scripts\python.exe" (
  echo Installing dependencies...
  "%UV%" sync
  if errorlevel 1 (
    echo uv sync failed.
    pause
    exit /b 1
  )
)
if not exist ".venv\Scripts\agents.exe" (
  echo Agent CLI not found. Run uv sync and try again.
  pause
  exit /b 1
)
findstr /r /c:"^MISTRAL_API_KEY=." ".env" >nul
if errorlevel 1 (
  echo MISTRAL_API_KEY is not set in .env. Open .env and paste your key, then run this batch again.
  pause
  exit /b 1
)
powershell -ExecutionPolicy Bypass -File "%ROOT%windows\Install-MCPaiBridge.ps1"
if errorlevel 1 (
  echo Native host registration failed.
  pause
  exit /b 1
)
echo.
echo Open chrome://extensions manually in Chrome.
echo Enable Developer mode and choose Load unpacked for the extension folder.
echo Keep this window open while using MCPai.
echo.
"%UV%" run --env-file .env agents serve .
echo.
echo Agent stopped. Press any key to close.
pause
