MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE a.DeviceID=$src AND b.DeviceID=$dst RETURN r.FlowID AS id ORDER BY id
