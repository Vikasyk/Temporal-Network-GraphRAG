import pandas as pd

PAIR = ["SrcDevice", "DstDevice"]


def flows(df, width):
    if width < 1:
        raise ValueError("Window must be positive")
    f = df.copy()
    f["WindowStart"] = f.Time // width * width
    f["TotalBytes"] = f.SrcBytes + f.DstBytes
    f["TotalPackets"] = f.SrcPackets + f.DstPackets
    for name, a, b in [
        ("BytesPerSecond","TotalBytes","Duration"),
        ("PacketsPerSecond","TotalPackets","Duration"),
        ("AveragePacketSize","TotalBytes","TotalPackets"),
        ("SourceDestinationByteRatio","SrcBytes","DstBytes"),
        ("SourceDestinationPacketRatio","SrcPackets","DstPackets")]:
        f[name] = f[a] / f[b].where(f[b].ne(0))
    return f


def devices(f):
    ends = []
    for side, other in [("Src","Dst"), ("Dst","Src")]:
        ends.append(pd.DataFrame(dict(Device=f[side+"Device"], Peer=f[other+"Device"],
            Port=f[side+"Port"], Protocol=f.Protocol, SentBytes=f[side+"Bytes"],
            ReceivedBytes=f[other+"Bytes"], SentPackets=f[side+"Packets"],
            ReceivedPackets=f[other+"Packets"], Duration=f.Duration, Time=f.Time, FlowID=f.FlowID)))
    roles = pd.concat(ends, ignore_index=True)
    d = roles.groupby("Device").agg(SentBytes=("SentBytes","sum"), ReceivedBytes=("ReceivedBytes","sum"),
        SentPackets=("SentPackets","sum"), ReceivedPackets=("ReceivedPackets","sum"),
        ProtocolDiversity=("Protocol","nunique"), PortDiversity=("Port","nunique"),
        FirstSeen=("Time","min"), LastSeen=("Time","max"), Frequency=("FlowID","nunique"))
    d["MeanDuration"] = roles.drop_duplicates(["Device","FlowID"]).groupby("Device").Duration.mean()
    for name, end in zip(["Outgoing","Incoming"], ends):
        group = end.groupby("Device")
        d[name] = group.size().reindex(d.index, fill_value=0)
        d[name+"Neighbours"] = group.Peer.nunique().reindex(d.index, fill_value=0)
    return d.reset_index()


def pairs(f, width=None):
    keys = PAIR if width is None else PAIR + ["WindowStart"]
    p = f.groupby(keys, as_index=False).agg(FlowCount=("Time","size"), TotalBytes=("TotalBytes","sum"),
        TotalPackets=("TotalPackets","sum"), MeanDuration=("Duration","mean"),
        FirstSeen=("Time","min"), LastSeen=("Time","max"), ProtocolDiversity=("Protocol","nunique"),
        SrcBytes=("SrcBytes","sum"), DstBytes=("DstBytes","sum"),
        SrcPackets=("SrcPackets","sum"), DstPackets=("DstPackets","sum"))
    if width:
        p["WindowEnd"] = p.WindowStart + width
    return p


def temporal(f, width, history):
    seen, rows = set(), []
    for t, g in f.groupby("WindowStart", sort=True):
        links = set(zip(g.SrcDevice, g.DstDevice))
        rows.append(dict(WindowStart=t, FlowCount=len(g), TotalBytes=g.TotalBytes.sum(),
                         TotalPackets=g.TotalPackets.sum(), ActiveDevices=len(set(g.SrcDevice)|set(g.DstDevice)),
                         ActivePairs=len(links), FirstInSample=len(links-seen)))
        seen.update(links)
    w = pd.DataFrame(rows).set_index("WindowStart")
    w = w.reindex(range(w.index.min(), w.index.max()+width, width)).reset_index()
    w["WindowEnd"] = w.WindowStart + width
    w["Interior"] = (w.WindowStart > f.Time.min()) & (w.WindowEnd <= f.Time.max()) & w.FlowCount.notna()
    for col in ("FlowCount","TotalBytes","ActiveDevices","ActivePairs"):
        v = w[col].where(w.Interior)
        w[col+"Delta"] = v.diff()
        w[col+"Deviation"] = v - v.shift(1).rolling(history).mean()
    return w
