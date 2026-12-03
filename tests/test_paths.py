
from pathlib import Path

from app.graph_builder import load_ad_graph
from app.path_analyzer import find_paths, describe_path, format_path


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "synthetic_ad_data.json"
)


def test_finds_expected_candidate_path():
    graph = load_ad_graph(str(DATA_FILE))

    paths = find_paths(graph, "alice", "server_admin")

    assert paths == [[
        "alice",
        "group_a",
        "group_b",
        "server_admin",
    ]]


def test_no_path_to_disconnected_target():
    graph = load_ad_graph(str(DATA_FILE))
    graph.add_node(
        "isolated",
        name="Isolated User",
        object_type="user",
        privilege="low",
    )

    assert find_paths(graph, "alice", "isolated") == []


def test_path_explanation_includes_relationships():
    graph = load_ad_graph(str(DATA_FILE))
    paths = find_paths(graph, "alice", "server_admin")

    explanation = describe_path(graph, paths[0])

    assert len(explanation) == 4
    assert explanation[0]["relationship_to_next"] == "member_of"
    assert (
        explanation[1]["relationship_to_next"]
        == "nested_group_membership"
    )
    assert (
        explanation[2]["relationship_to_next"]
        == "admin_relationship"
    )


def test_formatted_path_is_readable():
    graph = load_ad_graph(str(DATA_FILE))
    path = find_paths(graph, "alice", "server_admin")[0]

    output = format_path(graph, path)

    assert "Alice (user)" in output
    assert "member_of" in output
    assert "Server Admin Account (user)" in output
