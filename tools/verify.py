"""Verify the published print files without installing a slicer or CAD packages."""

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
