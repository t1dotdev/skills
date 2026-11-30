"""Self-check of the colour and preset parsers: python3 test_wiz.py"""
import json
import os
import tempfile

from wiz import load_presets, parse_color, parse_preset

with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "presets.json")
    assert load_presets(path) == {}  # no file yet: no presets, no error
    with open(path, "w") as f:
        json.dump({"Read Late": {"color": "2700k", "brightness": 60}, "red": {"color": "red"},
                   "dim": {"brightness": 20}, "party": {"colors": ["red", "#0000ff"], "brightness": 50},
                   "desk": {"colors": {"AA:BB:CC:DD:EE:FF": "warm", "112233445566": "#0000ff"}, "brightness": 40},
                   "night": {"colors": {"aabbccddeeff": {"color": "2200k", "brightness": 10}, "112233445566": "off",
                                        "665544332211": "red"}, "brightness": 30},
                   "mixed": {"colors": [{"brightness": 15}, "off"]}}, f)
    assert parse_preset("desk", path) == {"aabbccddeeff": {"temp": 2700, "dimming": 40},
                                          "112233445566": {"r": 0, "g": 0, "b": 255, "dimming": 40}}
    assert parse_preset("night", path) == {"aabbccddeeff": {"temp": 2200, "dimming": 10},
                                           "112233445566": {"state": False},
                                           "665544332211": {"r": 255, "g": 0, "b": 0, "dimming": 30}}
    assert parse_preset("mixed", path) == [{"dimming": 15}, {"state": False}]
    assert parse_preset("read late", path) == parse_preset("read_late", path) == [{"temp": 2700, "dimming": 60}]
    assert parse_preset("red", path) == [{"r": 255, "g": 0, "b": 0}]
    assert parse_preset("dim", path) == [{"dimming": 20}]
    assert parse_preset("party", path) == [{"r": 255, "g": 0, "b": 0, "dimming": 50},
                                           {"r": 0, "g": 0, "b": 255, "dimming": 50}]
    bad_files = ({"x": {"color": "mauve"}}, {"x": {"brightness": 5}}, {"x": {}}, {"x": "3000k"}, [1],
                 {"x": {"colors": []}}, {"x": {"colors": "red"}}, {"x": {"colors": ["red", "mauve"]}},
                 {"x": {"color": "red", "colors": ["blue"]}}, {"x": {"colors": {}}},
                 {"x": {"colors": {"bedroom": "red"}}}, {"x": {"colors": {"aabbccddeeff": "mauve"}}},
                 {"x": {"colors": {"aabbccddeeff": {"color": "red", "brightness": 5}}}},
                 {"x": {"colors": {"aabbccddeeff": {}}}}, {"x": {"colors": [{"color": "mauve"}]}})
    for bad in [("disco", None)] + [("x", b) for b in bad_files]:
        if bad[1] is not None:
            with open(path, "w") as f:
                json.dump(bad[1], f)
        try:
            parse_preset(bad[0], path)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")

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
