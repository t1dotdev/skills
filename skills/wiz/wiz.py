#!/usr/bin/env python3
"""Control WiZ bulbs on the local network: JSON over UDP port 38899. Python 3 stdlib only."""
import argparse
import json
import os
import re
import socket
import sys
import time

PORT = 38899
NAMES = {
    "red": (255, 0, 0), "orange": (255, 100, 0), "yellow": (255, 200, 0), "green": (0, 255, 0),
    "cyan": (0, 255, 255), "blue": (0, 0, 255), "purple": (140, 0, 255), "pink": (255, 60, 150),
    "warm": 2700, "daylight": 5000, "white": 4000, "cool": 6500,
}
KELVIN = (2200, 6500)
# Each machine keeps its own presets here, outside the skill, so none ship with it.
PRESETS_FILE = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"),
                            "wiz", "presets.json")


def parse_color(text):
    """A colour name, #rrggbb, r,g,b or a white temperature like 2700k, as setPilot params."""
    t = text.strip().lower()
    if t in NAMES:
        v = NAMES[t]
        return {"temp": v} if isinstance(v, int) else dict(zip("rgb", v))
    if m := re.fullmatch(r"(\d{4})k?", t):
        k = int(m[1])
        if not KELVIN[0] <= k <= KELVIN[1]:
            raise ValueError(f"white temperature must be {KELVIN[0]}-{KELVIN[1]}K, got {k}K")
        return {"temp": k}
    if m := re.fullmatch(r"#?([0-9a-f]{6})", t):
        return dict(zip("rgb", bytes.fromhex(m[1])))
    if m := re.fullmatch(r"(\d{1,3}),(\d{1,3}),(\d{1,3})", t):
        rgb = [int(x) for x in m.groups()]
        if max(rgb) > 255:
            raise ValueError(f"r,g,b values must be 0-255, got {t}")
        return dict(zip("rgb", rgb))
    raise ValueError(f"unknown colour {text!r}: use {', '.join(NAMES)}, #rrggbb, r,g,b or 2200k-6500k")


def preset_key(name):
    """Spaces or underscores in a preset's name read as hyphens."""
    return re.sub(r"[\s_]+", "-", name.strip().lower())


def preset_looks(p):
    """A preset entry's setPilot params: a list to give out in turn, or {mac: params} when
    "colors" names each bulb by MAC. Each colour may be "off" or {"color", "brightness"}."""
    if "color" in p and "colors" in p:
        raise ValueError("use color or colors, not both")
    colors = p.get("colors", [p["color"]] if "color" in p else [None])
    if not isinstance(colors, (list, dict)) or not colors:
        raise ValueError("colors must be a non-empty list, or an object of MAC: colour")

    def look(c, brightness=p.get("brightness")):
        if c == "off":
            return {"state": False}
        if isinstance(c, dict):  # one bulb's own colour and brightness
            return look(c.get("color"), c.get("brightness", brightness))
        out = parse_color(c) if c is not None else {}
        if brightness is not None:
            if not 10 <= brightness <= 100:
                raise ValueError(f"brightness must be 10-100, got {brightness}")
            out["dimming"] = brightness
        return out

    if isinstance(colors, dict):
        looks = {}
        for mac, c in colors.items():
            if len(mac_key(mac)) != 12:
                raise ValueError(f"{mac!r} is not a MAC")
            looks[mac_key(mac)] = look(c)
        if not all(looks.values()):
            raise ValueError("sets neither color nor brightness")
        return looks
    looks = [look(c) for c in colors]
    if not all(looks):
        raise ValueError("sets neither color nor brightness")
    return looks


def load_presets(path=PRESETS_FILE):
    """{name: looks} from {"name": {"color" or "colors", "brightness"}}, as preset_looks; {} with no file."""
    try:
        with open(path) as f:
            raw = json.load(f)
        return {preset_key(name): preset_looks(p) for name, p in raw.items()}
    except FileNotFoundError:
        return {}
    except (ValueError, TypeError, AttributeError) as e:
        raise ValueError(f"{path}: {e}") from e


