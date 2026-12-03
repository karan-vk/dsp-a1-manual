from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

tmp = Path("work/tmp")
groups = {
    54: {
        "regions": [()],
        "comps": [(1050, 625, 1640, 1010), (1070, 1580, 1760, 1650), (1040, 3050, 2030, 1800), (2770, 630, 1660, 3550)],
        "volts": [(1690, 680, 1040, 3000), (2900, 690, 1060, 1780), (3180, 2520, 640, 1620)],
        "pins": [(2090, 1470, 2250, 3380), (2680, 540, 1120, 560)],
        "misc": [(1070, 216, 3360, 4650), (4290, 620, 2580, 4230), (450, 190, 1420, 160)],
        "src": [()],
        "src73": [(200, 1490, 990, 170)],
    },
    55: {
        "regions": [()],
        "comps": [(355, 380, 4250, 2250)],
        "volts": [(760, 930, 1740, 1660), (2850, 530, 770, 1940)],
        "pins": [(4150, 425, 435, 970), (2090, 1740, 390, 840)],
        "misc": [(110, 200, 4700, 2370), (700, 2820, 3700, 2070), (5050, 615, 1680, 4210)],
        "src": [()],
        "src13": [(460, 600, 1780, 210)],
        "src56": [(320, 2870, 960, 850)],
        "src72": [(1340, 780, 880, 125)],
    },
}
jobs = []
for page, kinds in groups.items():
    subprocess.run([sys.executable, f"{tmp}/T10-build-p{page}.py"], check=True)
    for kind, crops in kinds.items():
        boxes = tmp / f"T10-ov{page}-{kind}.json"
        subprocess.run([sys.executable, f"{tmp}/T10-ov.py", str(page), kind, str(boxes)], check=True)
        source_page = kind[3:] if kind.startswith("src") and kind[3:] else str(page)
        for i, crop in enumerate(crops, 1):
            outfile = tmp / f"T10-final-ov{page}-{kind}-{i}.png"
            jobs.append([sys.executable, "work/tools/overlay.py", source_page, str(boxes),
                         *map(str, crop), "--max", "1650", "--out", str(outfile)])
with ThreadPoolExecutor(max_workers=4) as pool:
    for result in pool.map(lambda cmd: subprocess.run(cmd, capture_output=True, text=True, check=True), jobs):
        print(result.stdout.splitlines()[0])
