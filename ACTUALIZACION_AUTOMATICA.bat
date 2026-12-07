@echo off
cd /d C:\AlertaEdu

"C:\AlertaEdu\.venv\Scripts\python.exe" "C:\AlertaEdu\actualizar_datos.py" --excel "C:\AlertaEdu\fuente_actualizaciones\estudiantes_actualizados.csv"

exit /b %errorlevel%