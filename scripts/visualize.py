from base64 import b64encode
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from pyvis.network import Network

from src.common import DATA, GRAPHS, manifest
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


def write_interactive(sub, centre, preview, destination, source):
    """Embed both the static graph and a progressively enhanced offline PyVis view."""
    net = Network(directed=True, cdn_resources="in_line")
    positions = nx.circular_layout(sorted(set(sub) - {centre}), scale=240)
    positions[centre] = (0, 0)
    for node in sorted(sub):
        x, y = positions[node]
        ends = sub.degree(node, weight="FlowCount")
        net.add_node(node, label=node, x=round(float(x)), y=-round(float(y)),
                     size=23 if node == centre else 16,
                     color="#dc682e" if node == centre else "#087e85",
                     title=f"{ends:,} incident flow ends")
    for i, (s, t, edge) in enumerate(sorted(sub.edges(data=True),
                                            key=lambda item: (-item[2]["FlowCount"], item[:2]))):
        count, volume = int(edge["FlowCount"]), int(edge["TotalBytes"])
        net.add_edge(s, t, id=i, width=1.4 + 4 * np.log10(count),
                     title=f"{s} → {t} · {count:,} flow {'report' if count == 1 else 'reports'} · {volume:,} recorded bytes",
                     reports=count, volume=volume)
    template = Path(__file__).with_name("network.html.j2").read_text(encoding="utf8")
    html = net.templateEnv.from_string(template).render(
        nodes=net.nodes, edges=net.edges, source=source,
        reports=sum(e["reports"] for e in net.edges),
        preview=b64encode(preview.read_bytes()).decode("ascii"))
    # The bundled vis-network uses literal NEL characters in string literals.
    # Escape them before any text tool can interpret them as line breaks.
    destination.write_text(html.replace("\x85", r"\u0085"), encoding="utf8", newline="\n")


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
    centre = max(nodes, key=sub.degree)
    draw(sub,"One complete weakly connected component","network_visualization",centre)
    write_interactive(sub, centre, GRAPHS/"network_visualization.png",
                      GRAPHS/"network_visualization.html", manifest()["filename"])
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
