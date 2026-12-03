@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python --version >nul 2>nul
  if not errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3 -m venv .venv
  )
)
if not exist ".venv\Scripts\python.exe" (
  echo No se encontro Python. Instala Python 3.12 o posterior y vuelve a intentar.
  pause
  exit /b 1
)
echo Instalando o verificando dependencias...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo No se pudieron instalar las dependencias.
  pause
  exit /b 1
)
echo.
echo Verificando acceso a Supabase...
".venv\Scripts\python.exe" VERIFICAR_CONEXION.py
if errorlevel 1 (
  echo Primero ejecuta CONFIGURAR_WINDOWS.bat.
  pause
  exit /b 1
)
echo AlertaEdu en http://127.0.0.1:8000
".venv\Scripts\python.exe" -m uvicorn app.main:app --reload
pause
