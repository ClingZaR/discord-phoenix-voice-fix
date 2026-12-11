Discord Voice Fix (Phoenix client)
==================================

Fixes Discord voice when your ISP blocks it: the "no UDP reply after N
attempts" / stuck-on-Connecting problem on the newer Discord ("Phoenix")
client, where the old drover tool stopped working.

It does NOT touch Discord's files. It works at the network layer using the
WinDivert driver, sending a couple of harmless "primer" packets right before
Discord's voice-discovery packet so your ISP's filter does not block the call.


HOW TO USE
----------
1. Keep all the files in this folder together.
2. Double-click  DiscordVoiceFix.exe
3. Click "Yes" on the admin prompt (the driver needs it).
4. A black window opens and says "Active". LEAVE IT OPEN.
5. Use Discord normally. Join a voice channel; it should connect.
   You will see a line like:  [1] primed voice flow -> x.x.x.x:xxxxx

Close the window (or press Ctrl+C) when you are done with Discord. Run it
again next time, or set it to start automatically (see below).


START WITH WINDOWS (optional)
-----------------------------
Double-click  install-autostart.bat  once. It sets the fix to launch at logon
with no admin prompt each time. Run  uninstall-autostart.bat  to turn it off.


IF VOICE STILL DOES NOT WORK
----------------------------
- Make sure the window stayed open and showed "Active".
- Make sure only one copy is running at a time.
- Report it (with whatever the window printed) to whoever shared this, or open
  an issue at the project page:
  https://github.com/ClingZaR/discord-phoenix-voice-fix


FILES
-----
DiscordVoiceFix.exe       - double-click this
install-autostart.bat     - optional: start at logon
uninstall-autostart.bat   - undo start at logon
drover-packet.bin         - primer payload
WinDivert.dll             - WinDivert driver (from github.com/basil00/WinDivert)
WinDivert64.sys           - WinDivert driver

Your antivirus may warn about WinDivert64.sys. That is normal for a packet
driver (zapret and GoodbyeDPI use the same one). It is the official signed
release.
