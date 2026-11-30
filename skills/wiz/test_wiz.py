"""Self-check of the colour and preset parsers: python3 test_wiz.py"""
from wiz import parse_color, parse_preset

assert parse_preset("dev") == {"temp": 4000, "dimming": 90}
assert parse_preset("Cozy Dev") == parse_preset("cozy_dev") == {"temp": 3000, "dimming": 80}
assert parse_preset(" evening cozy dev ") == {"temp": 2700, "dimming": 70}
try:
    parse_preset("party")
    raise AssertionError("accepted 'party'")
except ValueError:
    pass

assert parse_color("Red") == {"r": 255, "g": 0, "b": 0}
assert parse_color("warm") == {"temp": 2700}
assert parse_color("#FF8800") == {"r": 255, "g": 136, "b": 0}
assert parse_color("ff8800") == {"r": 255, "g": 136, "b": 0}
assert parse_color("10,20,30") == {"r": 10, "g": 20, "b": 30}
assert parse_color("2700k") == {"temp": 2700}
assert parse_color("6500") == {"temp": 6500}
for bad in ("1000k", "9000k", "#ff88", "300,0,0", "mauve", ""):
    try:
        parse_color(bad)
    except ValueError:
        continue
    raise AssertionError(f"accepted {bad!r}")
print("ok")
