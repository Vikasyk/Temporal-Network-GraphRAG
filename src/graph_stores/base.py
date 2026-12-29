import os
from contextlib import AbstractContextManager
from time import perf_counter

from dotenv import load_dotenv
from neo4j import GraphDatabase

from src.common import CFG, ROOT


class Store(AbstractContextManager):
    """Dedicated M1 database, serialized writer. The two engines share one data contract."""
    def __init__(self, name, port, user):
        load_dotenv(ROOT/".env")
        self.name = name
        self.driver = GraphDatabase.driver(f"bolt://127.0.0.1:{port}",
            auth=(user, os.environ[name.upper()+"_PASSWORD"]), connection_timeout=10)
        try:
            self.driver.verify_connectivity()
            self.session = self.driver.session()
        except Exception:
            self.driver.close()
            raise

    def __exit__(self, *exc):
        self.session.close()
        self.driver.close()

    def run(self, query, **params):
        return self.session.run(query, params).data()

    def stats(self):
        return [self.run(q)[0]["n"] for q in (
            "MATCH (d:Device) RETURN count(d) AS n",
            "MATCH ()-[r:COMMUNICATES_WITH]->() RETURN count(r) AS n")]

    def schema(self):
        raise NotImplementedError

    def ingest(self, f, batch=None):
        # Read existing keys once per load. The in-memory set is scoped to this writer.
        batch = batch or CFG["batch_size"]
        if not f.FlowID.is_unique:
            raise ValueError("Duplicate evidence key")
        existing = {r["id"] for r in self.run("MATCH ()-[r:COMMUNICATES_WITH]->() RETURN r.FlowID AS id")}
        f = f.loc[~f.FlowID.isin(existing)]
        devices = sorted(set(f.SrcDevice)|set(f.DstDevice))
        for i in range(0,len(devices),batch):
            self.run("UNWIND $ids AS ident MERGE (:Device {DeviceID:ident})", ids=devices[i:i+batch])
        times = []
        for i in range(0,len(f),batch):
            part = f.iloc[i:i+batch]
            rows = part.astype(object).where(part.notna(), None).to_dict("records")
            t = perf_counter()
            result = self.run("""
                UNWIND $rows AS row
                MATCH (a:Device {DeviceID:row.SrcDevice})
                MATCH (b:Device {DeviceID:row.DstDevice})
                CREATE (a)-[r:COMMUNICATES_WITH]->(b)
                SET r = row
                RETURN count(r) AS n""", rows=rows)
            times.append(perf_counter()-t)
            if result != [{"n":len(rows)}]:
                raise RuntimeError("Incomplete batch")
        return times


def connect(name):
    from src.graph_stores.neo4j_store import Neo4j
    from src.graph_stores.memgraph_store import Memgraph
    return {"neo4j":Neo4j, "memgraph":Memgraph}[name]()
