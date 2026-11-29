
import json
import os
import tempfile
import unittest

from PIL import Image

from cybersecurity.report_generator import generate_evidence_report


class TestReportGenerator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.image_path = os.path.join(
            self.temp_dir.name, "evidence.jpg"
        )

        self.report_path = os.path.join(
            self.temp_dir.name, "report.json"
        )

        Image.new("RGB", (800, 600), (120, 160, 200)).save(
            self.image_path
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_report_generation(self):
        report = generate_evidence_report(
            self.image_path, self.report_path
        )

        self.assertTrue(os.path.exists(self.report_path))
        self.assertEqual(
            report["report_title"],
            "ClaimGuard Cybersecurity Evidence Report"
        )

    def test_report_contains_sha256(self):
        report = generate_evidence_report(
            self.image_path, self.report_path
        )

        self.assertEqual(
            len(report["integrity"]["hash"]), 64
        )

    def test_report_contains_warnings(self):
        report = generate_evidence_report(
            self.image_path, self.report_path
        )

        self.assertGreater(len(report["warnings"]), 0)

    def test_report_is_valid_json(self):
        generate_evidence_report(
            self.image_path, self.report_path
        )

        with open(self.report_path, encoding="utf-8") as file:
            report = json.load(file)

        self.assertIn("verification_status", report)


if __name__ == "__main__":
    unittest.main()
