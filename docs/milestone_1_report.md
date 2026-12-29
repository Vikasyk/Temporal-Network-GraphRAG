# GraphRAG for contextual analysis of network traffic metadata

**Milestone 1 research report · T0 + 3 months · RVCE, Bengaluru · 29 December 2026**

[Reproduction guide](../README.md) · [Requirement checklist](milestone_checklist.md) · [Execution history](../PROGRESS.md)

## 1. Abstract

A prototype converted 100,000 real LANL flow reports into a directed graph of 4,699 endpoint identifiers. A second representation compressed the observations into 7,471 pair-minute edges while retaining a join to every source row. Neo4j and Memgraph returned identical answers on 24 queries checked against independent Pandas calculations. An aggregate selected for inspection resolved to 643 distinct source positions.

The experiment establishes that a structured, time-indexed evidence graph is feasible on this machine. The sample spans only 1,659 seconds of start times. Most reported durations exceed that span. This limits interpretation of traffic volume and prevents conclusions about sustained behaviour, intrusion, community quality or future GraphRAG answer accuracy.

## 2. Introduction

A flow report links two endpoint identifiers and contains counters for both directions. A list of reports answers row-specific questions. Investigating which endpoints are related across reports also requires identity, time, direction and a way to check each claim. We preserve those attributes before introducing a language model.

## 3. Problem statement

The design question is whether an analyst can move between a network-wide aggregate and the records that support it, using structured fields directly. For instance, a high-volume pair might reflect many independent connections, multiple reports of one persistent connection or a combination. A useful system must expose the underlying records and distinguish what the evidence can establish.

## 4. Research objectives

1. Verify source semantics and define stable evidence keys.
2. Preserve endpoint roles, counter directions and time in two graph resolutions.
3. Validate direct, indirect, temporal and provenance queries independently.
4. Measure preliminary resource and latency trade-offs under the same workload.

## 5. Milestone requirements and status

The supplied M1 scope calls for a literature survey, dataset identification and generation planning, available and derived metadata identification, plans for extraction and graph construction, and at least two candidate stores. The implementation adds a working proof of concept. The [crosswalk](milestone_checklist.md) links each item to evidence. A separately issued official statement was announced but has not been received, so formal reconciliation is open.

## 6. Proposed architecture over 24 months

```text
M1  Structured reports → quality checks → metadata → temporal graphs
                                                        ↓
    Reference answers ← paired Cypher queries ← two graph stores
                                                        ↓
M2  Controlled ingestion → approved enrichment → versioned updates
                                                        ↓
M3  Community algorithms → summaries → retrieval → grounded reasoning
                                                        ↓
M4  Agent integration → cluster evaluation against a single node
```

The [architecture](architecture.md) separates the present evidence store from future model and streaming components. No vector index, embeddings, LLM, community pipeline, agent or external enrichment was used.

## 7. Literature survey

The [23-work review](../research/literature_survey.md) starts with Edge et al., Lo et al. and Zhang et al. Global summarization studies evaluate broad coverage of text. Flow graph classifiers evaluate labels. Alert correlation combines contextual data and retrieval. The evidence unit here is a line of a structured release. Correctly retrieving its edges is a prerequisite for later evaluation of generated answers.

## 8. Research gaps

A candidate contribution is a joint evaluation of temporal freshness, exact evidence coverage and update cost for structured flows. Incremental retrieval and dynamic graphs have substantial prior work. The [research questions](../research/research_gap.md) specify comparators and outcomes that would weaken each hypothesis. No superiority or novelty claim follows from this pilot.

## 9. Dataset selection

