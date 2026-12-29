MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE a.DeviceID=$src AND b.DeviceID=$dst AND r.WindowStart=$win RETURN r.FlowID AS id ORDER BY id
