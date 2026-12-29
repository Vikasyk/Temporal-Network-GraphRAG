import json
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.common import ROOT, BENCH, VIZ, STAT, save, manifest


def describe(values):
    return dict(n=len(values),mean=st.mean(values),median=st.median(values),
                sd=st.stdev(values) if len(values)>1 else None)


def main():
    results,validation,resources,latency,loads,summary = {},{},{},[],[],{}
    for store in ["neo4j","memgraph"]:
        directory = ROOT/"experiments"/store
        def read(key):
            return json.loads((directory/(key+".json")).read_text())
        results[store] = read("results")
        validation[store] = read("validation")
        resources[store] = read("resource")
        latency.append(pd.read_csv(directory/"latency.csv"))
        totals = []
        for trial,path in enumerate([directory/"ingestion.json",*sorted(directory.glob("trial_*/ingestion.json"))],1):
            trial_data = json.loads(path.read_text())
            assert trial_data["sample"]==manifest()["sample_sha256"]
            if "replay_seconds" not in trial_data:
                raise ValueError(f"Incomplete trial {trial}")
            totals.append(sum(stage["seconds"] for stage in trial_data["stages"]))
            for stage in trial_data["stages"]:
                batch_times = stage.pop("edge_batch_seconds")
                loads.append(dict(store=store,trial=trial,**stage,edge_batch_median_s=st.median(batch_times)))
        records = sum(s["inserted"] for s in trial_data["stages"])
        summary[store] = dict(schema=trial_data["schema"], load_seconds=describe(totals),
                records_per_second=describe([records/v for v in totals]), warm_ms={})
    assert results["neo4j"]==results["memgraph"]
    assert validation["neo4j"]==validation["memgraph"]
    validation["identical_answers"] = True
    validation["sha256"] = manifest()["sample_sha256"]
    save(STAT/"query_results.json",results["neo4j"])
    save(STAT/"query_validation.json",validation)
    df = pd.concat(latency)
    warm = df[df.cache=="warm"]
    for (store,key),group in warm.groupby(["store","query"]):
        summary[store]["warm_ms"][key] = describe(group.ms.tolist())
    save(BENCH/"benchmark_summary.json",summary)
    pd.DataFrame(loads).to_csv(BENCH/"ingestion_results.csv",index=False)
    pd.DataFrame(resources.values()).to_csv(BENCH/"resource_usage.csv",index=False)
    df.to_csv(BENCH/"query_latency.csv",index=False)
    comparison = warm.pivot_table(index="query",columns="store",values="ms",aggfunc="median")
    comparison.to_csv(BENCH/"median_latency.csv")
    fig,ax = plt.subplots(figsize=(10,10))
    for col,color in zip(comparison.columns,["#057f83","#cc531a"]):
        ax.scatter(comparison[col],range(len(comparison)),label=col,color=color,s=48)
    ax.set_yticks(range(len(comparison)),[label.replace("_"," ") for label in comparison.index])
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.grid(alpha=.2)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.set_title("Median query latency across three warm runs",loc="left",fontsize=16,weight="bold")
    ax.set_xlabel("Milliseconds including result transfer to Python (log scale)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(VIZ/"graph_store_comparison.png",dpi=145)


if __name__=="__main__":
    main()
