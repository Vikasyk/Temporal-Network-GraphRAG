MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE r.FlowID=$id RETURN r.FlowID AS id,r.Time AS startTime,r.TotalBytes AS bytes,r.Protocol AS protocol
