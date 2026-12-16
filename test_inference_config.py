"""Run with python -m unittest test_inference_config. No model required."""

import os
from pathlib import Path
import subprocess
import sys
import unittest

from inference_config import CLASS_NAMES, ROOT


class InferenceConfigTest(unittest.TestCase):
    def test_training_label_order_matches_evaluation(self):
        report = ROOT / "Results/evaluation-output/per_class_accuracy.txt"
        labels = [line.split(":")[0] for line in report.read_text().splitlines()]
        self.assertEqual(len(set(labels)), 28)
        self.assertEqual(CLASS_NAMES, labels)

    def test_custom_checkpoint(self):
        target = ROOT / "example" / "test.pth"
        actual = subprocess.check_output(
            [sys.executable, "-c", "from inference_config import MODEL_PATH; print(MODEL_PATH)"],
            cwd=ROOT,
            env={**os.environ, "ASL_MODEL_PATH": str(target)},
            text=True,
        )
        self.assertEqual(Path(actual.strip()), target)
