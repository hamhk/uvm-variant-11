import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assembly import parse_program


ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ["A=2, B=601", "A=3", "A=5, B=582", "A=1, B=683"]


class IntermediateTests(unittest.TestCase):
    def test_specification_fields(self):
        source = (ROOT / "examples/spec.json").read_text(encoding="utf-8")
        self.assertEqual([item.fields() for item in parse_program(source)],
                         EXPECTED)

    def test_reject_out_of_range_operands(self):
        for source in ('[{"op":"load","value":1024}]',
                       '[{"op":"write","address":2097152}]'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)

    def test_cli_prints_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "spec.bin"
            result = subprocess.run(
                [sys.executable, "-m", "src.assembler", "examples/spec.json",
                 str(output), "--test"],
                cwd=ROOT, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines()[:4],
                             [line.encode("ascii") for line in EXPECTED])
            self.assertFalse(output.exists())
