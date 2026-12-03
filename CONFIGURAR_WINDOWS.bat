@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0CONFIGURAR_LOCAL.ps1"
if errorlevel 1 (
  echo No se completo la configuracion. Revisa el error anterior.
  pause
  exit /b 1
)
pause
