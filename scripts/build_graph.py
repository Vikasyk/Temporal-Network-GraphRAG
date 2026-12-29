import gc
import time

import networkx as nx
import pandas as pd
import psutil

from src.common import DATA, GRAPHS, STAT, save, manifest
from src.graph_construction.graphs import build, probe, projection, metrics


def main():
    d = pd.read_parquet(DATA/"device_metadata.parquet")
    p = pd.read_parquet(DATA/"device_pair_metadata.parquet")
    source = d.loc[d.Outgoing.idxmax(), "Device"]
    stats = {"sample_sha256":manifest()["sample_sha256"]}
    proc = psutil.Process()
    for name in ("flow","aggregated"):
        f = pd.read_parquet(DATA/(name+"_metadata.parquet"))
        gc.collect()
        before = proc.memory_info().rss
        t = time.perf_counter()
        g = build(f, d, name == "aggregated")
        elapsed = time.perf_counter()-t
        rss = proc.memory_info().rss - before
        assert len(g) == len(d) and g.number_of_edges() == len(f)
        assert sum(e["TotalBytes"] for _,_,e in g.edges(data=True)) == p.TotalBytes.sum()
        path = GRAPHS/(name+"_graph.graphml")
        nx.write_graphml_lxml(g, path, prettyprint=False)
        stats[name] = dict(nodes=len(g), edges=g.number_of_edges(), seconds=elapsed, rss_delta_bytes=rss,
                           graphml_bytes=path.stat().st_size, outgoing_probe=probe(g,source))
        print(name, stats[name],flush=True)
        del f, g
    assert stats["flow"]["outgoing_probe"]["bytes"] == stats["aggregated"]["outgoing_probe"]["bytes"]
    m, stats["projection"] = metrics(projection(p))
    assert abs(m.PageRank.sum()-1)<1e-6 and m.WeightedDegree.sum() == 2*p.FlowCount.sum()
    m.to_csv(STAT/"graph_metrics.csv")
    save(STAT/"graph_statistics.json", stats)


if __name__ == "__main__":
    main()
