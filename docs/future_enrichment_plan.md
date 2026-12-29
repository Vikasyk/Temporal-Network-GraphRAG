# Reference data and enrichment proposal for later milestones

**Status — planning only.** No registry, external intelligence, reference dataset or enrichment API was queried or joined to the study data.

| Candidate | Proposed generation and key | Evidence boundary |
|---|---|---|
| Protocol and service dictionaries | Version approved registry snapshots, preserve source, retrieval date, checksum, protocol number, transport and service port. | A standard port suggests a possible service. Never decode a Port-prefixed token or equate registered service with actual usage. |
| Lab inventory | Generate a consented mapping of pseudonymous device ID, role, valid-from and valid-to using lab administration records. | Restrict to the authorized namespace and effective date. Never attempt to reverse LANL anonymization. |
| External observations | If approved later, assess licensing, coverage, bias, update frequency and provenance on separately authorized public indicators. | Never send private identifiers to public services. Record conflicts and unknowns, and prohibit automatic malicious labels. |

Proposed process: keep versioned reference tables separate from raw flows, validate keys and time validity, quarantine conflicts and join only evidence available at the target time. Store source, version, match rule and confidence on every derived assertion. Measure coverage, correctness against lab truth, query delay and stale-match rate. Permit rollback by dropping a reference version from the projection without changing original evidence.
