import math
import statistics
import time

import networkx as nx
import pandas as pd

from src.common import CFG


def build(frame, devices, aggregate=False):
    g = nx.MultiDiGraph()
    for node in devices.itertuples(index=False):
        g.add_node(node.Device, DeviceID=node.Device, FirstSeen=node.FirstSeen, LastSeen=node.LastSeen)
    for row in frame.itertuples(index=False):
        key = str(row.WindowStart) if aggregate else row.FlowID
        props = {k:v for k,v in row._asdict().items() if k not in ("SrcDevice","DstDevice")
                 and not (isinstance(v,float) and math.isnan(v))}
        g.add_edge(row.SrcDevice, row.DstDevice, key=key, kind="COMMUNICATES_WITH", **props)
    return g


def probe(g, node):
    timings = []
    for _ in range(11):
        start = time.perf_counter_ns()
        count = sum(x["TotalBytes"] for _,_,x in g.out_edges(node, data=True))
        timings.append((time.perf_counter_ns()-start)/1e6)
    return dict(source=node, bytes=count, median_ms=statistics.median(timings), trials_ms=timings)


def projection(pairs):
    return nx.from_pandas_edgelist(pairs, "SrcDevice", "DstDevice", edge_attr=["FlowCount","TotalBytes"],
                                   create_using=nx.DiGraph)


def metrics(g):
    h = g.copy()
    h.remove_edges_from(nx.selfloop_edges(h))
    k = min(len(h), CFG["betweenness_sources"])
    comp = list(nx.weakly_connected_components(h))
    data = pd.DataFrame(dict(InDegree=dict(g.in_degree()), OutDegree=dict(g.out_degree()),
        Neighbours={n:len(set(h[n])|set(h.pred[n])) for n in h},
        WeightedDegree=dict(g.degree(weight="FlowCount")), DegreeCentrality=nx.degree_centrality(h),
        PageRank=nx.pagerank(g,weight="FlowCount",tol=1e-10, max_iter=500),
        WeakComponent={v:i for i,c in enumerate(comp) for v in c},
        Betweenness=nx.betweenness_centrality(h, k=k if k<len(h) else None, seed=CFG["seed"])))
    data.index.name = "Device"
    return data, dict(weak_components=len(comp), largest_weak=max(map(len,comp)),
                      strong_components=nx.number_strongly_connected_components(g), betweenness_sources=k)
