"""Step 1 diagnostic: confirm we can SEE + reinject Discord voice UDP.

Captures outbound UDP, reinjects every packet unchanged (so your network
keeps working), and logs the ones that look like Discord voice so we can
confirm WinDivert reaches them. Does NOT modify anything yet.

Run elevated (admin), then start a Discord voice call. Ctrl+C to stop.
"""
import socket, struct, sys, time
from windivert import WinDivert

# outbound UDP to real remote hosts; skip DNS/mDNS/LLMNR and local chatter
FILTER = ("outbound and udp and ip and "
          "udp.DstPort != 53 and udp.DstPort != 5353 and udp.DstPort != 5355 "
          "and udp.DstPort != 1900 and udp.DstPort != 137 and udp.DstPort != 138")


def is_private(ip):
    a = [int(x) for x in ip.split(".")]
    return (a[0] == 10 or a[0] == 127 or (a[0] == 172 and 16 <= a[1] <= 31)
            or (a[0] == 192 and a[1] == 168) or (a[0] == 169 and a[1] == 254)
            or a[0] >= 224)


def parse(data):
    if len(data) < 20:
        return None
    ihl = (data[0] & 0x0F) * 4
    if data[9] != 17 or len(data) < ihl + 8:   # 17 = UDP
        return None
    dst = socket.inet_ntoa(data[16:20])
    sport, dport, ulen = struct.unpack_from("!HHH", data, ihl)
    payload = data[ihl + 8:]
    return dst, sport, dport, payload


def main():
    print("Opening WinDivert... (needs admin)")
    try:
        w = WinDivert(FILTER)
    except OSError as e:
        print("FAILED to open WinDivert:", e)
        print("Make sure WinDivert.dll + WinDivert64.sys are in this folder and "
              "you are running as Administrator.")
        sys.exit(1)
    print("Capturing. Start a Discord voice call now. Ctrl+C to stop.\n")
    seen = {}
    n = 0
    try:
        while True:
            data, addr = w.recv()
            w.send(data, addr)          # reinject unchanged -> no disruption
            info = parse(data)
            if not info:
                continue
            dst, sport, dport, payload = info
            if is_private(dst):
                continue
            n += 1
            key = (dst, dport)
            plen = len(payload)
            tag = ""
            if plen == 74:
                tag = "  <-- looks like Discord IP-discovery request"
            elif 60 <= plen <= 1300 and dport >= 1024 and dport != 443:
                tag = "  <-- candidate voice/RTP"
            if key not in seen:
                seen[key] = 0
            seen[key] += 1
            if seen[key] <= 4 or tag:
                print(f"UDP -> {dst}:{dport}  payload={plen}B  "
                      f"first={payload[:12].hex()}{tag}")
    except KeyboardInterrupt:
        pass
    finally:
        w.close()
        print(f"\nStopped. {n} remote UDP packets seen.")
        print("Destinations (dst:port -> count):")
        for (dst, dport), c in sorted(seen.items(), key=lambda kv: -kv[1])[:20]:
            print(f"  {dst}:{dport}  x{c}")


if __name__ == "__main__":
    main()
