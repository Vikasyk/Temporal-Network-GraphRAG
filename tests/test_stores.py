import json
import os

import pandas as pd
import pytest

from src.common import ROOT, DATA
from src.evaluation.reference import reference
from src.graph_stores.base import connect


@pytest.mark.parametrize("name",["memgraph","neo4j"])
def test_live(name):
    if os.getenv("M1_LIVE") not in [name,"both"]:
        pytest.skip("Set M1_LIVE to the running dedicated M1 store")
    f = pd.read_parquet(DATA/"flow_metadata.parquet")
    params,expected = reference(f)
    with connect(name) as store:
        store.schema()
        counts = [len(set(f.SrcDevice)|set(f.DstDevice)),len(f)]
        assert store.stats() == counts
        assert store.ingest(f) == []
        assert store.stats() == counts
        files = sorted((ROOT/"queries"/name).glob("*.cypher"))
        assert len(files)==len(expected)==24
        for file, rows in zip(files,expected):
            if rows is not None:
                assert store.run(file.read_text(), **params)==rows, file.name
        assert store.run("MATCH ()-[r:COMMUNICATES_WITH]->() RETURN count(DISTINCT r.FlowID) AS n")==[{"n":len(f)}]


def test_equivalence():
    paths = [ROOT/"experiments"/s/"results.json" for s in ("memgraph","neo4j")]
    if not all(p.exists() for p in paths):
        pytest.skip("Both store runs required")
    left,right = [json.loads(p.read_text()) for p in paths]
    assert left==right
    params,expected = reference(pd.read_parquet(DATA/"flow_metadata.parquet"))
    assert params==left["parameters"]
    assert list(left["answers"].values()) == [r for r in expected if r is not None]
