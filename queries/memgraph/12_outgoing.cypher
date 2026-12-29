MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE a.DeviceID=$src RETURN DISTINCT b.DeviceID AS id ORDER BY id
