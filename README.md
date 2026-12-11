<p align="center">
  <img src="assets/icon.png" width="104" alt="Discord Voice Fix">
</p>

<h1 align="center">Discord Voice Fix</h1>

Restores Discord **voice** when your ISP blocks it on the newer Discord
("Phoenix") client. This is the *"no UDP reply after N attempts"* / stuck on
*"Connecting..."* problem that the old
[drover](https://github.com/hdrover/discord-drover) tool no longer fixes.

Text, login and servers are untouched. This targets the voice path only.

<p align="center">
  <img src="assets/how-it-works.png" width="840" alt="How it works">
</p>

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

## Install (one click, no Python needed)

1. Download the latest release zip and extract it (keep the files together).
2. Double click **`Install.bat`** and click **Yes** on the admin prompt.

That is it. The fix is copied to a permanent location and runs **silently in
the background**, starting automatically every time you log in. There is no
window to keep open and nothing to run each time. Just use Discord; voice
connects.

To remove it, double click **`Uninstall.bat`**.

A log of what it does is written to
`%LOCALAPPDATA%\DiscordVoiceFix\voicefix.log` if you ever need to check it.

<p align="center">
  <img src="assets/demo.gif" width="640" alt="How the fix lets voice through">
</p>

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
