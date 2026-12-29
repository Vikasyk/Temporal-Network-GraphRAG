MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
RETURN a.DeviceID AS id,count(*) AS n ORDER BY n DESC,id LIMIT 10
