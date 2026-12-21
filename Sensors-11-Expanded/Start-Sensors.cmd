@echo off
setlocal
cd /d "%~dp0"
echo Running coursework 11. Please wait...
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
  "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" -B sensor_stream.py --output results_new
) else (
  python -B sensor_stream.py --output results_new
)
if errorlevel 1 (
  echo Error. Check that Python 3.10 or newer is installed.
) else (
  echo Done. Open results_new. Original report data are in results.
)
if /I not "%~1"=="--no-pause" pause
