import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs/config.yaml").read_text())
RAW = ROOT / "data/raw"
DATA = ROOT / "data/processed"
STAT = ROOT / "outputs/statistics"
VIZ = ROOT / "outputs/visualizations"
GRAPHS = ROOT / "outputs/graphs"
BENCH = ROOT / "outputs/benchmarks"
for directory in (RAW, DATA, STAT, VIZ, GRAPHS, BENCH):
    directory.mkdir(exist_ok=True, parents=True)


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False, default=str) + "\n", encoding="utf8")


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def manifest():
    return json.loads((STAT / "dataset_manifest.json").read_text())
