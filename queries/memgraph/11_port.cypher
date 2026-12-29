MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WHERE r.SrcPort=$port OR r.DstPort=$port RETURN r.FlowID AS id ORDER BY id LIMIT 50
