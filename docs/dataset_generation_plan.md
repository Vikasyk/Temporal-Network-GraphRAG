# Dataset generation and acquisition plan

## Completed pilot

The [comparison](../research/dataset_comparison.md) explains the choice of de-identified operational data. M1 uses a deterministic day-02 prefix, verifies the ordered CSV schema, preserves each line and writes typed Parquet. The three database loads use nested prefixes. These are engineering tests, not independent population samples.

## Planned studies

1. With authorization, select complete intervals from several days at distinct times, including both high and low activity. A prefix is inexpensive but biased. For within-day probability sampling, index eligible windows from an approved archive and sample windows using a recorded seed. Retain surrounding context separately. Never treat gaps as zero traffic.
2. Preserve source checksums, release, terms, sensor, extraction version, time basis, line numbers, filters and any sampling weights. Partition by source and day. Use stable pseudonyms within a study, distinct namespaces across unrelated datasets and immutable raw storage with limited permissions.
3. Use a chronological development, validation and held-out sequence. Freeze each reference snapshot and model at its cutoff. Separate events spanning boundaries, track report availability, and group updates from the same underlying event where defensible. Exclude unknown availability from online accuracy claims.
4. In a permissioned isolated lab, document the boundary, participants and retention period. Record ordinary scripted client and server interactions with known endpoint logs and timestamps. Use Zeek connection logs or an authorized flow collector. Compare a limited consented sample in Wireshark. Disable payload retention by default. Measure clock drift, packet loss, counter units, flow timeout effects, identity rotation and the effect of collecting both directions.
5. Verify field presence and valid ranges, compare independent counters and line IDs, audit rejected rows, and compare aggregate windows with lab logs. Document exceptions and require a version change for altered extraction rules. Review data minimization, access logging, pseudonym key separation and expiry before sharing.
6. For M2, replay immutable time partitions at controlled rates. Carry event time, observed time and ingest time separately. Plan checkpoints, idempotent retries, watermarks, backpressure and a late-data queue. Validate every checkpoint by rebuilding the corresponding prefix. Record memory, throughput, lag and correction cost.

See the [planning-only reference data proposal](future_enrichment_plan.md). No lab capture, external lookup or streaming service ran in M1.
