"""Render the demo from the live Org curriculum without opening the progress DB."""
from pathlib import Path
from sys import argv

from app import app, render_map

if __name__ == "__main__":
    with app.test_request_context("/"):
        Path(argv[1]).write_text(render_map(demo=True), encoding="utf-8")
