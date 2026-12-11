@echo off
rem ============================================================
rem  Discord Voice Fix - one-click install.
rem  Copies the files to a permanent location and sets the fix
rem  to run silently in the background at every logon.
rem  Click once. Nothing to keep open afterwards.
rem ============================================================
cd /d "%~dp0"
net session >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

set "DST=%LOCALAPPDATA%\DiscordVoiceFix"
echo Installing to %DST% ...
if not exist "%DST%" mkdir "%DST%"
copy /y "%~dp0DiscordVoiceFix.exe" "%DST%\" >nul
copy /y "%~dp0WinDivert.dll"       "%DST%\" >nul
copy /y "%~dp0WinDivert64.sys"     "%DST%\" >nul
copy /y "%~dp0drover-packet.bin"   "%DST%\" >nul

echo Registering background task ...
powershell -NoProfile -Command ^
  "$exe=Join-Path $env:LOCALAPPDATA 'DiscordVoiceFix\DiscordVoiceFix.exe';" ^
  "$a=New-ScheduledTaskAction -Execute $exe;" ^
  "$t=New-ScheduledTaskTrigger -AtLogOn;" ^
  "$p=New-ScheduledTaskPrincipal -UserId $env:USERNAME -RunLevel Highest;" ^
  "$s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -Hidden -ExecutionTimeLimit ([TimeSpan]::Zero);" ^
  "Register-ScheduledTask -TaskName 'DiscordVoiceFix' -Action $a -Trigger $t -Principal $p -Settings $s -Force | Out-Null;" ^
  "Start-ScheduledTask -TaskName 'DiscordVoiceFix'"

echo.
echo Done. The voice fix is now running in the background and will start
echo automatically every time you log in. There is nothing to keep open.
echo (Run Uninstall.bat to remove it.)
pause
