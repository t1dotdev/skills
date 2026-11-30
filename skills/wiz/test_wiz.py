"""Self-check of the colour parser: python3 test_wiz.py"""
from wiz import parse_color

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
