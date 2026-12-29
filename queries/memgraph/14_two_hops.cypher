MATCH (a:Device {DeviceID:$root})-[:COMMUNICATES_WITH]->(b:Device)
WHERE b.DeviceID IN $scope AND a <> b
WITH DISTINCT a,b
MATCH (b)-[:COMMUNICATES_WITH]->(c:Device)
WHERE c.DeviceID IN $scope AND c <> a AND c <> b
WITH DISTINCT a,b,c
RETURN a.DeviceID AS n0,b.DeviceID AS n1,c.DeviceID AS n2 ORDER BY n0,n1,n2
