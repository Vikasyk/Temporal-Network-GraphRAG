# Temporal GraphRAG for network traffic metadata

**Milestone 1 · LANL 2017 day 02 · 100,000 real flow reports**

Start with the [research report](docs/milestone_1_report.md), [completion checklist](docs/milestone_checklist.md) or [execution log](PROGRESS.md). The local [interactive evidence subgraph](outputs/graphs/network_visualization.html), [notebooks](notebooks/) and [benchmark results](outputs/benchmarks/) are ready to inspect. No running service is needed to read them.

The pipeline produces typed metadata, aligned temporal aggregates, NetworkX graphs, two persistent property graphs and 24 checked query results. Full GraphRAG, models, external lookups and live updates remain future work. Repeated reports can describe persistent communications. See [interpretation limits](docs/derived_metadata.md).

## Open the project

This repository includes the [processed study tables](data/processed/), both GraphML exports, the executed notebooks and the recorded experiments. For the [HTML report](docs/milestone_1_report.html) and interactive graph, open the files locally after cloning so relative links resolve.

On a new machine, clone the repository and follow **Fresh environment and data** below before running the offline checks.

```powershell
git clone https://github.com/Vikasyk/Temporal-Network-GraphRAG.git
Set-Location Temporal-Network-GraphRAG
```

Use VS Code in this folder. Choose `.venv\Scripts\python.exe` as both Python interpreter and notebook kernel. The environment was built with 64-bit Python 3.12.10. PowerShell examples assume the repository root.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip check
& $py -m pytest -q -k "not test_live"
```

The last command validates completed local evidence. To run unit tests alone before acquiring data, use `& $py -m pytest tests/test_pipeline.py -k "not real_lineage and not saved_graphml"`. Use a fresh working copy or archive previous outputs before reproducing a different experiment. Generated paths are reused. The report describes the supplied run.

## Fresh environment and data

```powershell
& "$HOME\AppData\Local\Programs\Python\Python312\python.exe" -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
& $py -m pip check
```

The original CSV is excluded from Git. The included Parquet sample preserves the eleven text fields in order. For this snapshot, the following PowerShell block restores the CSV locally, checks its SHA-256 against the [manifest](outputs/statistics/dataset_manifest.json) and leaves any existing CSV untouched. The offline lineage test uses that file.

```powershell
@'
import hashlib
from pathlib import Path
import pandas as pd
from src.common import DATA, RAW, manifest

info = manifest()
table = pd.read_parquet(DATA / "network_sample.parquet", columns=info["columns"])
csv = table.to_csv(index=False, header=False, lineterminator="\n").encode("utf-8")
path = RAW / info["raw"]
if hashlib.sha256(csv).hexdigest() != info["sample_sha256"]:
    raise ValueError("The table does not match the original sample")
if not path.exists():
    with path.open("xb") as output:
        output.write(csv)
if path.read_bytes() != csv:
    raise ValueError("An existing local CSV differs from the recorded sample")