def parse_preset(text, path=PRESETS_FILE):
    presets = load_presets(path)
    if preset_key(text) not in presets:
        raise ValueError(f"unknown preset {text!r} (saved: {', '.join(presets) or 'none'}); presets live in {path}")
    return presets[preset_key(text)]


def open_socket():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.bind(("", 0))
    s.settimeout(0.3)
    return s


def broadcast_addresses():
    # shortcut: assumes the LAN is a /24; add a --broadcast flag if bulbs sit on a wider subnet.
    out = ["255.255.255.255"]
    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        probe.connect(("10.255.255.255", 1))  # sends nothing; picks the interface that routes out
        out.append(probe.getsockname()[0].rsplit(".", 1)[0] + ".255")
        probe.close()
    except OSError:
        pass
    return out


def discover(s, seconds=4.0):
    """{ip: getPilot result} for every bulb that answers a broadcast within `seconds`."""
    ping = json.dumps({"method": "getPilot", "params": {}}).encode()
    found, end, resend = {}, time.time() + seconds, 0.0
    while time.time() < end:
        if time.time() >= resend:  # UDP drops packets: ask again each second
            for addr in broadcast_addresses():
                s.sendto(ping, (addr, PORT))
            resend = time.time() + 1
        try:
            data, (ip, _) = s.recvfrom(4096)
            found[ip] = json.loads(data)["result"]
        except (socket.timeout, ValueError, KeyError):
            pass
    return found


def request(s, ip, method, params=None, tries=3):
    """The bulb's whole answer to one method, or None if it never answered."""
    msg = json.dumps({"method": method, "params": params or {}}).encode()
    for _ in range(tries):
        s.sendto(msg, (ip, PORT))
        end = time.time() + 1
        while time.time() < end:
            try:
                data, (src, _) = s.recvfrom(4096)
                reply = json.loads(data)
            except (socket.timeout, ValueError):
                continue
            if src == ip and reply.get("method") == method:
                return reply
    return None


def describe(p):
    if not p.get("state"):
        return "off"
    if "r" in p:
        light = "#{:02x}{:02x}{:02x}".format(p["r"], p["g"], p["b"])
    elif p.get("temp"):
        light = f"{p['temp']}K"
    else:
        light = f"scene {p.get('sceneId')}"
    return f"on  {p.get('dimming')}%  {light}"


def mac_key(text):
    return re.sub(r"[^0-9a-f]", "", text.lower())


def resolve(s, targets):
    """Bulb IPs for the given IPs or MACs; every bulb found when none are given."""
    if targets and all(re.fullmatch(r"\d+\.\d+\.\d+\.\d+", t) for t in targets):
        return targets
    found = discover(s)
    if not targets:
        if not found:
            sys.exit("No WiZ bulbs answered on the local network.")
        return sorted(found, key=lambda a: tuple(map(int, a.split("."))))
    by_mac = {mac_key(p.get("mac", "")): ip for ip, p in found.items()}
    ips = []
    for t in targets:
        ip = t if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", t) else by_mac.get(mac_key(t))
        if not ip:
            sys.exit(f"No bulb with MAC {t} answered.")
        ips.append(ip)
    return ips


def cmd_discover(s, _args):
    found = discover(s)
    if not found:
        print("No WiZ bulbs answered on the local network.")
    for ip in sorted(found, key=lambda a: tuple(map(int, a.split(".")))):
        cfg = (request(s, ip, "getSystemConfig") or {}).get("result", {})
        print(f"{ip}  {found[ip].get('mac') or cfg.get('mac')}  {cfg.get('moduleName')}  "
              f"fw {cfg.get('fwVersion')}  {describe(found[ip])}")
    return 0


def cmd_ls(s, args):
    """The saved presets' names, then discover's list."""
    try:
        print(f"presets: {', '.join(load_presets()) or 'none'}")
    except ValueError as e:  # the presets file does not parse
        sys.exit(str(e))
    return cmd_discover(s, args)


