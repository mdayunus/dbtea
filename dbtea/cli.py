from __future__ import annotations

import argparse
import sys
import threading
import webbrowser
from pathlib import Path

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="dbtea",
        description="Interactive dbt lineage visualizer",
    )
    parser.add_argument(
        "target",
        type=Path,
        help="Path to dbt target/ directory containing manifest.json",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="Port to serve on (default: 8080)",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Don't auto-open the browser",
    )
    args = parser.parse_args()

    target_path: Path = args.target.resolve()
    manifest = target_path / "manifest.json"
    if not manifest.is_file():
        print(f"Error: {manifest} not found", file=sys.stderr)
        sys.exit(1)

    # Lazy import to keep CLI startup fast
    from .server import create_app

    app = create_app(target_path)

    if not args.no_browser:
        url = f"http://localhost:{args.port}"
        threading.Timer(1.0, webbrowser.open, args=[url]).start()

    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="info")
