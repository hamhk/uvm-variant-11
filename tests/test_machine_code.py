import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assembly import parse_program
from src.machine_code import decode, encode


ROOT = Path(__file__).resolve().parents[1]
SPEC_BYTES = bytes.fromhex("CA 12 00 03 00 00 35 12 00 59 15 00")
SPEC_LINES = [
    b"0xCA, 0x12, 0x00", b"0x03, 0x00, 0x00",
    b"0x35, 0x12, 0x00", b"0x59, 0x15, 0x00",
]


class MachineCodeTests(unittest.TestCase):
    def test_specification_bytes(self):
        source = (ROOT / "examples/spec.json").read_text(encoding="utf-8")
        instructions = parse_program(source)
        chunks = [encode(item) for item in instructions]
        self.assertEqual(b"".join(chunks), SPEC_BYTES)
        self.assertEqual([decode(chunk) for chunk in chunks], instructions)

    def test_cli_writes_binary_and_prints_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "spec.bin"
            result = subprocess.run(
                [sys.executable, "-m", "src.assembler", "examples/spec.json",
                 str(output), "--test"],
                cwd=ROOT, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines()[:4], SPEC_LINES)
            self.assertEqual(output.read_bytes(), SPEC_BYTES)

    def test_decoder_rejects_bad_words(self):
        for chunk in (b"\x02", b"\x00\x00\x00", b"\x0b\x00\x00"):
            with self.subTest(chunk=chunk), self.assertRaises(ValueError):
                decode(chunk)
