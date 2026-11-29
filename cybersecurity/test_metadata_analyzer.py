
import os
import tempfile
import unittest

from PIL import Image

from cybersecurity.metadata_analyzer import analyze_image


class TestMetadataAnalyzer(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.image_path = os.path.join(
            self.temp_dir.name,
            "test_evidence.jpg"
        )

        image = Image.new("RGB", (800, 600), (120, 160, 200))
        image.save(self.image_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_metadata_extraction(self):
        result = analyze_image(self.image_path)

        self.assertEqual(result["format"], "JPEG")
        self.assertEqual(result["dimensions"], "800 x 600")

    def test_sha256_generation(self):
        result = analyze_image(self.image_path)

        self.assertEqual(len(result["sha256"]), 64)

    def test_missing_exif_warning(self):
        result = analyze_image(self.image_path)

        self.assertTrue(
            any("EXIF" in warning for warning in result["warnings"])
        )

    def test_file_size(self):
        result = analyze_image(self.image_path)

        self.assertGreater(result["file_size_bytes"], 0)


if __name__ == "__main__":
    unittest.main()
