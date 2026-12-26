"""Create a new, deliberately unmapped export for the Chapter 22 assignment."""
import argparse
import json
import shutil
from pathlib import Path

from pipeline import HERE


def prepare(folder, source=HERE / "data"):
    folder.mkdir(parents=True)
    for name in ("erp.csv", "crm.csv", "wms.csv", "catalog.csv", "manifest.json"):
        shutil.copyfile(source / name, folder / name)
    with (folder / "wms.csv").open("a", encoding="utf-8", newline="") as stream:
        stream.write("EAST,B15,M-D,HOLD,1,0,1\n")
    path = folder / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest.update(batch="F-0601-0958", as_of="2026-06-01T09:58:00Z")
    manifest["rows"]["wms"] += 1
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="new directory to create")
    parser.add_argument("--data", type=Path, default=HERE / "data", help="starting snapshot")
    args = parser.parse_args()
    if args.folder.exists():
        parser.error("choose a new directory")
    prepare(args.folder, args.data)
    print(f"Prepared {args.folder}. Resolve M-D before expecting a proposal.")
