MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE b.DeviceID=$dst RETURN DISTINCT a.DeviceID AS id ORDER BY id
