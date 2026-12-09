import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "collocate_modis_calipso.py"


class TestCollocation(unittest.TestCase):
    def test_time_window_and_source_order_for_ties(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            modis = root / "swath.csv"
            modis.write_text(
                "year_doy,time_utc,latitude,longitude,aod\n"
                "2026001,130001,0,0,0.01\n"
                "2026002,120000,0,0,0.02\n"
                "2026001,130000,0,0.01,0.35\n"
                "2026001,110000,0,0.01,0.67\n"
            )
            profiles = root / "profiles.csv"
            profiles.write_text(
                "profile_id,year_doy,time_utc,latitude,longitude,tropospheric_aod_532,aod_uncertainty_532\n"
                "1,2026001,120000,0,0,0.2,0.03\n"
            )
            output = root / "result.csv"
            subprocess.run(
                [sys.executable, str(SCRIPT), "--modis-csv", str(modis),
                 "--calipso-csv", str(profiles), "--output-csv", str(output),
                 "--max-time-hours", "1"], check=True, capture_output=True,
            )
            with output.open() as handle:
                row, = csv.DictReader(handle)
            self.assertEqual(row["modis_aod"], "0.35")
            self.assertEqual(row["time_difference_hours"], "1.000")
