@echo off
rem Removes the auto-start-at-logon task created by install-autostart.bat.
net session >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
schtasks /Delete /TN "DiscordVoiceFix" /F
echo.
echo Removed. DiscordVoiceFix will no longer start at logon.
pause
