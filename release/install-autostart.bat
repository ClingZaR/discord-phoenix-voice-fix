@echo off
rem Makes DiscordVoiceFix start automatically at logon, with no admin prompt
rem each time. Creates a Scheduled Task that runs the exe elevated at logon.
cd /d "%~dp0"
net session >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$a=New-ScheduledTaskAction -Execute '%~dp0DiscordVoiceFix.exe';" ^
  "$t=New-ScheduledTaskTrigger -AtLogOn;" ^
  "$p=New-ScheduledTaskPrincipal -UserId $env:USERNAME -RunLevel Highest;" ^
  "$s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries;" ^
  "Register-ScheduledTask -TaskName 'DiscordVoiceFix' -Action $a -Trigger $t -Principal $p -Settings $s -Force"
echo.
echo Installed. DiscordVoiceFix will now start automatically when you log in.
echo (Run uninstall-autostart.bat to turn this off.)
pause
