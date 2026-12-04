import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from src.assembly import parse_program
from src.machine_code import decode, encode
from src.interpreter import run


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_BYTES = bytes.fromhex("CA 12 00 03 00 00 35 12 00 59 15 00")


class UvmTests(unittest.TestCase):
    def call(self, module, *args):
        result = subprocess.run(
            [sys.executable, "-m", f"src.{module}", *map(str, args)],
            cwd=ROOT,
            capture_output=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_spec_fields_and_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "spec.bin"
            stdout = self.call(
                "assembler", "examples/spec.json", output, "--fields", "--test"
            )
            self.assertEqual(output.read_bytes(), EXPECTED_BYTES)
            self.assertEqual(stdout.splitlines(), [
                "A=2, B=601", "A=3", "A=5, B=582", "A=1, B=683",
                "0xCA, 0x12, 0x00", "0x03, 0x00, 0x00",
                "0x35, 0x12, 0x00", "0x59, 0x15, 0x00",
                "Размер двоичного файла: 12 байт",
            ])

    def read_dump(self, example, start, end):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "program.bin"
            xml = Path(folder) / "memory.xml"
            self.call("assembler", f"examples/{example}.json", binary)
            self.call("interpreter", binary, xml, start, end)
            root = ET.parse(xml).getroot()
            self.assertEqual(root.tag, "memory")
            bounds = {"start": str(start), "end": str(end)}
            self.assertEqual(root.attrib, bounds)
            cells = {}
            for node in root:
                self.assertEqual(node.tag, "cell")
                cells[int(node.attrib["address"])] = int(node.text)
            self.assertEqual(list(cells), list(range(start, end + 1)))
            return list(cells.values())

    def test_copy_array(self):
        self.assertEqual(self.read_dump("copy", 20, 42),
                         [7, 18, 42] + [0] * 17 + [7, 18, 42])

    def test_not_saves_result_and_keeps_accumulator(self):
        self.assertEqual(self.read_dump("not", 10, 11), [-43, 42])

    def test_three_vectors(self):
        cases = {
            "vector-ascending": [-1, -2, -3, -4, -5, -6, -7, -8, -9, -10],
            "vector-bits": [
                -2, -4, -8, -16, -32, -64, -128, -256, -512, -1024,
            ],
            "vector-mixed": [
                -602, -43, -1, -512, -9, -74, -901, -3, -17, -256,
            ],
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(self.read_dump(name, 100, 109), expected)

    def test_maximum_operands_round_trip(self):
        source = (
            '[{"op":"load","value":1023},'
            '{"op":"write","address":2097151}]'
        )
        program = parse_program(source)
        self.assertEqual([decode(encode(item)) for item in program], program)

    def test_invalid_source(self):
        for source in (
            "{}",
            '[{"op":"read","address":1}]',
            '[{"op":"load","value":true}]',
            '[{"op":"load","value":1024}]', '[{"op":"not","address":2097152}]',
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)

    def test_invalid_machine_code(self):
        for binary in ("02", "00 00 00", "0B 00 00", "02 20 00"):
            with self.subTest(binary=binary), self.assertRaisesRegex(
                ValueError, "смещение 0"
            ):
                run(bytes.fromhex(binary))
