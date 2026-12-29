# Feature definitions and time semantics

Every table joins to flow_metadata.parquet via FlowID, either endpoint, the ordered pair or a half-open interval. Aggregation keys are deterministic. These features describe observed reports. Do not add byte totals across device rows without choosing a direction.

## Individual row

Let Bₛ, B𝒹 be the two byte counters, Pₛ, P𝒹 the packet counters and D duration in seconds. Division by zero gives a nullable missing result. Parquet retains nulls. Graph properties are absent when undefined.

| Feature | Calculation | Unit |
|---|---|---|
| TotalBytes | Bₛ + B𝒹 | bytes |
| TotalPackets | Pₛ + P𝒹 | packets |
| BytesPerSecond | TotalBytes / D | B/s over reported duration |
| PacketsPerSecond | TotalPackets / D | packets/s |
| AveragePacketSize | TotalBytes / TotalPackets | B/packet |
| SourceDestinationByteRatio | Bₛ / B𝒹 | dimensionless |
| SourceDestinationPacketRatio | Pₛ / P𝒹 | dimensionless |
| WindowStart | floor(Time / w) × w | dataset seconds |

## Endpoint and ordered pair

For endpoint v, Outgoing counts source matches and Incoming counts destination matches. OutgoingNeighbours and IncomingNeighbours count distinct opposite endpoints in the respective roles. Frequency counts distinct incident FlowIDs. A loop appears in both role counts and once in Frequency. MeanDuration averages D over distinct incident IDs. PortDiversity counts distinct local port tokens across roles. ProtocolDiversity counts distinct incident protocol numbers. FirstSeen and LastSeen take the minimum and maximum incident starts in seconds.

SentBytes(v) = sum of Bₛ where source = v plus sum of B𝒹 where destination = v. ReceivedBytes reverses the two counter choices. SentPackets and ReceivedPackets use P in the same expressions. Self-loops contribute both counters to each total. Global sent and received sums each equal the sum of reported totals.

For each (SrcDevice,DstDevice), FlowCount is the communication frequency in reports per sample. Sum each directional counter independently and each total within the group. MeanDuration is arithmetic mean D in seconds. FirstSeen and LastSeen are extreme starts. ProtocolDiversity is distinct protocol count. The aggregate graph adds WindowStart to the grouping key and WindowEnd = WindowStart + w.

## Time windows

w defaults to 60 seconds. Place the entire report at its start, using [start,end). FlowCount, TotalBytes and TotalPackets are the count and counter sums in the bin. ActiveDevices counts the union of both endpoint sets. ActivePairs counts ordered pairs. FirstInSample counts pairs present now but absent from the union of all earlier bins. It never implies a genuinely new network relationship.

For X in FlowCount, TotalBytes, ActiveDevices and ActivePairs, Delta(t) = X(t) − X(t−1). Deviation(t) = X(t) − mean of the previous h bins, h = 3. Missing bins remain unknown. The first and last sample bins are excluded from changes and history. If history is incomplete the statistic is null. Counts are per bin, without extrapolation. Hour/day summaries require longer coverage.

These are retrospective features. A record may describe activity after its start and may overlap another report. Historical comparisons use earlier start bins only. Real-time evaluation requires a separate observation clock, as-of snapshots and late-record policies. Never use full-sample device statistics as prior features.

## Graph measures

See [schema and projections](knowledge_graph_schema.md). All derived datasets preserve join keys for inspection in [notebook 03](../notebooks/03_derived_metadata.ipynb).
