"""Render each distinct T03 box or point using the project overlay tool."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

root = Path.cwd()
scratch = root / "work" / "tmp"
sources = defaultdict(dict)


def visit(value, page=None, path=""):
    if isinstance(value, list):
        for index, item in enumerate(value):
            visit(item, page, f"{path}/{index}")
    if not isinstance(value, dict):
        return
    page = value.get("pdfPage", value.get("src", {}).get("pdfPage", page))
    for key, item in value.items():
        singular = "bbox" if key.lower().endswith("bbox") else "at" if key in ("at", "textAt") else None
        if singular and isinstance(item, list):
            assert page is not None, (path, key)
            sources[page][(singular, tuple(item))] = f"{path}/{key}"
        else:
            visit(item, page, f"{path}/{key}")


visit(json.loads((root / "data/manual/diag.json").read_text()))


def render(page):
    ocr = json.loads((root / f"work/ocr/p-{page:02}.json").read_text())
    width, height = ocr["width"], ocr["height"]
    for (kind, coords), path in sources[page].items():
        x, y = coords[:2]
        w, h = coords[2:] if kind == "bbox" else (1, 1)
        assert 0 <= x < x + w <= width and 0 <= y < y + h <= height, (page, coords, path)
    groups = (
        [("refs", (180, 395, 2200, 2110))] if page == 26 else
        [("refs", (1010, 3660, 320, 250))] if page == 57 else
        [("small-a", (145, 275, 2255, 1580)), ("small-b", (145, 1800, 2255, 1455)),
         ("large", (135, 255, 2280, 2990))]
    )
    for group, crop in groups:
        left, top, w, h = crop
        boxes = []
        for index, ((kind, coords), path) in enumerate(sources[page].items()):
            x, y = coords[:2]
            bw, bh = coords[2:] if kind == "bbox" else (1, 1)
            if x + bw < left or x >= left + w or y + bh < top or y >= top + h:
                continue
            large = bw * bh >= 800_000
            if group != "refs" and large != (group == "large"):
                continue
            boxes.append({"label": str(index), kind: coords, "path": path})
        stem = scratch / f"T03-audit-overlay-{page:02}-{group}"
        stem.with_suffix(".json").write_text(json.dumps(boxes))
        subprocess.run(
            ["python3", "work/tools/overlay.py", str(page), str(stem.with_suffix(".json")),
             *map(str, crop), "--max", "1500", "--out", str(stem.with_suffix(".png"))],
            check=True, stdout=subprocess.DEVNULL,
        )
    return page, len(sources[page])


with ThreadPoolExecutor(max_workers=5) as executor:
    for page, count in executor.map(render, sorted(sources)):
        print(f"PDF page {page}: {count} distinct boxes and points")
