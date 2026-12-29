import argparse
import json
from time import perf_counter

import pandas as pd

from src.common import DATA, ROOT, CFG, manifest, save
from src.graph_stores.base import connect


def load(name, trial=1):
    info = manifest()
    if info["sample_kind"] != "archive":
        raise ValueError("Daily archive required")
    f = pd.read_parquet(DATA/"flow_metadata.parquet")
    out = ROOT/"experiments"/name
    if trial != 1:
        out = out/f"trial_{trial}"
    out.mkdir(exist_ok=True,parents=True)
    log = out/"ingestion.json"
    result = json.loads(log.read_text()) if log.exists() else dict(sample=info["sample_sha256"], stages=[])
    if result["sample"] != info["sample_sha256"]:
        raise ValueError("Use a fresh experiment directory and database for a different sample")
    with connect(name) as db:
        result["schema"] = db.schema()
        print(result["schema"],flush=True)
        before = db.stats()
        if before[1] and not log.exists():
            raise ValueError("Expected a dedicated empty database")
        save(log,result)
        for n in sorted({min(len(f), k) for k in (1000,10000,len(f))}):
            if n <= before[1]:
                continue
            part = f.head(n)
            start = perf_counter()
            batches = db.ingest(part)
            elapsed = perf_counter()-start
            after = db.stats()
            assert after == [len(set(part.SrcDevice)|set(part.DstDevice)),n], after
            row = dict(prefix=n, inserted=n-before[1], new_nodes=after[0]-before[0], devices=after[0],
                       seconds=elapsed, records_s=(n-before[1])/elapsed, batch=CFG["batch_size"])
            print(row,flush=True)
            result["stages"].append(dict(**row, edge_batch_seconds=batches))
            before = after
            save(log,result)
        assert before == [len(set(f.SrcDevice)|set(f.DstDevice)),len(f)]
        replay = []
        for _ in range(CFG["repetitions"]):
            start = perf_counter()
            assert not db.ingest(f)
            replay.append(perf_counter()-start)
            assert db.stats() == before
        result["replay_seconds"] = replay
        save(log,result)
        print("Replay verified",replay)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name",choices=["neo4j","memgraph"])
    parser.add_argument("--trial",type=int,default=1)
    args = parser.parse_args()
    load(args.name,args.trial)
