# System boundaries

```mermaid
flowchart TD
  A[LANL daily bzip2] --> B[Bounded decompression]
  B --> C[Raw CSV and manifest]
  C --> D[Schema and numeric checks]
  D --> E[Rejected line numbers and reasons]
  D --> F[Typed reports and descriptive statistics]
  F --> G[Flow, endpoint, pair and interval features]
  G --> H[NetworkX event and aggregate graphs]
  G --> I[Identical flow edges in Neo4j and Memgraph]
  I --> J[24 Cypher checks and timed runs]
  G --> K[Independent Pandas answers]
  K --> J
  H --> L[Graph measures and evidence checks]
```

**Current contract.** The Parquet flow table is the common source for both graph implementations. Every event is reproducible from a raw position. GraphML is an exchange format. Bolt loads use typed values directly to avoid round-trip conversion. The exact queries form baseline answers.

```mermaid
flowchart LR
  A[M1 evidence] --> B[M2 extraction and approved enrichment]
  B --> C[Incremental temporal graph and history]
  C --> D[M3 communities and graph algorithms]
  D --> E[Versioned summaries and retrieval]
  C --> E
  E --> F[SLM or LLM reasoning]
  F --> G[Cited answer or abstention]
  G --> H[M4 agents and cluster comparison]
```

M2 at month 10 targets pipeline measurement, streaming changes and selection of at least two models. M3 at month 17 compares graph retrieval and reasoning across stores. M4 at month 24 studies agent integration and clustering against a single-node baseline. None of these components ran in M1. Later summaries must carry supporting record IDs and observation cutoffs.
