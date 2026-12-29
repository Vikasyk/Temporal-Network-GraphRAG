# Two property graph stores for M1

Both stores satisfied this experiment's data and query contract. Keep Neo4j as the specified primary candidate and Memgraph as the second candidate. A larger chronological workload, an isolation study and persistence tests under failure are still needed for deployment decisions.

| Decision | Neo4j Community | Memgraph Community |
|---|---|---|
| Pinned software | 5.26.35 LTS and Temurin JRE 21.0.13.1 | 3.14.0 x86-64 Linux DEB |
| Release check | [Release notes](https://neo4j.com/release-notes/database/) listed 2026.11.0 on the current line and 5.26.35 on 5.26. | [GitHub release](https://github.com/memgraph/memgraph/releases/tag/v3.14.0) confirmed the tested tag. [Download documentation](https://memgraph.com/docs/database/getting-started/install-memgraph/direct-download-links) also lists 3.15.0. |
| Licence | [GPLv3 Community](https://github.com/neo4j/neo4j) | [Business Source License 1.1 Community](https://memgraph.com/docs/database/getting-started/community-and-enterprise). Check terms before changing deployment scope. |
| Host | [Requirements](https://neo4j.com/docs/operations-manual/current/installation/requirements/) give 2 GB memory and 10 GB disk minimum for a small single host. Pilot used a 256–512 MiB heap and 128 MiB page cache. | [Linux](https://memgraph.com/docs/database/getting-started/install-memgraph/linux) and [WSL guidance](https://memgraph.com/docs/database/getting-started/install-memgraph/wsl). Tested on Ubuntu 26.04 x86-64 with libpython3.14. In-memory transactional storage, explicit 1,400 MiB engine setting. No universal hardware minimum assumed. |
| Access | [Neo4j Python driver](https://neo4j.com/docs/python-manual/current/install/), local Bolt 7687 | [Python guide](https://memgraph.com/docs/database/client-libraries/python), local Bolt 7688 |
| Key | DeviceID uniqueness backed by range index | DeviceID uniqueness plus explicit label-property index |
| Persistence | Native database and transaction logs | Native snapshots and write-ahead log |

The runtime test used the same Python driver 5.28.2 against both servers. The [Compose file](../docker-compose.yml) mirrors the versions and limits each container to 2 GiB. It was parsed as YAML only. The local runs used isolated native binaries on WSL2 with a Windows client. Credentials came from an ignored environment file. Keep the loopback-only interfaces private. No enterprise extensions were used.

## Experimental protocol

Windows 11 build 26300, Intel family 6 model 142, eight logical CPUs, 8,367,099,904 bytes usable RAM. WSL2 reported about 3.7 GiB RAM. Files were on D: via the Windows mount. One server ran at a time. Each of three fresh stores per engine loaded the same immutable prefix to 1,000, 10,000 and 100,000 using 500-row batches. The second stage added 9,000 and the third 90,000. Endpoint counts at those checkpoints were 229, 1,471 and 4,699.

Elapsed times include existing-key reads, Python row conversion, node merges and acknowledged edge writes. Startup, schema, validation and three no-op replays after each load are excluded. The same application-side single writer prevents re-insertion of known IDs. No unique relationship constraint or per-edge index was added. Replays are recorded in each trial JSON. No-op loads are different from fresh ingestions.

| Engine | Trial 1 s | Trial 2 s | Trial 3 s | Mean ± sample SD s | Median s | Median reports/s |
|---|---:|---:|---:|---:|---:|---:|
| Neo4j | 31.14 | 35.74 | 58.40 | 41.76 ± 14.59 | 35.74 | 2,798 |
| Memgraph | 21.21 | 26.63 | 24.48 | 24.11 ± 2.73 | 24.48 | 4,084 |

## Query evaluation

One primary store per engine served the query trials. The first recorded execution checked every ordered row against independent Pandas calculations. Three subsequent warm passes included network round-trip, database execution and client materialization. The first observation is **not a cold-cache measurement**. Memgraph ran an earlier validation pass before a file-stat error was corrected. Neither OS caches nor engine caches were flushed. Both engines and query order were fixed. Background activity, WSL scheduling, JIT compilation and memory pressure remain possible confounders.

| Query | Neo4j median ms | Memgraph median ms |
|---|---:|---:|
| Count devices | 4.54 | 2.39 |
| Count reports | 3.95 | 12.30 |
| Device lookup | 4.26 | 2.51 |
| Top pairs by report count | 86.93 | 72.02 |
| Direct outgoing neighbours | 4.55 | 1.84 |
| Two hops | 4.49 | 1.60 |
| Three hops | 4.82 | 1.77 |
| One minute of IDs | 170.60 | 143.56 |
| Underlying aggregate evidence | 26.39 | 21.53 |

Memgraph had lower observed median load time and lower latency for most selected queries. Counting all reports was faster on Neo4j. This is a small, fixed-parameter pilot. The high spread in Neo4j load time and different memory architectures argue for randomized, isolated trials with matched persistence settings and independently sampled workloads before ranking engines.

The [resource snapshot](../outputs/benchmarks/resource_usage.csv) records server RSS of 769,796 KiB and 137,940 KiB, respectively, for Neo4j and Memgraph. The live data directories held 541,065,286 and 184,962,973 apparent bytes. These include different logs and snapshot states and exclude runtime binaries. Process RSS is sampled after the queries, not peak consumption. The Neo4j launcher is excluded. CPU percentage refers to Python during warm runs, normalized to one core. The server CPU field is cumulative seconds since launch and includes startup and ingestion.

![Latency for every checked query](../outputs/visualizations/graph_store_comparison.png)

[Raw stage results](../outputs/benchmarks/ingestion_results.csv) · [Raw query observations](../outputs/benchmarks/query_latency.csv) · [Means, medians and dispersion](../outputs/benchmarks/benchmark_summary.json) · [Parameterized answers](../outputs/statistics/query_results.json) · [Validation](../outputs/statistics/query_validation.json)