def cmd_set(s, targets, looks):
    """Set the bulbs: {mac: params} sets the bulbs it names; a list goes round the targets in turn."""
    failed, plan, took_set = 0, [], []
    if isinstance(looks, dict):
        if targets:
            sys.exit("This preset names its own bulbs by MAC; run it without a TARGET.")
        by_mac = {mac_key(p.get("mac", "")): ip for ip, p in discover(s).items()}
        for mac, params in looks.items():
            if mac in by_mac:
                plan.append((by_mac[mac], params))
            else:
                print(f"{mac}  FAILED: did not answer")
                failed += 1
    else:
        # shortcut: a list's colours go round the bulbs in IP order, which the router may reshuffle;
        # a preset keyed by MAC is the stable form.
        plan = [(ip, looks[i % len(looks)]) for i, ip in enumerate(resolve(s, targets))]
    for ip, params in plan:
        reply = request(s, ip, "setPilot", params)
        if reply and reply.get("result", {}).get("success"):
            took_set.append((ip, params))
        else:
            print(f"{ip}  FAILED: {(reply or {}).get('error', 'no answer')}")
            failed += 1
    time.sleep(0.3)
    for ip, params in took_set:  # the readback, not the set's ack, is what to report
        pilot = (request(s, ip, "getPilot") or {}).get("result")
        took = pilot is not None and all(pilot.get(k) == v for k, v in params.items())
        print(f"{ip}  {describe(pilot) if pilot else 'no answer to readback'}"
              + ("" if took else "  FAILED: did not take the change"))
        failed += not took
    return 1 if failed else 0


def percent(text):
    v = int(text)
    if not 10 <= v <= 100:
        raise argparse.ArgumentTypeError("brightness must be 10-100")
    return v


def arg(parse):
    """An argparse type that keeps the parser's own error words."""
    def check(text):
        try:
            return parse(text)
        except ValueError as e:
            raise argparse.ArgumentTypeError(str(e))
    return check


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("discover", help="list every bulb that answers")
    sub.add_parser("ls", help="list the saved presets, then every bulb that answers")
    for name in ("on", "off"):
        sub.add_parser(name, help=f"turn bulbs {name}").add_argument("targets", nargs="*", help="IP or MAC; none = all")
    b = sub.add_parser("brightness", help="set brightness 10-100 and turn on")
    b.add_argument("percent", type=percent)
    b.add_argument("targets", nargs="*", help="IP or MAC; none = all")
    c = sub.add_parser("color", help="set colour or white temperature and turn on")
    c.add_argument("color", type=arg(parse_color), help=f"{', '.join(NAMES)}, #rrggbb, r,g,b or 2200k-6500k")
    c.add_argument("targets", nargs="*", help="IP or MAC; none = all")
    p = sub.add_parser("preset", help="set a saved preset and turn on")
    p.add_argument("preset", type=arg(parse_preset), help=f"a name saved in {PRESETS_FILE}")
    p.add_argument("targets", nargs="*", help="IP or MAC; none = all")
    h = sub.add_parser("help", help="show this help, or one command's")
    h.add_argument("topic", nargs="?", choices=list(sub.choices), metavar="COMMAND")
    args = ap.parse_args()
    if args.cmd == "help":
        ap.parse_args([args.topic, "--help"] if args.topic else ["--help"])  # prints, exits 0

    s = open_socket()
    if args.cmd == "discover":
        return cmd_discover(s, args)
    if args.cmd == "ls":
        return cmd_ls(s, args)
    if args.cmd == "brightness":
        looks = [{"state": True, "dimming": args.percent}]
    elif args.cmd == "color":
        looks = [{"state": True, **args.color}]
    elif args.cmd == "preset" and isinstance(args.preset, dict):
        looks = {mac: {"state": True, **look} for mac, look in args.preset.items()}
    elif args.cmd == "preset":
        looks = [{"state": True, **look} for look in args.preset]
    else:
        looks = [{"state": args.cmd == "on"}]
    return cmd_set(s, args.targets, looks)


if __name__ == "__main__":
    sys.exit(main())
