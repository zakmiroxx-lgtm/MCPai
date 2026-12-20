@echo off
setlocal
set "ROOT=%~dp0.."
set "PYTHON=%ROOT%\.venv\Scripts\python.exe"
set "LOGDIR=%LOCALAPPDATA%\MCPai"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"
if not exist "%PYTHON%" (
  echo Run uv sync in the MCPai repository first. >> "%LOGDIR%\bridge-error.log"
  exit /b 1
)
pushd "%ROOT%"
"%PYTHON%" -m bridge.host 2>>"%LOGDIR%\bridge-error.log"
set "EXITCODE=%ERRORLEVEL%"
popd
exit /b %EXITCODE%
