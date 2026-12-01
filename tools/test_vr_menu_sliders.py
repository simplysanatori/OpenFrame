"""(OpenFrame) The settings sliders, the VR pages' among them (the HUD LAYOUT's percent rows, Slider.scale): the menus'
model's sliders are tools/port_settings.py's Slider rows. Kept from tools/test_mouse_sensitivity.py, which upstream
removed with its mouse tests."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_menu_sliders_match_their_rows():
    """the menus' model's sliders (port/assets/menus/model, which menu_functions.c's sliders are made from) and the
    track's layout are tools/port_settings.py's Slider rows', and the slider's functions are ones menu_tags.c names"""
    import sys
    import xml.etree.ElementTree as ET
    sys.path.insert(0, str(ROOT / "tools"))
    import port_settings

    functions = (ROOT / "port/linux/game/menu_functions.c").read_text()
    assert "settings_slider_made(menu_engine_model_row_of(row))" in functions
    # (a row's name: its own key, else its setting's; Settings' pages' and
    # (OpenFrame) VR Setup's pages', whose scale the model has too)
    rows = {(row[5] if len(row) > 5 else row[1].split(".", 1)[1], row[1],
             row[2]._replace(stops=tuple((shown, str(value)) for shown, value in row[2].stops)))
            for page in (*port_settings.PAGES.values(), *port_settings.VR_SCREENS.values()) for row in page["rows"]
            if row[0] != port_settings.SECTION and isinstance(row[2], port_settings.Slider)}
    assert rows
    model = ET.parse(ROOT / "port/assets/menus/model/settings.xml").getroot()
    found = {(row.get("key"), row.get("setting"),
              port_settings.Slider(*(float(row.get(name)) for name in ("least", "most", "step", "typed_least",
                                                                       "typed_most")),
                                   whole=row.get("whole") == "true",
                                   stops=tuple((stop.get("shown"), stop.get("value")) for stop in row.findall("stop")),
                                   scale=float(row.get("scale", "1")), curve=row.get("curve") or ""))
             for row in model.iter("row") if row.get("kind") == "slider"}
    assert found == rows
    for name in ("SLIDER_TRACK_WIDTH", "SLIDER_THUMB_WIDTH"):
        assert re.search(rf"#define {name} {getattr(port_settings, name)}\b", functions), name
    tags = (ROOT / "port/linux/game/menu_tags.c").read_text()
    for name in ("left", "right", "edit", "init", "close"):
        assert f'"port slider {name}"' in tags
