from pathlib import Path as _FixturePath
import csv, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "sources/globes/audit_2027.py"
@unittest.skipUnless(all((_FixturePath(__file__).resolve().parent / f).is_file() for f in ["sources/globes/2027_nominations.html", "forecast_2027.csv"]), "External source fixtures are not bundled in the public release")
class GlobeAuditTest(unittest.TestCase):
    def run_case(self, mutate):
        with tempfile.TemporaryDirectory(prefix="audit-test-", dir=ROOT) as tmp:
            root = Path(tmp)
            source_dir = root / "sources/globes"
            source_dir.mkdir(parents=True)
            shutil.copy2(ROOT / "sources/globes/2027_nominations.html", source_dir)
            forecast = root / "forecast_2027.csv"
            shutil.copy2(ROOT / "forecast_2027.csv", forecast)
            if mutate:
                with forecast.open(encoding="utf-8-sig", newline="") as f:
                    reader = csv.DictReader(f)
                    fields = reader.fieldnames
                    data = list(reader)
                data[0]["total"] = str(int(data[0]["total"]) + 1)
                with forecast.open("w", encoding="utf-8-sig", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=fields)
                    writer.writeheader()
                    writer.writerows(data)
            return subprocess.run([sys.executable, str(SCRIPT)], cwd=root, capture_output=True, text=True, errors="replace")
    def test_snapshot_matches(self):
        result = self.run_case(False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS: 39 titles", result.stdout)
    def test_changed_total_is_rejected(self):
        result = self.run_case(True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("total", result.stderr)
