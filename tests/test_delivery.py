import base64
import json
import re

import nbformat
import pandas as pd
import yaml
from lxml import html

from src.common import ROOT, STAT, BENCH, GRAPHS, DATA, manifest


def test_standalone_network_graph():
    page = (GRAPHS / "network_visualization.html").read_text(encoding="utf8")
    doc = html.fromstring(page)
    assert not doc.xpath("//script[@src] | //link[@rel='stylesheet']")
    image = doc.xpath("//img/@src")[0]
    assert image.startswith("data:image/png;base64,")
    assert base64.b64decode(image.split(",", 1)[1]) == (GRAPHS / "network_visualization.png").read_bytes()
    # A Unicode line split previously corrupted two embedded vis-network string literals.
    assert "\x85" not in page and page.count(r"\u0085") >= 2
    script = doc.xpath("//script")[-1].text
    nodes = json.loads(re.search(r"const nodes = (.+);", script)[1])
    edges = json.loads(re.search(r"const edges = (.+);", script)[1])
    ids = {n["id"] for n in nodes}
    pairs = pd.read_parquet(DATA / "device_pair_metadata.parquet")
    incident = pairs[pairs.SrcDevice.isin(ids) | pairs.DstDevice.isin(ids)]
    assert ids and edges and ids == set(incident.SrcDevice) | set(incident.DstDevice)
    assert sorted((e["from"], e["to"], e["reports"], e["volume"]) for e in edges) == sorted(
        zip(incident.SrcDevice, incident.DstDevice, incident.FlowCount, incident.TotalBytes))


def test_compose_contract():
    services = yaml.safe_load((ROOT/"docker-compose.yml").read_text())["services"]
    for name,port in [("neo4j",7687),("memgraph",7688)]:
        svc = services[name]
        assert f"127.0.0.1:{port}:7687" in svc["ports"]
        assert all(p.startswith("127.0.0.1:") for p in svc["ports"])
        assert svc["healthcheck"] and svc["volumes"] and ":latest" not in svc["image"]


def test_notebooks():
    paths = list((ROOT/"notebooks").glob("*.ipynb"))
    assert len(paths)==4
    for p in paths:
        nb = nbformat.read(p,as_version=4)
        nbformat.validate(nb)
        for cell in nb.cells:
            if cell.cell_type=="code":
                assert cell.execution_count and not any(o.output_type=="error" for o in cell.outputs)


def test_query_files():
    for file in (ROOT/"queries/neo4j").glob("*.cypher"):
        assert file.read_text()==(ROOT/"queries/memgraph"/file.name).read_text()
        assert not re.search(r"\[:COMMUNICATES_WITH\*\]",file.read_text())


def test_benchmark_evidence():
    val = json.loads((STAT/"query_validation.json").read_text())
    assert val["identical_answers"] and val["sha256"]==manifest()["sample_sha256"]
    raw = pd.read_csv(BENCH/"ingestion_results.csv")
    latency = pd.read_csv(BENCH/"query_latency.csv")
    for store in ("neo4j","memgraph"):
        assert len(val[store])==24 and all(v is True for v in val[store].values())
        by_trial=raw[raw.store==store].groupby("trial")
        assert by_trial.inserted.sum().eq(by_trial.prefix.max()).all()
        warm=latency[(latency.store==store)&(latency.cache=="warm")]
        assert warm["query"].nunique()==len(val[store])
        assert warm.ms.gt(0).all()
