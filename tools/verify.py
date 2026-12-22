"""Check the print projects, offline guide and WLED library with the standard library."""

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class ManualLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            elif key in ("href", "src"):
                self.targets.append(value)


def check_links():
    """Check the offline manual, diagrams, navigation and Markdown links."""
    manual = ROOT / "Manual.html"
    parser = ManualLinks()
    parser.feed(manual.read_text(encoding="utf-8"))
    parser.close()

    def check(doc, link):
        target = urlsplit(link)
        if target.scheme or target.netloc:
            return
        path = (doc.parent / unquote(target.path)).resolve() if target.path else doc
        if not path.is_relative_to(ROOT) or not path.exists():
            raise ValueError(f"{doc.relative_to(ROOT)} has a broken link to {link}")
        if path == manual and target.fragment and target.fragment not in parser.ids:
            raise ValueError(f"Unknown section in {link}")
        if path.suffix == ".svg":
            ET.parse(path)

    for link in parser.targets:
        check(manual, link)
    for doc in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in doc.relative_to(ROOT).parts):
            continue
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            check(doc, link)


def check_presets():
    """Validate the compact restore file and the actions behind the petal controls."""
    raw = (ROOT / "presets.json").read_text(encoding="utf-8")
    library = json.loads(raw)
    if not raw.startswith('{"0":{},') or raw != json.dumps(library, separators=(",", ":")):
        raise ValueError("WLED needs a compact preset library with an empty ID 0 first")
    ids = {0, *range(1, 9), *range(10, 18), *range(21, 27)}
    if set(library) != {str(i) for i in ids}:
        raise ValueError("Preset IDs differ from the import guide")

    # ID, name, effect, palette and master brightness of each one-segment scene.
    scenes = [
        (1, "Warm desk", 0, 0, 20), (3, "OpenAI", 0, 0, 20),
        (4, "Aurora", 38, 4, 20), (5, "Relax", 2, 2, 20),
        (6, "Rainbow", 9, 11, 20), (7, "Sunset", 65, 4, 18),
        (8, "Nightlight", 0, 0, 8),
    ]
    for number, name, effect, palette, brightness in scenes:
        scene = library[str(number)]
        span, *clear = scene["seg"]
        if (scene["n"], scene["bri"], span["fx"], span["pal"]) != (name, brightness, effect, palette):
            raise ValueError(f"Check the settings for {name}")
        if (span["id"], span["start"], span["stop"]) != (0, 0, 78) or clear != [
            {"id": i, "stop": 0} for i in range(1, 6)
        ]:
            raise ValueError(f"{name} does not restore one 78-LED segment")

    for key, name, effect in [("2", "Outward", 3), ("10", "Six petals", 0)]:
        scene = library[key]
        if scene["n"] != name or scene["bri"] != 20 or len(scene["seg"]) != 6:
            raise ValueError(f"Invalid {name} layout")
        for i, seg in enumerate(scene["seg"]):
            if (seg["id"], seg["start"], seg["stop"], seg["rev"], seg["fx"]) != (
                i, 13 * i, 13 * (i + 1), i % 2 == 0, effect
            ):
                raise ValueError(f"Check {name} petal {i + 1}")

    # Selectors must leave every color, effect and power state alone.
    for i in range(7):
        target = str(i + 1) if i < 6 else "*"
        action = library[str(11 + i)]
        if action != {
            "n": f"Edit petal {target}" if i < 6 else "Edit all petals",
            "ql": f"P{target}", "mainseg": i if i < 6 else 0,
            "seg": [{"id": j, "sel": i == 6 or j == i} for j in range(6)],
        }:
            raise ValueError(f"Check selection shortcut P{target}")
    for i in range(6):
        if library[str(21 + i)] != {"n": f"Toggle petal {i + 1}", "seg": {"id": i, "on": "t"}}:
            raise ValueError(f"Check power toggle for petal {i + 1}")
    print("WLED library passed (22 entries and six 13-LED petals)")


def check_project(path, info, process):
    if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
        raise ValueError(f"{path.name} differs from the verified 3MF")
    with ZipFile(path) as package:
        if package.testzip() or any(p.endswith(".gcode") for p in package.namelist()):
            raise ValueError(f"Expected an intact, editable project in {path.name}")
        settings = json.loads(package.read("Metadata/project_settings.config"))
        for key, value in process.items():
            if settings.get(key) not in (value, [value]):
                raise ValueError(f"Unexpected {key} in {path.name}")
        model = ET.fromstring(package.read("Metadata/model_settings.config"))
        plates = model.findall("plate")
        if len(plates) != len(info["plates"]):
            raise ValueError(f"Plate count changed in {path.name}")
        for plate, expected in zip(plates, info["plates"]):
            index = expected["plate"]
            if len(plate.findall("model_instance")) != len(expected["objects"]):
                raise ValueError(f"Object count changed on {path.name} plate {index}")
            package.getinfo(f"Metadata/plate_{index}.png")
    print(f"{path.name} passed ({len(plates)} plates)")


def main():
    check_links()
    check_presets()
    for variant in ("Desk", "Wall"):
        folder = ROOT / variant
        report = json.loads((folder / "Print_checks.json").read_text(encoding="utf-8"))
        projects = report["projects"]
        if len(projects) != 2 or set(projects) != {p.name for p in folder.glob("*.3mf")}:
            raise ValueError(f"Missing or unreported print project in {variant}")
        for name, info in projects.items():
            check_project(folder / name, info, report["process"])
    print("All projects, manual resources and relative links passed.")


if __name__ == "__main__":
    main()
