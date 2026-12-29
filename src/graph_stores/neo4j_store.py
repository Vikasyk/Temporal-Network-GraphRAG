from src.graph_stores.base import Store


class Neo4j(Store):
    def __init__(self):
        super().__init__("neo4j", 7687, "neo4j")

    def schema(self):
        self.run("CREATE CONSTRAINT device_key IF NOT EXISTS FOR (d:Device) REQUIRE d.DeviceID IS UNIQUE")
        self.run("CALL db.awaitIndexes(60)")
        return dict(version=self.run("CALL dbms.components() YIELD versions RETURN versions"),
                    indexes=self.run("SHOW INDEXES YIELD name, state RETURN name, state"),
                    constraints=self.run("SHOW CONSTRAINTS YIELD name RETURN name"))
