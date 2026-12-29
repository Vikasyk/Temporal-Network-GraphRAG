MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE r.Time >= $t0 AND r.Time < $t2
UNWIND [a.DeviceID,b.DeviceID] AS ident
WITH DISTINCT ident,r.FlowID AS flow,r.Time AS ts
RETURN ident AS id,sum(CASE WHEN ts < $t1 THEN 1 ELSE 0 END) AS priorCount,sum(CASE WHEN ts >= $t1 THEN 1 ELSE 0 END) AS currentCount ORDER BY id
