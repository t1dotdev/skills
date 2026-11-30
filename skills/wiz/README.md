# wiz

Control WiZ smart bulbs on your local network, from Claude Code (or any agent that reads `SKILL.md`) or straight from the terminal. It talks to the bulbs over UDP port 38899: no WiZ app, cloud account, MCP server or Python packages.

## Install

```bash
npx skills add t1dotdev/skills -s wiz
```

Or copy this folder to `~/.claude/skills/wiz`. It needs Python 3.8 or later, on a computer on the same network as the bulbs.

## Use

Ask your agent in plain words: "turn on my lights", "dim them to 40%", "make them orange", "save this as reading".

Or run it yourself:

```bash
python3 wiz.py discover                      # every bulb that answers: IP, MAC, model, firmware, state
python3 wiz.py on                            # every bulb, back on its last setting
python3 wiz.py off 192.168.1.20              # one bulb, by IP
python3 wiz.py brightness 40                 # 10-100
python3 wiz.py color warm                    # a name, #rrggbb, r,g,b or 2200k-6500k
python3 wiz.py color '#ff8800' aa:bb:cc:dd:ee:ff
python3 wiz.py preset reading
```

Name bulbs by IP or MAC, or name none to act on every bulb that answers. Brightness, colour and preset also turn a bulb on. After each change every bulb is read back and its state printed; a line ending `FAILED`, and exit code 1, means a bulb did not answer or did not take the change.

Colour names: red, orange, yellow, green, cyan, blue, purple, pink, warm, daylight, white, cool.

## Presets

Presets live on each computer in `~/.config/wiz/presets.json` (`$XDG_CONFIG_HOME/wiz/presets.json` when that is set), never in this folder, so the skill ships none and yours stay yours. Each maps a name to a colour, a brightness or both:

```json
{
  "default": {"color": "2700k", "brightness": 60},
  "reading": {"color": "4000k", "brightness": 100},
  "movie": {"color": "#ff8800", "brightness": 30},
  "party": {"colors": ["purple", "#ff1493", "blue"], "brightness": 80}
}
```

`colors` in place of `color` spreads the list over the bulbs in turn, in IP order: with five bulbs and three colours, the fourth and fifth bulbs start the list again. Names ignore case, and spaces or underscores read as hyphens: `preset "Read Late"` finds `read-late`. Your agent uses `default` when you ask for light without naming a colour or brightness, and writes this file when you ask it to save one.

## Good to know

- WiZ room and bulb names live in WiZ's cloud app; the network only shows IPs and MACs. Your router may change a bulb's IP; its MAC stays.
- `discover` listens for 4 seconds. A bulb switched off at the wall cannot answer.
- Discovery broadcasts to `255.255.255.255` and to your network's `.255` address, which assumes a /24 network (the usual home one).
- WiZ's local protocol has no password: anything on your network can control the bulbs, with or without this skill.

## Test

```bash
python3 test_wiz.py
```

Checks the colour and preset parsing; it needs no bulbs.
