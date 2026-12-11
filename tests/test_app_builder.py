import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from sanor import app_builder


class AppBuilderTests(unittest.TestCase):
    def test_project_template_is_created(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(app_builder, "WORKSPACE", Path(directory)):
                result = app_builder.create_android_project(
                    "Not Defteri", "com.sanor.notdefteri", "Notlarını düzenle.", ["counter", "notes", "checklist"]
                )
                project = Path(result["project_path"])
                self.assertTrue((project / "app/build.gradle").is_file())
                self.assertTrue((project / "app/src/main/AndroidManifest.xml").is_file())
                source = next(project.glob("app/src/main/java/**/*.java")).read_text()
                self.assertIn("Notlarını düzenle.", source)
                metadata = json.loads((project / "SANOR_PROJECT.json").read_text())
                self.assertEqual(metadata["package_name"], "com.sanor.notdefteri")
                self.assertEqual(metadata["description"], "Notlarını düzenle.")
                self.assertEqual(metadata["features"], ["counter", "notes", "checklist"])
                self.assertIn("Sayaç: 0", source)
                self.assertIn("Notu kaydet", source)
                self.assertIn("İlk görev", source)

    def test_natural_language_feature_detection(self):
        self.assertEqual(app_builder.infer_features("Notlarımı kaydedebileceğim ve görev listesi olan uygulama"), ["welcome", "notes", "checklist"])
        self.assertEqual(app_builder.infer_features("Basit sayaç ve puan uygulaması"), ["welcome", "counter"])

    def test_unknown_feature_is_rejected(self):
        with self.assertRaises(HTTPException):
            app_builder.create_android_project("Test App", "com.sanor.test", features=["arbitrary-code"])

    def test_invalid_package_is_rejected(self):
        with self.assertRaises(HTTPException):
            app_builder.create_android_project("Test App", "bad package")

    def test_duplicate_project_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(app_builder, "WORKSPACE", Path(directory)):
                app_builder.create_android_project("Not Defteri", "com.sanor.notdefteri")
                with self.assertRaises(HTTPException):
                    app_builder.create_android_project("Not Defteri", "com.sanor.notdefteri")


if __name__ == "__main__":
    unittest.main()
