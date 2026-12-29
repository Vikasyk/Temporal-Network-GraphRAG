import pandas as pd

from src.common import CFG
from scripts.download_dataset import FIELDS


def reference(f):
    """Prepare deterministic fixtures from observed values and compute answers independently."""
    pair = ["SrcDevice","DstDevice"]
    links = f.groupby(pair,sort=True)
    starts = sorted(f.WindowStart.unique())
    width = CFG["window_seconds"]
    adjacent = [int(t) for t in starts if t > f.Time.min() and t+2*width <= f.Time.max() and t+width in starts]
    t0 = adjacent[len(adjacent)//2] if adjacent else int(starts[0])
    t1, t2 = t0+width,t0+2*width
    src,dst,win = f.groupby(pair+["WindowStart"]).size().idxmax()
    group = links.get_group((src,dst))
    row = group.iloc[0]
    neighbours = f.groupby("SrcDevice").DstDevice.agg(set).to_dict()
    scope, two, three = [],[],[]
    for root in sorted(neighbours):
        scope = {root}
        frontier = {root}
        for _ in range(3):
            frontier = {v for u in frontier for v in neighbours.get(u,())} - scope
            scope |= frontier
            if len(scope)>CFG["path_devices"]:
                break
        if len(scope)>CFG["path_devices"]:
            continue
        two = sorted((root,b,c) for b in neighbours[root] for c in neighbours.get(b,()) if len({root,b,c})==3)
        three = sorted((*path,d) for path in two for d in neighbours.get(path[-1],()) if d not in path)
        if three:
            break
    if not three:
        raise ValueError("Sample lacks a three-hop case under the configured scope cap")
    target = three[0][-1]
    params = dict(src=src,dst=dst,id=row.FlowID,protocol=int(row.Protocol),port=row.DstPort,
                  t0=t0,t1=t1,t2=t2,root=root,scope=sorted(scope),target=target,win=int(win))

    def ids(s):
        return [dict(id=v) for v in sorted(set(s))]

    def rank(v):
        return [dict(id=k,n=int(n)) for k,n in v.value_counts().sort_index().nlargest(10).items()]

    def ranked_pairs(v):
        return [dict(src=a,dst=b,n=int(n)) for (a,b),n in v.nlargest(10).items()]

    def paths(rows):
        return [{f"n{i}":v for i,v in enumerate(path)} for path in rows]

    protocol = f[f.Protocol==row.Protocol]
    period = f[(f.Time>=t0)&(f.Time<t2)]
    first = period[period.Time<t1]
    counts = []
    for s in (first,period[period.Time>=t1]):
        roles = pd.concat([s[["FlowID",col]].rename(columns={col:"id"}) for col in pair])
        counts.append(roles.groupby("id").FlowID.nunique())
    activity = [dict(id=k,priorCount=int(counts[0].get(k,0)),currentCount=int(counts[1].get(k,0)))
                for k in sorted(set(counts[0].index)|set(counts[1].index))]
    out = [
        [dict(n=len(set(f.SrcDevice)|set(f.DstDevice)))], [dict(n=len(f))], [dict(n=len(links))],
        ids([src]), [dict(id=row.FlowID,startTime=int(row.Time),bytes=int(row.TotalBytes),protocol=int(row.Protocol))],
        rank(f.SrcDevice), rank(f.DstDevice), ranked_pairs(links.size()), ranked_pairs(links.TotalBytes.sum()),
        ids(set(protocol.SrcDevice)|set(protocol.DstDevice)),
        ids(f[(f.SrcPort==row.DstPort)|(f.DstPort==row.DstPort)].FlowID)[:50],
        ids(f[f.SrcDevice==src].DstDevice), ids(f[f.DstDevice==dst].SrcDevice),
        paths(two),paths(three),paths([p for p in three if p[-1]==target]),
        ids(first.FlowID),[dict(bytes=int(first.TotalBytes.sum()))],
        [dict(win=int(t),n=len(g),bytes=int(g.TotalBytes.sum())) for t,g in period.groupby("WindowStart")],
        [dict(src=a,dst=b) for (a,b),ts in links.Time.min().items() if t1<=ts<t2],
        activity,ids(group.FlowID),[row[FIELDS+["FlowID","SourceFile","RecordPosition"]].to_dict()],
        ids(group[group.WindowStart==win].FlowID)]
    if not adjacent:
        out[18:21] = [None]*3
    return params,out
