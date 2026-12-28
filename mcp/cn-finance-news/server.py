"""Keep the original source-tree launch path working."""
from pathlib import Path
from runpy import run_path

if __name__ == "__main__":
    run_path(str(Path(__file__).resolve().parents[2] / "skills/enterprise-research/modules/enterprise-sources/scripts/server.py"),
             run_name="__main__")
