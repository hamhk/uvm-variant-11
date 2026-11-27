"""Интерпретатор трёхбайтового машинного кода УВМ."""

import argparse
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from .assembly import MEMORY_SIZE
from .machine_code import WORD_BYTES, decode


@dataclass
class Machine:
    accumulator: int = 0
    memory: dict[int, int] = field(default_factory=dict)

    def execute(self, instruction):
        opcode, operand = instruction.opcode, instruction.operand
        match opcode:
            case 2:
                self.accumulator = operand
            case 3:
                if not 0 <= self.accumulator < MEMORY_SIZE:
                    raise ValueError(f"недопустимый адрес {self.accumulator}")
                self.accumulator = self.memory.get(self.accumulator, 0)
            case 5:
                self.memory[operand] = self.accumulator
            case 1:
                self.memory[operand] = ~self.accumulator
            case _:
                raise ValueError(f"неподдерживаемая команда A={opcode}")


def run(program):
    machine = Machine()
    for offset in range(0, len(program), WORD_BYTES):
        try:
            instruction = decode(program[offset:offset + WORD_BYTES])
            machine.execute(instruction)
        except ValueError as error:
            raise ValueError(f"смещение {offset}: {error}") from error
    return machine


def dump_xml(memory, start, end, output):
    root = ET.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = ET.SubElement(root, "cell", address=str(address))
        cell.text = str(memory.get(address, 0))
    tree = ET.ElementTree(root)
    ET.indent(tree)
    tree.write(output, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path, help="бинарная программа")
    parser.add_argument("output", type=Path, help="выходной XML-дамп")
    parser.add_argument("start", type=int, help="первый адрес диапазона")
    parser.add_argument("end", type=int, help="последний адрес диапазона")
    args = parser.parse_args()
    if not 0 <= args.start <= args.end < MEMORY_SIZE:
        parser.error(f"требуется 0 <= start <= end < {MEMORY_SIZE}")
    try:
        machine = run(args.program.read_bytes())
        dump_xml(machine.memory, args.start, args.end, args.output)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
