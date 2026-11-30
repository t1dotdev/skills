---
name: wiz
description: WiZ smart lights on the local network. Use to find the bulbs, switch them on or off, dim them, or set a colour or white temperature.
---

# WiZ lights

`wiz.py`, in this skill's base directory, talks to WiZ bulbs directly over UDP port 38899 (Python 3 stdlib; no app, cloud account or MCP server). TARGET is a bulb's IP or MAC; leave it out to act on every bulb that answers.

```bash
python3 <base>/wiz.py discover                          # IP, MAC, model, firmware, state
python3 <base>/wiz.py on [TARGET...]                    # back on its last setting
python3 <base>/wiz.py off [TARGET...]
python3 <base>/wiz.py brightness PERCENT [TARGET...]    # 10-100, turns the bulb on
python3 <base>/wiz.py color COLOR [TARGET...]           # name, #rrggbb, r,g,b or 2200k-6500k, turns the bulb on
python3 <base>/wiz.py preset NAME [TARGET...]           # one of the user's saved presets, turns the bulb on
```

Each change reads every bulb back and prints what it now shows; a line ending `FAILED`, and exit 1, marks a bulb that did not answer or did not take the change. Report to the user from those lines.

- Bulbs carry no names on the network: the room names the user sees live in WiZ's cloud app. When the user names one bulb ("the bedroom light"), run `discover` and ask which IP or MAC it is.
- The router hands out the IPs and may change them; a MAC stays. Prefer the MAC when you note a bulb for later.
- `discover` listens for 4 seconds; a bulb switched off at the wall answers nothing.
- `color --help` lists the colour names.

## Presets

Presets are the user's own, kept on their machine in `~/.config/wiz/presets.json` (under `$XDG_CONFIG_HOME` when that is set), never in this skill. A name maps to a colour, a brightness or both; `colors` in place of `color` spreads a list of colours over the bulbs in turn:

```json
{"reading": {"color": "3000k", "brightness": 100}, "party": {"colors": ["purple", "#ff1493", "blue"], "brightness": 80}}
```

- To save, change or delete a preset the user names, edit that file (create it, and its folder, if missing), then run the preset once to show it.
- Light asked for with no colour or brightness named is the `default` preset. With none saved, ask what they like and offer to save it as `default`.
- Read the file before choosing a light for the user: their presets show what they like.
