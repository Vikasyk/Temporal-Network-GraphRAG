# Selecting network evidence

The principal criterion is whether ordered endpoints and time allow defensible contextual questions. Scenario labels serve a separate purpose. No alternative corpus was downloaded.

| Source and collection | Useful evidence | Limitation and decision |
|---|---|---|
| [LANL Unified Host and Network Dataset](https://csr.lanl.gov/data/2017/) and [authors’ methods](https://arxiv.org/pdf/1708.07518) | Operational enterprise routers, aligned de-identified host names, per-side counters and times. Network files span days 02–90. | Selected for contextual analysis. Port-based direction, grouping of redundant services, missed reverse observations and repeated persistent flows constrain interpretation. No adjudicated verdict for each line. |
| [CIC-IDS2017, UNB](https://www.unb.ca/cic/datasets/ids-2017.html) | A controlled week with traffic captures, time-labelled scenarios and flow features. | Useful for checking extraction and testing known scenarios. Schedule and fixed lab topology can leak labels. Use time-block holdouts and keep labels outside retrieval. |
| [UNSW-NB15, UNSW Sydney](https://doi.org/10.26190/5d7ac5b1e8485) | Cyber Range traffic produced with IXIA PerfectStorm, packet and derived features, scenario labels. | Candidate for cross-extractor comparison. Confirm identifiers, timestamps and units in the exact release before graph mapping. Engineered feature splits may lack evidence fields. |
| [CTU-13, Stratosphere](https://www.stratosphereips.org/datasets-ctu13) | Thirteen botnet captures, labelled bidirectional flows and mixed background activity. | Useful for scenario-level group retrieval. Keep capture namespaces separate. Narrow scenarios do not estimate ordinary enterprise behaviour. |

## Acquisition audit

The official file listing showed day 02 at about 1.1 GB. The authenticated HTTP response reported 1,077,270,484 bytes compressed. A sequential bzip2 reader consumed 1,638,400 compressed bytes and retained 7,450,774 uncompressed CSV bytes for the first 100,000 records. The full uncompressed size and whole-file checksum remain unknown. Verifying either would require more access than the approved prefix. The sample SHA-256, name, retrieval timestamp and raw path are in the [manifest](../outputs/statistics/dataset_manifest.json). The documentation's nine rows are a separate debugging source.

The first actual record has eleven fields with numeric time, duration and protocol, string endpoint IDs, two opaque port strings and four integer counters. The prefix has no header. Seconds 118781 through 120440 are dataset coordinates. The final partial 60-second bucket alone contains 56,630 reports. This is a deliberately bounded feasibility sample, unsuitable for estimating typical load or a daily cycle.
