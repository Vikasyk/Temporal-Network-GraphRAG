MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
RETURN a.DeviceID AS src, b.DeviceID AS dst,count(*) AS n ORDER BY n DESC,src,dst LIMIT 10
