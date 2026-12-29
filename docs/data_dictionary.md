# LANL flow data dictionary

The [official schema](https://csr.lanl.gov/data/2017/) and [authors' methodology, §2](https://arxiv.org/pdf/1708.07518) establish the positional interpretation. The first day-02 line supplies every example below. The source is headerless. All fields are required in this prototype. Missing, malformed or out-of-domain values quarantine the whole line with its position and reason in [rejections](../outputs/statistics/rejected_records.csv). The raw CSV remains unchanged. Typed records retain original field names. No default zero is supplied for an absent counter.

| Field | Type and accepted values | Unit | Example | Interpretation and research use | Graph mapping |
|---|---|---|---|---|---|
| Time | int64, 0 to 253402300799 | dataset seconds | 118781 | Reported start, used to order observations without assigning a real calendar date | edge and bucket key |
| Duration | int64 ≥ 0 | s | 5580 | Reported length, denominator for rates | edge |
| SrcDevice | nonempty printable string | identifier | Comp364445 | Likely initiator under LANL heuristics, anchors outgoing neighbours | source Device |
| DstDevice | nonempty printable string | identifier | Comp547245 | Reported receiver, used for incoming degree | destination Device |
| Protocol | int64 0–255 | number | 17 | Observed protocol code, groups communications | edge |
| SrcPort | string of digits 0–65535 or Port plus digits | token | Port05507 | Source-local port diversity | edge |
| DstPort | same | token | Port46272 | Destination-local frequency | edge |
| SrcPackets | int64 ≥ 0 | packets | 0 | Sent by source, received by destination in endpoint accounting | edge |
| DstPackets | int64 ≥ 0 | packets | 755065 | Sent by destination, accounts for return traffic | edge |
| SrcBytes | int64 ≥ 0 | bytes | 0 | Source-side volume contribution | edge |
| DstBytes | int64 ≥ 0 | bytes | 1042329018 | Destination-side volume contribution | edge |

All 11 source values are strings in network_sample.parquet. Normalization parses unsigned decimal numerics into signed int64 for database compatibility. Time bounds and decimal syntax are implementation checks. For other releases, review the rejection profile before accepting these rules. Port tokens are opaque, including zero padding. De-identified names may include merged service identities. A zero on one side may reflect sensor coverage. Unknown means unknown.

## Reproducible evidence

SourceFile is the original daily basename. RecordPosition counts physical lines starting at one, including a header if present. FlowID concatenates LANL2017, filename and position separated by colons. Line 1 is `LANL2017:netflow_day-02.bz2:1`. The manifest SHA-256 identifies the sampled bytes. Identifiers are stable across different prefix lengths of the same immutable release. If a file is revised, isolate its new version before ingestion.

See the [manifest](../outputs/statistics/dataset_manifest.json), [quality report](../outputs/statistics/data_quality_report.json) and [notebook](../notebooks/02_available_metadata.ipynb).
