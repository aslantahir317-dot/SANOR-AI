import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sanor import brain


class BrainStatusTests(unittest.TestCase):
    def test_reports_missing_dataset_and_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(brain, "DATA_PATH", root / "missing.txt"), patch.object(brain, "MODEL_PATH", root / "missing.pt"):
                result = brain.brain_status()
        self.assertEqual(result["name"], "SANOR BRAIN")
        self.assertEqual(result["training_readiness"], "needs_more_data")
        self.assertFalse(result["checkpoint"]["available"])

    def test_reports_dataset_and_checkpoint_sizes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "train.txt"
            model = root / "sanor.pt"
            data.write_text("user: Merhaba\\nassistant: Selam\\n" * 300, encoding="utf-8")
            model.write_bytes(b"weights")
            with patch.object(brain, "DATA_PATH", data), patch.object(brain, "MODEL_PATH", model):
                result = brain.brain_status()
        self.assertEqual(result["dataset"]["dialogue_examples"], 300)
        self.assertTrue(result["checkpoint"]["available"])
        self.assertEqual(result["checkpoint"]["bytes"], 7)


if __name__ == "__main__":
    unittest.main()
