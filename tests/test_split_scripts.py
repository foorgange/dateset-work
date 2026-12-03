from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import cv2
import numpy as np


SCRIPT = Path(__file__).resolve().parents[1] / "split_vaihingen.py"


class SplitVaihingenTests(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.work_dir = Path(temporary_directory.name)

    def run_script(self):
        return subprocess.run(
            [sys.executable, "-I", "-X", "utf8", str(SCRIPT)],
            cwd=self.work_dir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )

    def write_tiff(self, path, shape):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.assertTrue(cv2.imwrite(str(path), np.zeros(shape, dtype=np.uint8)))

    def test_matching_pair_runs(self):
        self.write_tiff(self.work_dir / "data/vaihingen/image/area1.tif", (8, 8, 3))
        self.write_tiff(self.work_dir / "data/vaihingen/label/area1_noBoundary.tif", (8, 8))

        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.work_dir / "result/new_vaihingen/new_label/area_1_0_0.png").is_file())

    def test_mismatched_names_fail(self):
        self.write_tiff(self.work_dir / "data/vaihingen/image/area1.tif", (8, 8, 3))
        self.write_tiff(self.work_dir / "data/vaihingen/label/area2_noBoundary.tif", (8, 8))

        result = self.run_script()
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("文件名不匹配", result.stderr)


if __name__ == "__main__":
    unittest.main()