print("Verified", path)
'@ | & $py -
& $py -m pytest -q -k "not test_live"
```

For an independent acquisition, register at [LANL](https://csr.lanl.gov/data/2017/) and use a private daily file URL. The access path is a credential. Keep it out of scripts, notebooks, logs and Git. From PowerShell 7, for a new acquisition only:

```powershell
$env:LANL_FILE_URL = Read-Host -MaskInput 'Registered day-02 .bz2 URL'
try { & $py -m scripts.download_dataset --records 100000 }
finally { Remove-Item Env:LANL_FILE_URL }
```

Alternatively run `& $py -m scripts.download_dataset --local 'D:\path\netflow_day-02.bz2' --records 100000` with an authorized archive. The optional public example mode is for debugging in a separate working copy. A manifest for examples is barred from database experiments. The run here used 1,638,400 compressed bytes. An unknown uncompressed archive size is reported as null. [Configuration](configs/config.yaml) sets prefix, window, batch and sampling limits. Use 10,000 for debugging. Before a million-row run, assess memory and approve any larger transfer. A capped reader fails if the compressed prefix cannot deliver the requested count.

## Rebuild the offline analysis

```powershell
& $py -m scripts.run_preprocessing
& $py -m scripts.run_eda
& $py -m scripts.derive
& $py -m scripts.build_graph
& $py -m scripts.visualize
```

Check each command before advancing. Quality checks precede EDA so invalid counters cannot enter descriptive results. Inspect [rejections](outputs/statistics/rejected_records.csv), [statistics](outputs/statistics/), [Parquet tables](data/processed/) and [graphs](outputs/graphs/). Run scripts via `-m` from the root.

## Database runs

The measurements used Ubuntu WSL2. The original machine retains the stopped databases in .runtime and their credentials in .env. Neither is part of the clone. To collect new timings, first preserve the supplied experiments directory separately so the loader can create fresh logs. For a new setup only, generate independent passwords locally using the following exclusive-create command.

```powershell
& $py -c "from pathlib import Path; import secrets; Path('.env').open('x', newline='').write('NEO4J_PASSWORD='+secrets.token_hex(20)+'\nMEMGRAPH_USER=research\nMEMGRAPH_PASSWORD='+secrets.token_hex(20)+'\n')"
```

Keep the env file in simple LF-terminated KEY=value format, with trusted alphanumeric values only. The WSL script reads it as shell assignments. Use a dedicated single-writer database for each engine and sample. No commands clear existing databases.

### WSL2 reproduction

The [setup helper](scripts/prepare_wsl.sh) expects three predownloaded files in a new .runtime directory. The approved run used [Memgraph 3.14.0 x86-64 DEB](https://download.memgraph.com/memgraph/v3.14.0/x86_64-deb/memgraph_3.14.0-1_amd64.deb) as mg.deb, [Neo4j Community 5.26.35](https://dist.neo4j.org/neo4j-community-5.26.35-unix.tar.gz) as neo.tgz and [Temurin 21 Linux x64 JRE](https://adoptium.net/temurin/releases/?version=21) build 21.0.13.1+2 as java.tgz. Unpack once with `wsl -d Ubuntu -- bash scripts/prepare_wsl.sh`. The existing project is already prepared. This runtime targets Ubuntu 26.04 x86-64 with Python 3.14 shared libraries.

1. In terminal A start one store with `wsl -d Ubuntu -- bash scripts/local_db.sh memgraph`. For Neo4j use `neo4j` in place of `memgraph`. Wait for the server to be ready.
2. In terminal B run the following for that engine. The first command loads a fresh dedicated database. Existing stores replay without adding the same observations. To inspect a preserved database without replacing timing observations, run only the test lines.
3. Stop with `wsl -d Ubuntu -- bash scripts/stop_local.sh memgraph` or the corresponding Neo4j command, then repeat for the other store.

```powershell
$py = '.\.venv\Scripts\python.exe'
$store = 'memgraph'
& $py -m scripts.load_store $store
& $py -m scripts.run_benchmarks $store
$env:M1_LIVE = $store
& $py -m pytest tests/test_stores.py -k $store -q
Remove-Item Env:M1_LIVE
```

For a fresh WSL setup, after both primary runs and shutdown, `.\scripts\repeat_loads.ps1` adds trials 2 and 3. It refuses to reuse their directories. On this machine these trials are already saved. Run `& $py -m scripts.compare` to verify equality and regenerate the summaries. Use `& $py -m jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb` with the virtual environment on PATH to refresh all four notebooks. Live tests run separately from the offline suite to keep only one store resident.

### Docker Compose option

Docker Desktop was absent. The supplied configuration has static validation only. Use a separate fresh working copy for containers, without .runtime or earlier experiments. Set the credentials first. The Compose services have distinct localhost ports, health checks and persistent volumes. Start a single service at a time. Use the same Python load, benchmark and live test commands.

```powershell
docker compose config --quiet
docker compose up -d --wait memgraph
docker compose stop memgraph
docker compose up -d --wait neo4j
docker compose stop neo4j
docker compose down
```

Run the Python commands between startup and shutdown. The WSL-specific resource sampler does not collect native process data for a fresh container setup. Use Docker statistics separately. Never mix multiple experiment campaigns in a single experiments directory.

## Repository guide

- [Metadata definitions](docs/data_dictionary.md), [formulas](docs/derived_metadata.md), [graph design](docs/knowledge_graph_schema.md) and [architecture](docs/architecture.md) specify the data contract.
- [Dataset options](research/dataset_comparison.md), [survey](research/literature_survey.md), [research questions](research/research_gap.md) and [store comparison](research/graph_store_comparison.md) give the rationale and evidence.
- [Cypher](queries/), [Python modules](src/), [entry points](scripts/) and [tests](tests/) contain the implementation.
- The study snapshot contains anonymized LANL records in the processed tables, notebooks and graph files. Raw downloads, runtime binaries, credentials and database directories stay local. The [LANL dataset page](https://csr.lanl.gov/data/2017/) provides the source citation and CC0 notice.
