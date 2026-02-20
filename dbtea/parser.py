from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class NodeInfo:
    id: str
    name: str
    resource_type: str
    schema_name: str
    database: str
    description: str
    compiled_sql: str
    path: str
    depends_on: list[str] = field(default_factory=list)


@dataclass
class LineageGraph:
    nodes: dict[str, NodeInfo] = field(default_factory=dict)
    edges: list[tuple[str, str]] = field(default_factory=list)


def parse_manifest(target_path: Path) -> LineageGraph:
    manifest_path = target_path / "manifest.json"
    with open(manifest_path) as f:
        manifest = json.load(f)

    graph = LineageGraph()

    # Add models
    for node_id, node_data in manifest.get("nodes", {}).items():
        if node_data.get("resource_type") != "model":
            continue
        compiled = (
            node_data.get("compiled_code")
            or node_data.get("compiled_sql")
            or ""
        )
        graph.nodes[node_id] = NodeInfo(
            id=node_id,
            name=node_data.get("name", ""),
            resource_type="model",
            schema_name=node_data.get("schema", ""),
            database=node_data.get("database", ""),
            description=node_data.get("description", ""),
            compiled_sql=compiled,
            path=node_data.get("path", ""),
            depends_on=node_data.get("depends_on", {}).get("nodes", []),
        )

    # Add sources
    for source_id, source_data in manifest.get("sources", {}).items():
        source_name = source_data.get("source_name", "")
        table_name = source_data.get("name", "")
        graph.nodes[source_id] = NodeInfo(
            id=source_id,
            name=f"{source_name}.{table_name}",
            resource_type="source",
            schema_name=source_data.get("schema", ""),
            database=source_data.get("database", ""),
            description=source_data.get("description", ""),
            compiled_sql="",
            path=source_data.get("path", ""),
            depends_on=[],
        )

    # Build edges — only where both ends exist
    for node_id, node in graph.nodes.items():
        for dep_id in node.depends_on:
            if dep_id in graph.nodes:
                graph.edges.append((dep_id, node_id))

    return graph
