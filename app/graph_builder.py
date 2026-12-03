
import json
from pathlib import Path

import networkx as nx


def load_ad_graph(file_path: str) -> nx.DiGraph:
    """Load synthetic or normalized AD records into a directed graph."""
    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    graph = nx.DiGraph()

    for node in data["nodes"]:
        graph.add_node(
            node["id"],
            name=node["name"],
            object_type=node["type"],
            privilege=node["privilege"],
        )

    for edge in data["edges"]:
        source = edge["source"]
        target = edge["target"]

        if source not in graph or target not in graph:
            raise ValueError(
                f"Relationship references an unknown node: "
                f"{source} -> {target}"
            )

        graph.add_edge(
            source,
            target,
            relationship=edge["relationship"],
        )

    return graph
