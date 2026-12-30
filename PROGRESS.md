# Milestone 1 work log

**Current status** — Prototype and evidence complete against the supplied brief. Separate official statement pending. See [report](docs/milestone_1_report.md), [checklist](docs/milestone_checklist.md) and [reproduction steps](README.md).

## 1 · Inspection and implementation plan

D:\DRDO was empty. Reviewed the supplied statement and milestones and all 17 slides' text and notes. No separate official statement located. The pasted scope controls duplicate retention, model exclusions and reference data planning. The deck's novelty claims remain hypotheses.

PowerShell inventory (Get-ChildItem, py -0p, Get-PSDrive, Get-CimInstance, Get-NetTCPConnection, wsl --list --verbose, docker version) found Windows 11 Home build 26300, 8 logical CPUs, 7.79 GiB usable RAM with ~1.13 GiB available, 105 GiB free on D:. Python defaults to 3.9.13, also found 3.12.10. Docker CLI and Desktop missing. Ubuntu WSL2 present. Ports 7474/7687/7688 had no listeners. Initial sandbox CIM and port reads failed, verified outside sandbox.

1. Isolate dependencies and lock the environment. Verify official dataset definitions and permissions. Review primary literature throughout.
2. Cap acquisition, preserve raw evidence and audit quality. Validate EDA totals, then derive flow, endpoint, pair and time tables.
3. Build both graphs independently, measure costs, reconcile counts and generate small views.
4. Implement one query contract and two backends. Verify against Pandas before timing, use isolated runs and avoid concurrent loads.
5. Run tests, verify notebooks, write research synthesis, plans, report and checklist. Record unavailable evidence separately.

At setup, LANL day 02 HEAD returned HTTP 401. Access was subsequently authorized and obtained.

## 2 · Environment and acquisition

Created .venv using Python312/python.exe -m venv .venv. pip install --only-binary=:all: -r requirements.in used cached large wheels and PyPI after sandbox DNS failure. pip freeze > requirements.txt locks the resolved environment. Verified LANL's public page and extracted its 9-line example with python -m scripts.download_dataset --page lanl.html for debugging only. User authorized LANL registration, bounded streaming and local database binaries. No contact details or access token persisted in the project. Preparing WSL2 fallback because Docker is absent.

## 3 · Real data received

LANL returned 200 after retrying the registration using urllib. scripts.download_dataset.acquire(100000) read 1,638,400 compressed bytes of day 02 (1,077,270,484 bytes per server), retained 7,450,774 CSV bytes. Manifest records SHA-256 and date. Full uncompressed size unknown. No header. python -m scripts.run_preprocessing accepted 100,000/100,000, retained 95 potential repeats, starts 118781–120440. The nine examples are excluded from experiments. Native binaries unpacked in .runtime, addressing WSL loader dependencies.

## 4 · EDA and derived features

python -m scripts.run_eda generated 11 charts plus CSVs and JSON. python -m scripts.derive reconciled all counts and directional totals. 4,699 devices, 5,646 ordered pairs, 7,471 pair windows, 29 time bins. 98,863 durations exceed the observed start span. No throughput or unique volume inference. Null rates for 329 zero durations. 1,627 self-loops require deduplication for per-device frequency only. Local WSL binaries use project-only libraries and loopback.

## 5 · Graph and persistence

python -m scripts.build_graph emitted GraphML for 100,000 and 7,471 edges. Counts and counters agree. Projection has 140 weak components. python -m scripts.visualize created bounded views. DB packages obtained from vendor URLs in README and unpacked under .runtime. Docker missing. Memgraph 3.14.0 used existing libpython3.14 via a project symlink. Initial default rejected edge properties after 229 device nodes, restarted in a fresh data directory with explicit storage flag. python -m scripts.load_store memgraph at 1k/10k/100k and 3 replays succeeded. All 24 comparisons passed. Windows stat on a WSL link failed, replaced it with WSL du and reran scripts.run_benchmarks memgraph. Live Pytest passed. Stopped Memgraph. Neo4j 5.26.35 initially used an IPv4-mapped IPv6 socket invisible from Windows, fixed with java.net.preferIPv4Stack. Changed initial password locally and corrected the launcher to test for the system database rather than an empty parent.

## 6 · Store and query evaluation

Neo4j and Memgraph each stored 4,699 nodes and 100,000 events. Both scripts.run_benchmarks runs matched independent Pandas results on 24 queries. scripts.repeat_loads.ps1 ran two further loads per store into isolated directories, each with three retries using the same flow IDs. scripts.compare checked cross-engine equality and produced latency, resource and load tables. Median staged load times 35.74 s Neo4j and 24.48 s Memgraph. Not randomized. Servers stopped with their data retained. YAML parsed, Docker engine absent.

## 7 · Tests and documentation

Pytest offline suite passed 18 cases, including both full GraphML exports, plus one live integration test for each backend, run separately. Wrote a targeted survey of 23 works, comparison of four datasets, candidate research questions and M2 planning. Four notebooks are under execution and review. Official standalone problem statement still pending.

## 8 · Delivery verification

python -m jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb ran all four notebooks. Local kernels warned about the sandbox profile permissions and transport. Each saved code cell has an execution count and no error output. python -m pytest -q -k "not test_live" passed 22 offline tests. The narrower selector corrected an earlier "-k not live" that also excluded test_delivery.py by substring. Each engine-specific live test also passed during its separate server run. The combined transcript is outputs/statistics/test_results.txt.

python -m scripts.render_report generated the HTML reading copy and checked local links. git init -b main created a local repository. git check-ignore confirmed that .env, the virtual environment, database directories and source data are excluded. No commit or publication was made. The initial public page now resides under data/raw/lanl.html. Data in the report comes exclusively from the authorized day-02 archive prefix.

The local project contains the analysis, all measurements, notebooks, model diagrams and research documents. Both project servers are stopped. No long-period or real-time claim is supported. Remaining items are exact reconciliation with the standalone official statement when received and a Docker deployment check on a machine running Docker. M2 implementation has not started.

## 9 · GitHub handoff

Prepared the M1 snapshot for the requested private repository, Vikasyk/Temporal-Network-GraphRAG. The snapshot includes the seven processed Parquet tables, both GraphML files, the HTML report and interactive graph, statistics, charts, tests and per-store experiments. Raw downloads, local database directories, private credentials and Python environments stay on the development machine. Verified that exporting the original text fields from Parquet reproduces the recorded CSV SHA-256.

## 10 · Offline graph rendering fix

Reproduced an empty network_visualization.html in Edge. A text cleanup had split two U+0085 characters inside a vis-network string literal. The generator now safely escapes those characters, removes external Bootstrap requests and embeds the static graph until the first successful interactive draw. The display covers one complete component with 13 devices, 12 links and 31 reports. Offline Edge checks passed at 1160 and 390 pixels with zoom and fit, and at 1024 pixels without JavaScript. A new regression test compares the embedded image and link counters with the study files. The follow-up offline suite passed 23 tests with the two live store cases deselected. Original benchmark and live test records are unchanged.
