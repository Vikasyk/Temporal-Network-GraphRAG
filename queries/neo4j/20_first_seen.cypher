MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE r.Time < $t2 WITH a,b,min(r.Time) AS firstTime WHERE firstTime >= $t1 RETURN a.DeviceID AS src, b.DeviceID AS dst ORDER BY src,dst
