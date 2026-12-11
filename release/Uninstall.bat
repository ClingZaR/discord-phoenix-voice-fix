@echo off
rem Discord Voice Fix - remove it completely.
cd /d "%~dp0"
net session >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo Stopping and removing background task ...
schtasks /End    /TN "DiscordVoiceFix" >nul 2>&1
schtasks /Delete /TN "DiscordVoiceFix" /F >nul 2>&1
taskkill /F /IM DiscordVoiceFix.exe >nul 2>&1

echo Removing files ...
rmdir /s /q "%LOCALAPPDATA%\DiscordVoiceFix" >nul 2>&1

echo.
echo Removed. The voice fix will no longer run.
pause
