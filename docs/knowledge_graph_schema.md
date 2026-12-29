# Temporal graph design

```mermaid
flowchart LR
 S["Device · source ID"] -->|"COMMUNICATES_WITH · FlowID, Time, Duration, protocol, ports, counters and provenance"| D["Device · destination ID"]
 S -.->|"Separate projection · pair and time window, count and sums"| D
```

**Selected model.** A Device key is the untouched endpoint string. Parallel directed relationships have distinct FlowIDs even when their values match. NetworkX nodes also hold extreme start times. Store nodes use DeviceID only and derive extreme times from edges. Flow edges contain all typed and derived fields. In NetworkX the adjacent keys encode endpoints. Both stores also copy their names onto the relationship for row retrieval. Undefined ratios are omitted. Direction follows the dataset heuristic. An adjacent sequence cannot show that a packet or information traversed that sequence.

**Aggregate alternative.** A second MultiDiGraph contains one edge per source, destination and aligned start. Its window end is exclusive. Aggregate properties are defined [here](derived_metadata.md). A temporal query can use the aligned bins directly. For partial bins, ports or a particular record, filter original events. The join on both endpoints and WindowStart retrieves supporting reports without embedding large ID arrays. Store query 24 performs the same join. Keep the two projections separate to avoid double counting.

**Event node alternative.** Device → INITIATES → NetworkFlow → TARGETS → Device would allow a NetworkFlow to link through USES_PROTOCOL to Protocol and OCCURS_IN to TimeWindow. It simplifies unique event constraints and future many-to-many annotations. It also adds a node and at least two edges per observation, changes the meaning of path length and makes INITIATES sound more certain than LANL permits. The pilot queries need only scalar protocol and time fields. Reserve event nodes for rich annotations or concurrent writers. Services, communities and reference entities are future possibilities.

## Algorithms

Collapse windows to a directed simple graph with one edge per ordered pair. Its weight is FlowCount. InDegree and OutDegree count unique incoming and outgoing arcs including a self-loop in both. WeightedDegree sums incoming plus outgoing counts, in flow ends. Neighbours takes the union of predecessor and successor sets excluding self. DegreeCentrality divides the sum of loop-free in- and out-degrees by N−1, which can exceed one for a directed graph. PageRank uses outgoing FlowCount proportions, uniform teleportation, damping 0.85, tolerance 10⁻¹⁰ and at most 500 iterations. Self-loops remain. Neither score implies risk.

Weak components ignore orientation. Strong components require mutual reachability. Report component membership for weak components. Betweenness estimates the normalized fraction of directed shortest paths through each vertex, using a loop-free unweighted graph, 64 sampled source vertices and seed 17. Count is strength, so treating it as a distance would reverse its meaning. Use exact betweenness when N ≤ 64.

## Update boundary

An immutable source partition and stable IDs support replay. A serialized writer reads existing IDs, merges devices using indexed unique keys and creates missing relationships in batches. The set costs O(existing events) memory. Concurrency or an altered source under the same filename can invalidate this strategy. Future work should enforce an event key transactionally and version changes. No online update engine is included.
