MATCH (a:Device)-[r:COMMUNICATES_WITH]->(b:Device)
WITH DISTINCT a,b RETURN count(*) AS n
