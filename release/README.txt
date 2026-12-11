Discord Voice Fix (Phoenix client)
==================================

Fixes Discord voice when your ISP blocks it: the "no UDP reply after N
attempts" / stuck-on-Connecting problem on the newer Discord ("Phoenix")
client, where the old drover tool stopped working.

It does NOT touch Discord's files. It works at the network layer using the
WinDivert driver, sending a couple of harmless "primer" packets right before
Discord's voice-discovery packet so your ISP's filter does not block the call.


INSTALL (one click)
-------------------
1. Keep all the files in this folder together.
2. Double-click  Install.bat
3. Click "Yes" on the admin prompt.

That's it. The fix is copied to a permanent location and runs silently in the
background, and it starts automatically every time you log in. There is NO
window to keep open and nothing to run each time. Just use Discord.

To remove it:  double-click  Uninstall.bat


DOES IT ACTUALLY WORK?
----------------------
Just join a Discord voice channel; it should connect. If you want proof it is
working, open this file after joining a call:
    %LOCALAPPDATA%\DiscordVoiceFix\voicefix.log
You should see "Active" and lines like "primed voice flow -> x.x.x.x:xxxxx".


IF VOICE STILL DOES NOT WORK
----------------------------
- Reboot once after installing, then try a call.
- Make sure your antivirus did not quarantine WinDivert64.sys.
- Report it (with the log above) at:
  https://github.com/ClingZaR/discord-phoenix-voice-fix


FILES
-----
Install.bat           - double-click this once
Uninstall.bat         - removes everything
DiscordVoiceFix.exe   - the background fix (installed for you by Install.bat)
drover-packet.bin     - primer payload
WinDivert.dll         - WinDivert driver (from github.com/basil00/WinDivert)
WinDivert64.sys       - WinDivert driver

Your antivirus may warn about WinDivert64.sys. That is normal for a packet
driver (zapret and GoodbyeDPI use the same one). It is the official signed
release.
