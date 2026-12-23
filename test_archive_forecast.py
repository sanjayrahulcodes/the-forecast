import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
import archive_forecast as a
class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=a.ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archive = self.root / "archive"
        self.when = datetime(2026, 12, 22, tzinfo=timezone.utc)
        for name in a.FILES:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
        hashes = {n: a.sha256((self.root / n).read_bytes())
                  for n in ("awards-db.csv", "oscars.csv")}
        (self.root / "run_metadata.json").write_text(
            json.dumps({"input_sha256": hashes}), encoding="utf-8")
    def test_snapshot_integrity_and_no_overwrite(self):
        dest = a.create(self.root, self.archive, self.when)
        self.assertEqual(len(a.verify(dest)), 64)
        with self.assertRaises(FileExistsError):
            a.create(self.root, self.archive, self.when)
        (dest / "artifacts" / "forecast_2027.csv").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Hash mismatch"):
            a.verify(dest)
    def test_input_hash_mismatch_prevents_snapshot(self):
        (self.root / "oscars.csv").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Input hash"):
            a.create(self.root, self.archive, self.when)
        self.assertFalse(self.archive.exists())
