# Discord Voice Fix

Restores Discord **voice** when your ISP blocks it on the newer Discord
("Phoenix") client. This is the *"no UDP reply after N attempts"* / stuck on
*"Connecting..."* problem that the old
[drover](https://github.com/hdrover/discord-drover) tool no longer fixes.

Text, login and servers are untouched. This targets the voice path only.

## Why the old fix broke

drover works by loading a `version.dll` **inside Discord's own process** and
nudging its outgoing voice packets past the ISP filter. The newer Discord
client moved voice into a **separate process** (`discord_media.exe`) that
drover cannot get inside, so its voice bypass stopped working.

This tool does the same trick one layer lower, at the **network level**, using
the [WinDivert](https://github.com/basil00/WinDivert) driver, so it works no
matter which process sends the voice packets. When it sees Discord's voice
IP discovery packet, it sends a couple of harmless "primer" packets just before
it, which desynchronizes the ISP's filter so the real packet gets through.

It does **not** modify Discord or any of its files.

## Download and run (easiest, no Python needed)

1. Download the latest release zip and extract it (keep the files together).
2. Double click **`DiscordVoiceFix.exe`**.
3. Click **Yes** on the admin prompt (the packet driver needs it).
4. A window opens and says **Active**. Leave it open and use Discord.
   Joining a voice channel should now connect, and you will see lines like
   `[1] primed voice flow -> x.x.x.x:xxxxx`.

Run it whenever you want voice. To start it automatically at logon with no
admin prompt each time, double click **`install-autostart.bat`** once
(`uninstall-autostart.bat` turns it back off).

> Your antivirus may warn about `WinDivert64.sys`. That is expected for any
> packet driver. It is the official signed WinDivert release, the same driver
> used by zapret and GoodbyeDPI.

## Run from source

Requires Python 3 and the WinDivert files (`WinDivert.dll`, `WinDivert64.sys`)
in the same folder.

```
py voicefix.py        (run as Administrator)
```

`capture_voice.py` is a read only diagnostic. If voice still fails, run it
during a call and share the output.

## Build the exe

```
py -m pip install pyinstaller
py -m PyInstaller --onefile --console --uac-admin --name DiscordVoiceFix voicefix.py
```

Then put `DiscordVoiceFix.exe` next to `WinDivert.dll`, `WinDivert64.sys` and
`drover-packet.bin`.

## Credits

* The decoy packet technique is reimplemented from
  [hdrover/discord-drover](https://github.com/hdrover/discord-drover).
* Packet interception by [WinDivert](https://github.com/basil00/WinDivert).

## Disclaimer

Provided as is, for restoring access to a service you are entitled to use on
networks that interfere with it. You are responsible for complying with the
laws and terms that apply to you.

## License

MIT, see [LICENSE](LICENSE).