[LANL 2017](https://csr.lanl.gov/data/2017/) offers an operational network with de-identified endpoints and per-side counters. The [comparison](../research/dataset_comparison.md) distinguishes this objective from scenario-labelled CIC-IDS2017, UNSW-NB15 and CTU-13. Only LANL supplied experimental records.

After authorized access, the reader consumed 1,638,400 compressed bytes from netflow_day-02.bz2, whose reported archive size is 1,077,270,484 bytes. It retained the first 100,000 complete headerless lines, 7,450,774 bytes. The [manifest](../outputs/statistics/dataset_manifest.json) binds the prefix to the source, checksum, timestamp and position convention. The full expanded file size remains unverified. Nine public example records were used only for debugging.

## 10. Dataset generation plan

Extend sampling to separated, complete windows from multiple authorized daily partitions. Retain acquisition order and document gaps. Separately, use an authorized lab with endpoint logs, an independent traffic collector and pseudonymized identities to quantify how stitching, sensor placement and timeouts change derived evidence. The [plan](dataset_generation_plan.md) specifies chronology, privacy, storage and replay controls.

## 11. Preprocessing

```text
Range-limited bzip2 reader → exact CSV prefix → checksum and line IDs
                                                   ↓
                                  eleven-field validation
                                     ↙               ↘
                         rejection log                typed Parquet
                                                           ↓
                                      EDA → feature tables → graph checks
```

The reader detected no header. It keeps source order and text values separately. The validator checks width, nonempty endpoints, port syntax, numeric ranges and time bounds. All 100,000 records passed. There were 95 additional rows identical to an earlier row on the eleven original fields. Their source positions differ. All remain available for analysis.

## 12. Exploratory results

| Measure | Observation |
|---|---:|
| Distinct source / destination identifiers | 3,855 / 1,053 |
| Union of endpoint identifiers | 4,699 |
| Ordered pairs including loops | 5,646 |
| Start coordinates | 118781–120440 s |
| Duration minimum / median / maximum | 0 / 536,643 / 7,655,151 s |
| Duration mean / sample SD | 1,362,065.87 / 1,861,388.50 s |
| Zero duration / zero total packets | 329 / 0 |
| Sum of both byte counters | 94,126,859,365,798 B |
| Sum of both packet counters | 434,263,565,198 packets |

Protocol numbers 17, 6 and 1 account for 58,870, 37,151 and 3,979 records. The most common destination tokens were 443, Port41101 and 5060. Comp107130 was the reported source on 10,178 rows. Comp141988 was the destination on 20,879. These are counts of reports. LANL combines some service identities and infers direction using port heuristics.

![Distribution of recorded protocol numbers](../outputs/visualizations/protocol.png)

![Flow starts in aligned minutes](../outputs/visualizations/frequency.png)

The last partial bin contains 56,630 rows. Of all reports, 98,863 last longer than the observed start-time span. A total of 92,757 rows belong to repeated start-time and five-tuple groups. The [LANL methods chapter, §2](https://arxiv.org/pdf/1708.07518) describes periodic reporting of active flows. For example, lines 16961–16963 share endpoints and start 120029, with increasing durations and counters. Multiple interpretations remain possible. The sums cannot be treated as unique transfers or measured throughput during these 27 minutes and 39 seconds.

![Recorded volume by ordered pair](../outputs/visualizations/volume_pairs.png)

Further evidence includes [duration](../outputs/visualizations/duration.png), [source](../outputs/visualizations/source.png), [destination](../outputs/visualizations/destination.png), [destination ports](../outputs/visualizations/destination_port.png), [source ports](../outputs/visualizations/source_port.png), [pair counts](../outputs/visualizations/pairs.png), [missing fields](../outputs/visualizations/missing.png), [volume over start time](../outputs/visualizations/traffic.png) and [statistics](../outputs/statistics/eda_summary.json).

## 13. Available metadata

| Source fields | Representation | Role |
|---|---|---|
| Time, Duration | integer seconds | Start coordinate and length |
| SrcDevice, DstDevice | exact strings | Endpoint keys |
| Protocol | integer | Grouping code |
| SrcPort, DstPort | strings | Preserve opaque values and leading zeros |
| SrcPackets, DstPackets | nonnegative integers | Directional packet counts |
| SrcBytes, DstBytes | nonnegative integers | Directional byte counts |

The [dictionary](data_dictionary.md) supplies valid values, raw examples, missing rules and graph mappings. Row 1 reports zero source bytes and 1,042,329,018 destination bytes. Counting all bytes against the source as sender would invert the interpretation of this observation.

## 14. Derived metadata

For report i, Bᵢ = SrcBytesᵢ + DstBytesᵢ and Pᵢ = SrcPacketsᵢ + DstPacketsᵢ. The respective rates divide by duration in seconds. Mean packet size is Bᵢ/Pᵢ. Source-to-destination ratios divide each source counter by its counterpart. There are 329 undefined rates of each kind and 60,844 undefined ratios of each kind. No artificial zeros were introduced.

The endpoint table accounts for both roles. The 1,627 self-loop reports count once each for device activity. The [complete formulas](derived_metadata.md) cover ordered pairs, intervals and the graph projection. Global outgoing and incoming counts each equal 100,000. Sent and received sums each reconcile to the original recorded totals.

## 15. Metadata extraction pipeline

The raw, validated, derived flow, device, ordered pair, pair-window and temporal tables are [seven Parquet datasets](../data/processed/). The evidence key combines release, original filename and physical position. Validate the prefix checksum before following that key. The [feature checks](../outputs/statistics/feature_validation.json) and [four notebooks](../notebooks/) expose intermediate values for review.

## 16. Future references and enrichment

The [future plan](future_enrichment_plan.md) describes separately versioned registries and approved lab inventories. Application would require namespace compatibility, an effective date and documented confidence. No outside service was used to infer a role, identity, protocol meaning or threat label from these records.

## 17. Domain-specific graph

```text
(Device: SrcDevice) ── COMMUNICATES_WITH ──▶ (Device: DstDevice)
                       FlowID and position
                       Time, Duration, Protocol, ports
                       Both directional counters and derived measures
```

The direct relation supports parallel observations in a single hop. An event-node alternative would make annotation easier but introduce another vertex for every report and double the number of links along a path. The [design record](knowledge_graph_schema.md) discusses NetworkFlow, Protocol and TimeWindow entities and future extensions.

![Small connected component with directed reports](../outputs/graphs/network_visualization.png)

[Interactive graph](../outputs/graphs/network_visualization.html) · [Device-centred view](../outputs/graphs/device_centre.png) · [High-activity endpoints](../outputs/graphs/high_activity.png) · [Weighted links](../outputs/graphs/weighted.png)

## 18. Temporal construction

For width w = 60 seconds, the key is (source, destination, w × floor(Time / w)). A half-open bin includes its lower boundary. There are 29 observed bins and 27 interior bins. Deviations compare a value with the preceding three interior bins. The first and last bins cannot provide complete intervals. A first appearance is local to this sample.

Queries compared [119580,119640) with [119640,119700). Counts changed from 1,432 to 1,330. The second interval contained 180 pairs absent from all earlier sampled starts. This does not show they were new to LANL. [Earlier snapshot](../outputs/graphs/snapshot_120300.png) and [later snapshot](../outputs/graphs/snapshot_120360.png) share positions for selected high-count links in two later interior bins.

## 19. Comparing graph resolutions

| Measurement | Flow multigraph | Pair-minute multigraph |
|---|---:|---:|
| Nodes | 4,699 | 4,699 |
| Directed edges | 100,000 | 7,471 |
| Build time, one run | 1.093 s | 0.178 s |
| Process RSS change | 93,536,256 B | 1,089,536 B |
| GraphML size | 74,477,926 B | 4,004,712 B |
| Median outgoing-byte query, 11 calls | 4.538 ms | 0.068 ms |
| Evidence | Direct FlowID | Ordered pair and window join |

Both queries returned 40,840,789,249 recorded bytes for outgoing reports of Comp107130. The second projection has 92.529% fewer edges. It requires the evidence table for partial windows and per-flow details. Build times exclude preprocessing, aggregation and serialization. RSS changes are sequential differences and can reflect allocator reuse. They cannot estimate independent peak memory. [Measurement record](../outputs/statistics/graph_statistics.json) · [Flow GraphML](../outputs/graphs/flow_graph.graphml) · [Aggregate GraphML](../outputs/graphs/aggregated_graph.graphml)

The daily-prefix projection contains 140 weak components, the largest with 3,963 endpoints, and 4,629 strong components. Comp186884 has 2,301 distinct inbound arcs and the highest count-weighted PageRank, about 0.2973. Such concentration reflects this projection and sample. It carries no threat interpretation. [Device-level graph metrics](../outputs/statistics/graph_metrics.csv) include betweenness estimated with 64 seeded sources.

## 20. Graph store identification

Both candidates passed a shared Bolt/Cypher workload. The [store study](../research/graph_store_comparison.md) documents licences, hardware, version selection and resource accounting. The machine had Windows 11, eight logical CPUs and 7.79 GiB usable RAM. Docker Desktop was absent, so the actual runs used Ubuntu 26.04 on WSL2. Docker Compose was checked statically only.

## 21. Neo4j implementation

Neo4j Community 5.26.35 ran on Java 21 with loopback Bolt port 7687. A uniqueness constraint supplies an index for DeviceID. A single Python writer merged endpoint keys and created missing flow edges. A 512 MiB maximum heap and 128 MiB page cache limited resource use. Local data and transaction logs persist after shutdown.

## 22. Memgraph implementation

Memgraph 3.14.0 used port 7688, an explicit DeviceID index and uniqueness constraint, and the same driver and field layout. A preflight failure identified disabled edge properties. The measured run used a fresh directory with edge properties, snapshots and write-ahead logging enabled. Both databases use environment-supplied credentials. Each trial replayed all records three times without changing counts.

## 23. Query methodology and evidence

The [Neo4j](../queries/neo4j/) and [Memgraph](../queries/memgraph/) query sets cover five basic checks, six network summaries, five relationship questions, five temporal operations and three evidence lookups. The [reference implementation](../src/evaluation/reference.py) independently groups rows, enumerates bounded distinct paths and computes history. All returned rows were compared in deterministic order before warm timings.

For Comp071551 → Comp536273 in [120420,120480), query 24 recovered 643 flow identifiers. Query 23 retrieves record 84033 with all original fields and provenance. In a separate nine-device scope, query 16 found two simple three-hop sequences from Comp002915 to Comp010412. One goes through Comp306852 and Comp308057. These sequences establish adjacency only. Their events need not be chronological or part of a common transfer.

[Parameters and exact answers](../outputs/statistics/query_results.json) · [Validation record](../outputs/statistics/query_validation.json)

## 24. Experimental methodology

The databases ran sequentially on the same host. Three fresh runs per engine loaded cumulative prefixes of 1,000, 10,000 and 100,000 in batches of 500. The measured total sums the three stages. On the primary run the client timed one validation pass and three warm passes over the 24 queries. Results include transfer to Python. No cache flush was attempted. The first observed pass cannot be called cold.

## 25. Experimental results

| Engine | Mean load ± sample SD | Median load | Median reports/s | Median lookup | Median count of flows |
|---|---:|---:|---:|---:|---:|
| Neo4j | 41.76 ± 14.59 s | 35.74 s | 2,798 | 4.26 ms | 3.95 ms |
| Memgraph | 24.11 ± 2.73 s | 24.48 s | 4,084 | 2.51 ms | 12.30 ms |

Memgraph had the lower median load time on this host. Neo4j counted all flow relationships faster. The third Neo4j load took 58.40 seconds compared with 31.14 in its first run. Three trials cannot establish how much of that variation is attributable to the engine. Retain both candidates for larger, randomized experiments.

![Warm medians for the 24 checked queries](../outputs/visualizations/graph_store_comparison.png)

[Raw ingestion stages](../outputs/benchmarks/ingestion_results.csv) · [Per-query observations](../outputs/benchmarks/query_latency.csv) · [Resource snapshots](../outputs/benchmarks/resource_usage.csv) · [Summary statistics](../outputs/benchmarks/benchmark_summary.json)

## 26. Testing and reproducibility

The [executed test record](../outputs/statistics/test_results.txt) contains 22 passing offline checks and one passing live integration test per engine, run separately. Checks cover compressed boundaries, malformed rows, stable IDs, denominator rules, direction, loops, historical windows, both serialized graphs, database replay and all 24 answers. Small constructed rows appear only in unit tests. All four notebooks executed with recorded outputs.

To reproduce the analysis, select the Python 3.12 environment, verify the manifest and run preprocessing, EDA, derived features, graph construction and visualization. Start one store at a time for loading, queries and integration tests. Then compare both results. The [PowerShell guide](../README.md) gives exact commands and environment setup.

## 27. Limitations

The sample is contiguous and heavily concentrated near its endpoint. It cannot support hourly or daily seasonality, broad community conclusions, future event prediction or security verdicts. The source omits a reliable report-availability timestamp. Counter history indexed by start time is retrospective. No online inference has been tested. Benchmark workload and order are fixed, server resources are spot readings, the writer assumes serialization, and container startup remains unverified. The official document cross-check is pending.

## 28. Milestone 2 plan

First establish a reporting-time contract and verify repeated-flow semantics against independent lab truth. Then expand chronological partitions, version the extraction rules and test checkpoint recovery and late updates against full rebuilds. Measure lag, throughput, memory and correctness on each store. Evaluate approved reference data separately and identify at least two language-model candidates for later work. Full retrieval and agent evaluation belong to subsequent milestones.

## 29. References

The [annotated literature survey](../research/literature_survey.md) links each paper to a manuscript or publisher. The source release is [LANL Unified Host and Network Dataset](https://csr.lanl.gov/data/2017/), described by [Turcotte, Kent and Hash](https://doi.org/10.1142/9781786345646_001). Dataset documentation and product references are linked in the [dataset comparison](../research/dataset_comparison.md) and [graph store evaluation](../research/graph_store_comparison.md). The user-supplied project brief and 17-slide project deck define the research context.
