@echo off
chcp 65001 > nul
cd /d C:\AlertaEdu

set PYTHONIOENCODING=utf-8

"C:\AlertaEdu\.venv\Scripts\python.exe" "C:\AlertaEdu\actualizar_datos.py" --excel "C:\AlertaEdu\fuente_actualizaciones\estudiantes_corregidos.csv"

exit /b %errorlevel%