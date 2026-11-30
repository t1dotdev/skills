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
python3 <base>/wiz.py preset NAME [TARGET...]           # dev, cozy-dev, evening-cozy-dev, turns the bulb on
```

Each change reads every bulb back and prints what it now shows; a line ending `FAILED`, and exit 1, marks a bulb that did not answer or did not take the change. Report to the user from those lines.

- Bulbs carry no names on the network: the room names the user sees live in WiZ's cloud app. When the user names one bulb ("the bedroom light"), run `discover` and ask which IP or MAC it is.
- The router hands out the IPs and may change them; a MAC stays. Prefer the MAC when you note a bulb for later.
- `discover` listens for 4 seconds; a bulb switched off at the wall answers nothing.
- Light the user asks for without naming a colour or temperature is warm white: a preset, or 2700-3000k. Cooler white only when they ask for it.
- `color --help` lists the colour names; `preset --help`, each preset's temperature and brightness.
