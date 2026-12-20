@echo off
setlocal
set "ROOT=%~dp0.."
uv run --project "%ROOT%" --env-file "%ROOT%\.env" python -m bridge.host
