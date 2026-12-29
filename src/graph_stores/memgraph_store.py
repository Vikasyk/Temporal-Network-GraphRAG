import os
from dotenv import load_dotenv
from src.common import ROOT
from src.graph_stores.base import Store


class Memgraph(Store):
    def __init__(self):
        load_dotenv(ROOT/".env")
        super().__init__("memgraph", 7688, os.environ["MEMGRAPH_USER"])

    def schema(self):
        self.run("CREATE INDEX ON :Device(DeviceID)")
        self.run("CREATE CONSTRAINT ON (d:Device) ASSERT d.DeviceID IS UNIQUE")
        return dict(version=self.run("SHOW VERSION"), indexes=self.run("SHOW INDEX INFO"),
                    constraints=self.run("SHOW CONSTRAINT INFO"))
