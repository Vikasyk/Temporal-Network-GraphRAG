# Research questions and falsifiable tests

The [review](literature_survey.md) covers retrieval, flow engineering and graph systems. None of these selected results establishes the combined performance of this LANL pipeline. That observation is limited to this review. LightRAG already handles index additions, GRAL uses temporal graphs, and RDB2RDF maintenance predates this prototype. A claim of first use or unconditional superiority would be premature.

| Question | Proposed comparison | Evidence that would challenge the hypothesis |
|---|---|---|
| Can summaries stay traceable under compression? | Match raw events, pair windows and retrieved summaries on identical questions. Count ID precision, recall, unsupported assertions and answer coverage. | The aggregate produces fewer citations or reverses the ordering of top devices after selecting an interval. |
| Does updating affected groups save work? | Replay time partitions, inject controlled late arrivals in an authorized test and rebuild from the same prefix. Compare row IDs, edge keys, component counts, latency, peak memory and summary age. | The incremental run diverges or bookkeeping exceeds rebuild cost. |
| Do report semantics change conclusions? | Compare all reports with validated session reconstructions on lab truth. Measure top-k overlap and per-pair count error. | A single persistent connection shifts the apparent importance of a device. |
| Are detected groups stable? | Compare unweighted, count-weighted and capped projections across resolutions and seeds. Use membership overlap, partition quality and independently known groups where available. | Shared infrastructure dominates groups or membership varies more by seed than by interval. |
| Does retrieval improve global answers? | Compare exact tabular queries, graph queries, text retrieval and graph retrieval with matched evidence budgets. Blind review correctness, temporal leakage, cost and abstention. | Gains disappear under equal evidence or arise from information after the cutoff. |

M1 supplies exact row and graph baselines. It cannot settle these later research questions. Keep the 100,000-row development prefix separate from any later held-out evaluation.
