"""Create and verify local snapshots of the preliminary 2027 ranking."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent
FILES = ("forecast_2027.csv", "predictor.py", "run_metadata.json",
         "requirements.txt", "awards-db.csv", "oscars.csv",
         "sources/globes/2027_nominations.html")
def sha256(data):
    return hashlib.sha256(data).hexdigest()
def create(root=ROOT, archives=None, now=None):
    root = Path(root)
    archives = Path(archives) if archives is not None else root / "forecasts"
    payload = {name: (root / name).read_bytes() for name in FILES}
    metadata = json.loads(payload["run_metadata.json"])
    for name in ("awards-db.csv", "oscars.csv"):
        if sha256(payload[name]) != metadata["input_sha256"][name]:
            raise ValueError(f"Input hash differs from run metadata: {name}")
    now = now or datetime.now(timezone.utc)
    if now.utcoffset() is None:
        raise ValueError("Snapshot time must include a timezone")
    now = now.astimezone(timezone.utc)
    dest = archives / (now.strftime("%Y%m%dT%H%M%SZ") + "-early")
    dest.mkdir(parents=True, exist_ok=False)
    for name, data in payload.items():
        target = dest / "artifacts" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
    manifest = {"schema": 1, "snapshot_utc": now.isoformat(),
                "status": "preliminary contender ranking; not final",
                "files": {name: sha256(data) for name, data in payload.items()}}
    raw = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    with (dest / "manifest.json").open("xb") as stream:
        stream.write(raw)
    return dest
def verify(dest):
    dest = Path(dest)
    raw = (dest / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    if manifest.get("schema") != 1 or set(manifest["files"]) != set(FILES):
        raise ValueError("Unexpected manifest schema or file list")
    base = dest / "artifacts"
    actual = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}
    if actual != set(FILES):
        raise ValueError("Missing or unexpected artifact")
    for name in FILES:
        if sha256((base / name).read_bytes()) != manifest["files"][name]:
            raise ValueError(f"Hash mismatch: {name}")
    return sha256(raw)
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("create", "verify"))
    parser.add_argument("path", nargs="?")
    args = parser.parse_args()
    if args.action == "create":
        if args.path:
            parser.error("create takes no path")
        dest = create()
    else:
        if not args.path:
            parser.error("verify requires a snapshot path")
        dest = Path(args.path)
    print(f"Snapshot: {dest}")
    print(f"Manifest SHA-256: {verify(dest)}")
if __name__ == "__main__":
    main()
