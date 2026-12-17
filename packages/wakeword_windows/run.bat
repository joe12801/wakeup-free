@echo off
chcp 65001 >nul
where py >nul 2>nul
if not errorlevel 1 (
  py "%~dp0wakeword_win.py" %*
  exit /b %errorlevel%
)
python "%~dp0wakeword_win.py" %*
