@echo off
rem Self-elevating launcher for the Discord voice DPI-bypass.
rem Double-click it; it asks for admin (WinDivert needs it), then runs.
cd /d "%~dp0"
net session >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
where py >nul 2>&1 && ( py voicefix.py ) || ( python voicefix.py )
pause
