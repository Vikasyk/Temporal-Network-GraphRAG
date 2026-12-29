MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE r.Protocol=$protocol UNWIND [a.DeviceID,b.DeviceID] AS ident RETURN DISTINCT ident AS id ORDER BY id
