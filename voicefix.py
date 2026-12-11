"""Discord voice DPI-bypass for the Phoenix client, at the network layer.

Reproduces drover's exact trick, but via WinDivert so it works no matter
which process (Discord.exe or discord_media.exe) sends the voice packets.

On the first Discord voice IP-discovery datagram of each UDP flow
(payload == 74 bytes, RTP discovery type 0x0001), it injects -- to the
same source/destination -- in order:
    1. drover-packet.bin (if present next to this script), as one datagram
    2. a 1-byte 0x00 datagram
    3. a 1-byte 0x01 datagram
    4. waits 50 ms
    5. then lets the real 74-byte packet through.
Everything else is reinjected unchanged.

Run elevated. Keep the window open while using Discord. Ctrl+C to stop.
"""
import os, socket, struct, sys, time, datetime
from windivert import WinDivert, basedir

HERE = basedir()
PACKET_BIN = os.path.join(HERE, "drover-packet.bin")
LOG = os.path.join(HERE, "voicefix.log")


def log(msg):
    """Print if a console exists (source/dev run) and always append to a
    logfile, so the windowless background build is still diagnosable."""
    line = "%s %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg)
    try:
        if sys.stdout is not None:
            print(line, flush=True)
    except Exception:
        pass
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass

# only outbound UDP; skip common non-voice services to stay light
FILTER = ("outbound and udp and ip and "
          "udp.DstPort != 53 and udp.DstPort != 5353 and udp.DstPort != 5355 "
          "and udp.DstPort != 1900 and udp.DstPort != 137 and udp.DstPort != 138")

seen_flows = set()   # (src,dst,sport,dport) already primed


def is_private(ip):
    a = [int(x) for x in ip.split(".")]
    return (a[0] in (10, 127) or (a[0] == 172 and 16 <= a[1] <= 31)
            or (a[0] == 192 and a[1] == 168) or (a[0] == 169 and a[1] == 254)
            or a[0] >= 224)


def build_udp(template, new_payload):
    """Clone an outbound IPv4+UDP packet, swap the payload, fix lengths.
    Checksums are recomputed by the caller via WinDivert."""
    p = bytearray(template)
    ihl = (p[0] & 0x0F) * 4
    total = ihl + 8 + len(new_payload)
    p = p[:ihl + 8] + bytes(new_payload)
    struct.pack_into("!H", p, 2, total)              # IP total length
    struct.pack_into("!H", p, ihl + 4, 8 + len(new_payload))  # UDP length
    p[10:12] = b"\x00\x00"                            # clear IP checksum
    p[ihl + 6:ihl + 8] = b"\x00\x00"                 # clear UDP checksum
    return bytes(p)


def main():
    try:
        open(LOG, "w").close()   # truncate previous log
    except Exception:
        pass
    log("Opening WinDivert... (needs admin)")
    try:
        w = WinDivert(FILTER)
    except OSError as e:
        log("FAILED to open WinDivert: %s" % e)
        log("Put WinDivert.dll + WinDivert64.sys next to the exe and run as "
            "Administrator.")
        sys.exit(1)

    pkt_bin = None
    if os.path.exists(PACKET_BIN):
        pkt_bin = open(PACKET_BIN, "rb").read()
        log("Loaded drover-packet.bin (%d bytes)." % len(pkt_bin))
    else:
        log("No drover-packet.bin found (optional) - using junk packets only.")
    log("Active. Running in the background; use Discord normally.")

    primed = 0
    try:
        while True:
            data, addr = w.recv()
            ihl = (data[0] & 0x0F) * 4
            is_voice_disco = False
            if data[9] == 17 and len(data) >= ihl + 8:
                payload = data[ihl + 8:]
                dst = socket.inet_ntoa(data[16:20])
                sport, dport = struct.unpack_from("!HH", data, ihl)
                flow = (data[12:16], data[16:20], sport, dport)
                # Discord voice IP-discovery: 74-byte payload, type 0x0001
                if (len(payload) == 74 and payload[:2] == b"\x00\x01"
                        and not is_private(dst) and flow not in seen_flows):
                    is_voice_disco = True
                    seen_flows.add(flow)

            if is_voice_disco:
                # fire decoys to the same 5-tuple, then the real packet
                if pkt_bin:
                    w.send(w.calc_checksums(build_udp(data, pkt_bin), addr), addr)
                w.send(w.calc_checksums(build_udp(data, b"\x00"), addr), addr)
                w.send(w.calc_checksums(build_udp(data, b"\x01"), addr), addr)
                time.sleep(0.05)
                w.send(data, addr)
                primed += 1
                log("[%d] primed voice flow -> %s:%d" % (primed, dst, dport))
            else:
                w.send(data, addr)
    except KeyboardInterrupt:
        pass
    finally:
        w.close()
        log("Stopped. Primed %d voice flow(s)." % primed)


if __name__ == "__main__":
    main()
