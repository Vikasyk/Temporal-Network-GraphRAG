import argparse
import json
import platform
import time
import subprocess

import pandas as pd
import psutil

from src.common import CFG, DATA, ROOT, STAT, save, manifest
from src.evaluation.reference import reference
from src.graph_stores.base import connect


def server_stats(data, name):
    if not data.exists():
        return {}
    def wsl(*args):
        return subprocess.check_output(["wsl","-d","Ubuntu","--",*args],text=True).strip()
    size = int(wsl("du","-sb",data.relative_to(ROOT).as_posix()).split()[0])
    pid = (ROOT/".runtime"/("mg.pid" if name=="memgraph" else "neo/run/neo4j.pid")).read_text().strip()
    stats = wsl("ps","-p",pid,"-o","comm=,rss=,cputimes=")
    return dict(local_live_data_bytes=size, process=stats.split()[0],
                server_rss_kib=int(stats.split()[1]), server_lifetime_cpu_s=int(stats.split()[2]))


def measure(name):
    directory = ROOT/"experiments"/name
    info = manifest()
    assert info["sample_kind"] == "archive"
    assert json.loads((directory/"ingestion.json").read_text())["sample"] == info["sample_sha256"]
    f = pd.read_parquet(DATA/"flow_metadata.parquet")
    params,answers = reference(f)
    queries = sorted((ROOT/"queries"/name).glob("*.cypher"))
    assert len(queries)==len(answers)==24
    results, checks, times = {},{},[]
    with connect(name) as db:
        for i,(file,expected) in enumerate(zip(queries,answers),1):
            if expected is None:
                checks[file.stem] = "Insufficient interior windows"
                continue
            query = file.read_text()
            start = time.perf_counter()
            actual = db.run(query, **params)
            ms = 1000*(time.perf_counter()-start)
            if actual != expected:
                print(file.stem, len(actual),len(expected),actual[:2],expected[:2])
                raise ValueError(f"{file.stem} disagrees with Pandas")
            checks[file.stem] = True
            results[file.stem] = actual
            print(file.stem,len(actual),flush=True)
            times.append(dict(store=name,query=file.stem,trial=0,cache="first_observed",ms=ms))
        save(directory/"validation.json",checks)
        save(directory/"results.json",dict(parameters=params,answers=results))
        proc = psutil.Process()
        cpu = sum(proc.cpu_times()[:2])
        clock = time.perf_counter()
        for trial in range(1,CFG["repetitions"]+1):
            for file in queries:
                if file.stem not in results:
                    continue
                query = file.read_text()
                start = time.perf_counter()
                actual = db.run(query, **params)
                ms = 1000*(time.perf_counter()-start)
                if actual != results[file.stem]:
                    raise ValueError(f"Unstable results for {file.stem}")
                times.append(dict(store=name,query=file.stem,trial=trial,cache="warm",ms=ms))
        duration = time.perf_counter()-clock
        data = ROOT/".runtime"/("mg-main" if name=="memgraph" else "neo/data")
        save(directory/"resource.json", dict(store=name,os=platform.platform(),cpu=platform.processor(),
             threads=psutil.cpu_count(),ram_bytes=psutil.virtual_memory().total,python=platform.python_version(),
             client_rss=proc.memory_info().rss,client_cpu_one_core_pct=100*(sum(proc.cpu_times()[:2])-cpu)/duration,
             **server_stats(data,name)))
        pd.DataFrame(times).to_csv(directory/"latency.csv",index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name",choices=["neo4j","memgraph"])
    measure(parser.parse_args().name)
