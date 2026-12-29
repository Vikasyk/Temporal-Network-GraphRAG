import pandas as pd
from src.common import CFG, DATA, STAT, save
from src.derived_metadata.features import flows, devices, pairs, temporal


def main():
    width = CFG["window_seconds"]
    f = flows(pd.read_parquet(DATA/"available_metadata.parquet"), width)
    d = devices(f)
    p = pairs(f)
    a = pairs(f, width)
    w = temporal(f, width, CFG["history_windows"])
    assert d.Incoming.sum() == d.Outgoing.sum() == len(f) == p.FlowCount.sum() == a.FlowCount.sum() == w.FlowCount.sum()
    assert w.FirstInSample.sum() == len(p)
    for key in ("Bytes","Packets"):
        k = "Total"+key
        assert f[k].sum() == d["Sent"+key].sum() == d["Received"+key].sum() == p[k].sum() == a[k].sum() == w[k].sum()
    for name, frame in zip(["flow","device","device_pair","aggregated","temporal"], [f,d,p,a,w]):
        frame.to_parquet(DATA/(name+"_metadata.parquet"), index=False)
        print(name, len(frame))
    keys = ["Time","SrcDevice","DstDevice","SrcPort","DstPort","Protocol"]
    report = dict(nulls=f.isna().sum().to_dict(), counters_reconciled=True,
                  starts_with_repeated_tuple=int(f.duplicated(keys, keep=False).sum()),
                  durations_exceeding_span=int((f.Duration > f.Time.max()-f.Time.min()).sum()),
                  interior_windows=int(w.Interior.sum()), self_loops=int(f.SrcDevice.eq(f.DstDevice).sum()))
    save(STAT/"feature_validation.json", report)
    print(report)


if __name__ == "__main__":
    main()
