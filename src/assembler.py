"""Ассемблер УВМ для варианта 11."""

import argparse
import sys
from pathlib import Path

from .assembly import parse_program
from .machine_code import encode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="исходная программа JSON")
    parser.add_argument("output", type=Path, help="выходной двоичный файл")
    parser.add_argument("--test", action="store_true", help="показать байты")
    parser.add_argument(
        "--fields", action="store_true", help="показать поля команд A и B"
    )
    args = parser.parse_args()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8-sig"))
        chunks = [encode(instruction) for instruction in program]
        binary = b"".join(chunks)
        args.output.write_bytes(binary)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    if args.fields:
        for instruction in program:
            print(instruction.fields())
    if args.test:
        for chunk in chunks:
            print(", ".join(f"0x{byte:02X}" for byte in chunk))
    print(f"Размер двоичного файла: {len(binary)} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main())
