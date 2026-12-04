"""Вывод промежуточного представления ассемблера варианта 11."""

import argparse
import sys
from pathlib import Path

from .assembly import parse_program


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="исходная программа JSON")
    cli.add_argument("output", type=Path, help="путь для машинного кода")
    cli.add_argument("--test", action="store_true", help="показать поля A и B")
    args = cli.parse_args()
    try:
        source = args.source.read_text(encoding="utf-8-sig")
        instructions = parse_program(source)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    if args.test:
        for item in instructions:
            print(item.fields())
    print(f"Разобрано команд: {len(instructions)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
