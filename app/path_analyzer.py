
import networkx as nx


def find_paths(
    graph: nx.DiGraph,
    source: str,
    target: str,
    max_paths: int = 10,
    cutoff: int = 6,
) -> list[list[str]]:
    """Find candidate paths between two known graph nodes."""

    if source not in graph:
        raise ValueError(f"Unknown source node: {source}")

    if target not in graph:
        raise ValueError(f"Unknown target node: {target}")

    if max_paths < 1 or cutoff < 1:
        raise ValueError("max_paths and cutoff must be positive")

    results = []

    for path in nx.all_simple_paths(
        graph, source=source, target=target, cutoff=cutoff
    ):
        results.append(path)

        if len(results) >= max_paths:
            break

    return results


def describe_path(graph: nx.DiGraph, path: list[str]) -> list[dict]:
    """Explain each node and relationship along a candidate path."""

    if not path:
        return []

    description = []

    for node_id in path:
        if node_id not in graph:
            raise ValueError(f"Unknown node in path: {node_id}")

        node = graph.nodes[node_id]
        description.append({
            "id": node_id,
            "name": node["name"],
            "type": node["object_type"],
        })

    for index in range(len(path) - 1):
        source = path[index]
        target = path[index + 1]

        if not graph.has_edge(source, target):
            raise ValueError(
                f"Path contains a missing edge: {source} -> {target}"
            )

        description[index]["relationship_to_next"] = (
            graph.edges[source, target]["relationship"]
        )

    return description


def format_path(graph: nx.DiGraph, path: list[str]) -> str:
    """Return a readable, relationship-by-relationship path."""

    details = describe_path(graph, path)
    lines = []

    for index, item in enumerate(details):
        lines.append(f'{item["name"]} ({item["type"]})')

        if index < len(details) - 1:
            relationship = item["relationship_to_next"]
            lines.append(f"  └── {relationship} →")

    return "\n".join(lines)

