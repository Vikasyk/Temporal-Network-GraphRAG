import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from pyvis.network import Network

from src.common import DATA, GRAPHS
from src.graph_construction.graphs import projection


def draw(g, title, name, centre=None, pos=None):
    fig, ax = plt.subplots(figsize=(12,8))
    if pos is None:
        ring = sorted(set(g)-{centre})
        pos = nx.circular_layout(ring)
        if centre:
            pos[centre] = np.zeros(2)
    weights = [1+np.log10(x["FlowCount"])*1.6 for *_,x in g.edges(data=True)]
    nx.draw_networkx_edges(g,pos,ax=ax,node_size=620,arrowsize=17,width=weights,edge_color="#63879b",
                           connectionstyle="arc3,rad=.09")
    nx.draw_networkx_nodes(g,pos,ax=ax,node_size=620,node_color=["#e67139" if n==centre else "#087e85" for n in g])
    for node in g:
        x,y = pos[node]
        label_x = x*1.10
        align = "left" if x>.53 else "right" if x<-.53 else "center"
        ax.text(label_x,y*1.18 if node!=centre else -.14,node,fontsize=10,ha=align,va="center",
                color="#14354a",weight="bold",bbox=dict(boxstyle="round,pad=.16",fc="white",ec="none",alpha=.9))
    ax.set(xlim=(-1.68,1.68),ylim=(-1.33,1.33))
    ax.set_title(title, loc="left", fontsize=18, color="#14354a", weight="bold")
    ax.axis("off")
    fig.text(.06,.035,"LANL day 02   /   Arrows follow the reported source. Line width increases with log flow count.",color="#45627a")
    fig.tight_layout(rect=(.02,.05,.98,.98))
    fig.savefig(GRAPHS/(name+".png"),dpi=140)
    plt.close(fig)


def main():
    pairs = pd.read_parquet(DATA/"device_pair_metadata.parquet")
    a = pd.read_parquet(DATA/"aggregated_metadata.parquet")
    d = pd.read_parquet(DATA/"device_metadata.parquet")
    g = projection(pairs)
    hub = d.loc[d.Frequency.idxmax(),"Device"]
    edges = sorted(set(g.in_edges(hub))|set(g.out_edges(hub)),key=lambda e:(-g.edges[e]["FlowCount"],e))
    star = g.edge_subgraph([e for e in edges if e[0]!=e[1]][:12])
    draw(star,f"Most frequent links involving {hub}","device_centre",hub)
    active = d.nlargest(12,"Frequency").Device.tolist()
    draw(g.subgraph(active),"Connections among the 12 most active endpoints","high_activity")
    top = pairs[pairs.SrcDevice!=pairs.DstDevice].nlargest(9,"FlowCount")
    draw(projection(top),"Nine most frequent directed pairs","weighted")
    nodes = sorted(next(c for c in sorted(nx.weakly_connected_components(g), key=lambda c:(-len(c),min(c))) if 5<=len(c)<=14))
    sub = g.subgraph(nodes)
    draw(sub,"One complete weakly connected component","network_visualization",max(sub,key=sub.degree))
    net = Network(height="760px",width="100%",directed=True,cdn_resources="in_line",bgcolor="#f7fafc")
    for n in sub:
        net.add_node(n,label=n,title=f"{g.degree(n, weight='FlowCount')} incident flow ends",color="#13989a")
    for s,t,edge in sub.edges(data=True):
        count = edge["FlowCount"]
        net.add_edge(s,t,width=1+np.log10(count),title=f"{count:,} records | {edge['TotalBytes']:,} recorded bytes")
    (GRAPHS/"network_visualization.html").write_text(net.generate_html(notebook=False),encoding="utf8")
    windows = sorted(a.WindowStart.unique())[1:-1]
    if len(windows)>=2:
        t,u = windows[-2:]
        section = a[a.WindowStart.isin([t,u]) & a.SrcDevice.ne(a.DstDevice)]
        select = list(section.sort_values("FlowCount",ascending=False).groupby("WindowStart").head(4)[["SrcDevice","DstDevice"]].itertuples(index=False,name=None))
        pos = nx.circular_layout(sorted({node for e in select for node in e}))
        for start in (t,u):
            part = projection(section[section.WindowStart==start]).edge_subgraph(select)
            draw(part,f"Selected pairs with starts in [{start}, {int(a.WindowEnd[a.WindowStart==start].iloc[0])}) seconds",
                 f"snapshot_{start}",pos=pos)


if __name__ == "__main__":
    main()
