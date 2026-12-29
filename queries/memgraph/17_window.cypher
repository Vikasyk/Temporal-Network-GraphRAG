MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE r.Time >= $t0 AND r.Time < $t1 RETURN r.FlowID AS id ORDER BY id
