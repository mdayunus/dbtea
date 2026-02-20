from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from .parser import LineageGraph, parse_manifest


def create_app(target_path: Path) -> FastAPI:
    app = FastAPI(title="dbtea")
    graph: LineageGraph = parse_manifest(target_path)

    static_dir = Path(__file__).parent / "static"

    @app.get("/api/lineage")
    def lineage():
        nodes = [
            {
                "id": n.id,
                "name": n.name,
                "resource_type": n.resource_type,
                "schema": n.schema_name,
                "database": n.database,
                "description": n.description,
            }
            for n in graph.nodes.values()
        ]
        edges = [{"source": src, "target": tgt} for src, tgt in graph.edges]
        return {"nodes": nodes, "edges": edges}

    @app.get("/api/node/{node_id:path}")
    def node_detail(node_id: str):
        node = graph.nodes.get(node_id)
        if not node:
            raise HTTPException(404, "Node not found")
        return {
            "id": node.id,
            "name": node.name,
            "resource_type": node.resource_type,
            "schema": node.schema_name,
            "database": node.database,
            "description": node.description,
            "compiled_sql": node.compiled_sql,
            "path": node.path,
            "depends_on": node.depends_on,
        }

    @app.get("/")
    def index():
        return FileResponse(static_dir / "index.html")

    return app
