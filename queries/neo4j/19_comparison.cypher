MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE r.Time >= $t0 AND r.Time < $t2 RETURN r.WindowStart AS win,count(*) AS n,sum(r.TotalBytes) AS bytes ORDER BY win
