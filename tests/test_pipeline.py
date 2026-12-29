import bz2
import io
import json

from lxml import etree
import networkx as nx
import pandas as pd
import pytest

from scripts.download_dataset import prefix, FIELDS
from src.common import DATA, STAT, GRAPHS, RAW, manifest, digest
from src.metadata_extraction.validate import validate
from src.derived_metadata.features import flows, devices, pairs, temporal
from src.graph_construction.graphs import build, projection, metrics

LINE = "61,2,A,B,6,Port00012,443,3,1,30,10"


@pytest.fixture
def sample(tmp_path):
    file = tmp_path/"unit.csv"
    file.write_text("\n".join([LINE,LINE,"120,0,B,A,17,80,25,0,0,0,0","181,1,A,A,6,1,2,1,0,4,0"]))
    return validate(file,file.name)[1]


@pytest.mark.parametrize("header",[True,False])
def test_partial_bzip(header):
    data = ((",".join(FIELDS)+"\n" if header else "")+(LINE+"\n")*6).encode()
    blob = bz2.compress(data)
    result,used,found = prefix(io.BytesIO(blob),2,len(blob))
    assert used <= len(blob) and found == header
    assert result.decode().splitlines()[-2:]==[LINE]*2
    with pytest.raises(ValueError):
        prefix(io.BytesIO(blob),2,10)


@pytest.mark.parametrize("col,value,why",[(0,"-1","invalid Time"), (1,"","missing Duration"),
    (2,"","missing SrcDevice"),(4,"300","invalid Protocol"), (6,"90000","invalid DstPort"),
    (7,"1.4","invalid SrcPackets"), (9,"-1","invalid SrcBytes")])
def test_invalid(tmp_path,col,value,why):
    fields = LINE.split(",")
    fields[col] = value
    path = tmp_path/"bad.csv"
    path.write_text(",".join(fields)+"\n1,2\n")
    raw,good,bad,q = validate(path,path.name)
    assert len(raw)==q["rejected"]==2 and good.empty
    assert why in bad.Reason.iloc[0] and "field count" in bad.Reason.iloc[1]


def test_provenance(sample):
    assert sample.SrcPort.iloc[0]=="Port00012"
    assert sample.FlowID.is_unique and sample.FlowID.iloc[1]=="LANL2017:unit.csv:2"
    assert sample.RecordPosition.tolist()==[1,2,3,4]


def test_values(sample):
    f = flows(sample,60)
    assert f.Time.tolist()==[61,61,120,181]
    assert f.WindowStart.tolist()==[60,60,120,180]
    assert f.iloc[0].Duration==2
    assert f.iloc[0].tolist()[-7:]==[40,4,20,2,10,3,3]
    assert f.iloc[2,-5:].isna().all()


def test_direction(sample):
    f = flows(sample,60)
    d = devices(f).set_index("Device")
    assert (d.loc["A",["Outgoing","Incoming","Frequency"]].tolist()==[3,2,4])
    assert d.loc["A","SentBytes"]==64 and d.loc["A","ReceivedBytes"]==24
    assert d.loc["B","SentPackets"]==2 and d.loc["B","ReceivedPackets"]==6
    assert d.SentBytes.sum()==d.ReceivedBytes.sum()==f.TotalBytes.sum()
    p = pairs(f,60).set_index(["SrcDevice","DstDevice"])
    assert p.loc[("A","B"),"FlowCount"]==2 and p.loc[("A","B"),"TotalBytes"]==80


def test_temporal_past_only(sample):
    f = flows(sample,60)
    extra = pd.concat([f,f.tail(1).assign(WindowStart=240,Time=241),f.tail(1).assign(WindowStart=300,Time=301)])
    w = temporal(extra,60,2)
    assert w.FirstInSample.tolist()==[1,1,1,0,0]
    assert w.TotalBytesDeviation.iloc[3]==2 and w.TotalBytesDeviation.iloc[:3].isna().all()
    extra.loc[extra.Time==301,"TotalBytes"]=999
    assert temporal(extra,60,2).TotalBytesDeviation.iloc[3]==2


def test_graphs(sample):
    f = flows(sample,60)
    d = devices(f)
    g = build(f,d)
    assert isinstance(g,nx.MultiDiGraph) and set(g)=={"A","B"}
    assert g.number_of_edges("A","B")==2 and g.number_of_edges("B","A")==1
    assert g["A"]["B"][f.FlowID.iloc[0]]["Time"]==61
    assert build(pairs(f,60),d,True)["A"]["B"]["60"]["FlowCount"]==2
    m,summary=metrics(projection(pairs(f)))
    assert m.WeightedDegree.sum()==8 and summary["weak_components"]==1
    assert m.PageRank.sum()==pytest.approx(1)


def test_real_lineage():
    info = manifest()
    assert info["sample_kind"]=="archive" and digest(RAW/info["raw"])==info["sample_sha256"]
    f = pd.read_parquet(DATA/"flow_metadata.parquet")
    a = pd.read_parquet(DATA/"aggregated_metadata.parquet")
    keys = ["SrcDevice","DstDevice","WindowStart"]
    recomputed = f.groupby(keys).agg(FlowCount=("FlowID","nunique"),TotalBytes=("TotalBytes","sum"),
                                      TotalPackets=("TotalPackets","sum"))
    pd.testing.assert_frame_equal(recomputed, a.set_index(keys)[recomputed.columns])
    assert f.TotalBytes.sum()==json.loads((STAT/"eda_summary.json").read_text())["total_bytes"]


@pytest.mark.parametrize("name",["flow","aggregated"])
def test_saved_graphml(name):
    frame = pd.read_parquet(DATA/(name+"_metadata.parquet"))
    expected = set(zip(frame.SrcDevice,frame.DstDevice,frame.FlowID if name=="flow" else frame.WindowStart.astype(str)))
    for _,e in etree.iterparse(str(GRAPHS/(name+"_graph.graphml")),tag="{*}edge",events=("end",)):
        expected.remove((e.get("source"),e.get("target"),e.get("id")))
        e.clear()
    assert not expected
