import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.common import DATA, STAT, VIZ, CFG, manifest, save


def chart(name, values, title, unit="Flow starts", kind="bar"):
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    color = "#087e85"
    if kind == "line":
        ax.plot(values.index, values, marker=".", color=color)
        ax.set(xlabel="Window start (dataset seconds)", ylabel=unit, ylim=(0, None))
        ax.ticklabel_format(useOffset=False, style="plain")
    elif kind == "hist":
        ax.hist(values, bins=np.r_[0, np.geomspace(1, max(2, values.max()+1), 32)], color=color)
        ax.set_xscale("symlog", linthresh=1)
        ax.set_yscale("log")
        ax.set(xlabel="Duration (seconds, log scale above 1)", ylabel="Flows (log scale)")
    else:
        s = values.iloc[:11 if name == "missing" else 10][::-1]
        bars = ax.barh(s.index.astype(str), s, color=color, height=.67)
        ax.bar_label(bars, labels=[f"{v:,.2f}" if unit == "GB" else f"{v:,}" for v in s], padding=4)
        ax.set(xlim=(0, max(1, s.max()*1.2)), xlabel=unit)
    ax.set_title(title, loc="left", pad=16, weight="bold", color="#18334b", fontsize=15)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y" if kind != "bar" else "x", alpha=.18)
    ax.set_axisbelow(True)
    info = manifest()
    fig.text(.03, .025, f"LANL 2017   /   {info['filename']}   /   {info['records']:,} sampled rows", color="#44617a")
    fig.tight_layout(rect=(.015,.064,.99,.99))
    fig.savefig(VIZ / (name+".png"), dpi=150)
    plt.close(fig)


def main():
    df = pd.read_parquet(DATA / "available_metadata.parquet")
    quality = json.loads((STAT / "data_quality_report.json").read_text())
    df["Bytes"] = df.SrcBytes + df.DstBytes
    df["Packets"] = df.SrcPackets + df.DstPackets
    stats = df.drop(columns="RecordPosition").describe().T
    summary = dict(quality=quality, types=df.dtypes.astype(str).to_dict(),
                   distributions=json.loads(stats.to_json(orient="index")),
                   zero_duration=int(df.Duration.eq(0).sum()), zero_packets=int(df.Packets.eq(0).sum()),
                   unique_sources=df.SrcDevice.nunique(), unique_destinations=df.DstDevice.nunique(),
                   unique_devices=len(set(df.SrcDevice) | set(df.DstDevice)), protocols=df.Protocol.nunique(),
                   total_bytes=int(df.Bytes.sum()), total_packets=int(df.Packets.sum()),
                   start_range=[int(df.Time.min()), int(df.Time.max())], window_seconds=CFG["window_seconds"])
    for col, name, title in [("Protocol","protocol","Protocol numbers observed"),
                             ("SrcDevice","source","Most active sources"),
                             ("DstDevice","destination","Most active destinations"),
                             ("DstPort","destination_port","Most frequent destination ports"),
                             ("SrcPort","source_port","Most frequent source ports")]:
        freq = df[col].value_counts()
        freq.to_csv(STAT / (name+"_statistics.csv"), header=["Flows"])
        chart(name, freq, title)
    counts = pd.concat([df.SrcDevice.value_counts(), df.DstDevice.value_counts()], axis=1).fillna(0).astype(int)
    counts.to_csv(STAT/"device_statistics.csv", index_label="Device", header=["Outgoing","Incoming"])
    pairs = df.groupby(["SrcDevice","DstDevice"]).agg(Flows=("Time","size"), Bytes=("Bytes","sum"))
    pairs.to_csv(STAT/"pair_statistics.csv")
    pairs.index = [" → ".join(k) for k in pairs.index]
    chart("pairs", pairs.Flows.nlargest(10), "Most frequent directed pairs")
    chart("volume_pairs", pairs.Bytes.nlargest(10)/1e9, "Pairs with the largest bidirectional totals", "GB")
    chart("missing", pd.Series(quality["missing"]), "Missing values by original field", "Missing rows")
    chart("duration", df.Duration, "Distribution of reported flow durations", kind="hist")
    for unit, width in [("window",CFG["window_seconds"]),("hour",3600),("day",86400)]:
        if unit != "window" and df.Time.max()-df.Time.min() < 2*width:
            summary[unit] = "Insufficient coverage for pattern analysis"
            continue
        grouped = df.groupby(df.Time // width * width)
        totals = grouped.agg(Flows=("Time","size"), Bytes=("Bytes","sum"), Packets=("Packets","sum"))
        totals.to_csv(STAT / (unit+"_statistics.csv"))
        assert totals.Bytes.sum() == df.Bytes.sum()
        if unit == "window":
            chart("traffic", totals.Bytes / 1e9, "Bytes assigned to flow start windows", "GB", "line")
            chart("frequency", totals.Flows, "Flow starts by time window", kind="line")
    save(STAT/"eda_summary.json", summary)
    print({k:v for k,v in summary.items() if not isinstance(v,dict)})


if __name__ == "__main__":
    main()
