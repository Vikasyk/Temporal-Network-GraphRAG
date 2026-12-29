MATCH (a:Device {DeviceID:$root})-[:COMMUNICATES_WITH]->(b:Device)
WHERE b.DeviceID IN $scope AND a <> b
WITH DISTINCT a,b
MATCH (b)-[:COMMUNICATES_WITH]->(c:Device)
WHERE c.DeviceID IN $scope AND c <> a AND c <> b
WITH DISTINCT a,b,c
MATCH (c)-[:COMMUNICATES_WITH]->(d:Device)
WHERE d.DeviceID IN $scope AND d <> a AND d <> b AND d <> c
WITH DISTINCT a,b,c,d
WHERE d.DeviceID=$target
RETURN a.DeviceID AS n0,b.DeviceID AS n1,c.DeviceID AS n2,d.DeviceID AS n3 ORDER BY n0,n1,n2,n3
