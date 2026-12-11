Discord Voice Fix (Phoenix client)
==================================

Fixes Discord voice when your ISP blocks it -- the "no UDP reply after N
attempts / stuck connecting" problem on the newer Discord ("Phoenix") client,
where the old drover tool stopped working.

It does NOT touch Discord's files. It works at the network layer using the
WinDivert driver, sending a couple of harmless "primer" packets right before
Discord's voice-discovery packet so your ISP's filter doesn't block the call.
(Same trick the old drover used, moved to where it still works.)


WHAT YOU NEED
-------------
- Windows (64-bit)
- Python 3 installed  ->  https://www.python.org/downloads/
  (During install, tick "Add Python to PATH".)
- The files in this folder (keep them together).


HOW TO USE
----------
1. Double-click  run-voicefix.bat
2. Click "Yes" on the admin prompt (the driver needs it).
3. A black window opens and says "Active". LEAVE IT OPEN.
4. Use Discord normally. Join a voice channel -- it should connect.
   You'll see a line like:  [1] primed voice flow -> x.x.x.x:xxxxx

Close the window (or press Ctrl+C) when you're done with Discord. You need to
run it again next time you want voice (or see "Start with Windows" below).


IF VOICE STILL DOESN'T WORK
---------------------------
- Make sure the window stayed open and showed "Active".
- If you never see a "primed voice flow" line when joining voice, run the
  diagnostic instead and send the output to whoever shared this:
      run an admin terminal in this folder and type:  py capture_voice.py
  then join a call for ~15 seconds and press Ctrl+C.


START WITH WINDOWS (optional)
-----------------------------
Press Win+R, type  shell:startup , Enter. Put a shortcut to run-voicefix.bat
in that folder. It will launch (with an admin prompt) each time you log in.


FILES
-----
run-voicefix.bat   - double-click this
voicefix.py        - the fix
windivert.py       - driver wrapper
capture_voice.py   - diagnostic (only if something's wrong)
drover-packet.bin  - primer payload
WinDivert.dll      - WinDivert driver (from github.com/basil00/WinDivert)
WinDivert64.sys    - WinDivert driver

Your antivirus may warn about WinDivert64.sys -- that's normal for a packet
driver (zapret/GoodbyeDPI use the same one). It is the official signed release.
