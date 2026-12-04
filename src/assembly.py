"""Разбор исходной программы и промежуточное представление УВМ."""

import json
from dataclasses import dataclass


OPERATIONS = {
    "load": (2, "value", 10),
    "read": (3, None, 0),
    "write": (5, "address", 21),
    "not": (1, "address", 21),
}
BY_OPCODE = {code: (field, bits) for code, field, bits in OPERATIONS.values()}
MEMORY_SIZE = 1 << 21


@dataclass(frozen=True)
class Instruction:
    opcode: int
    operand: int | None = None

    def fields(self):
        result = f"A={self.opcode}"
        if self.operand is not None:
            result += f", B={self.operand}"
        return result


def parse_instruction(item):
    if not isinstance(item, dict) or not isinstance(item.get("op"), str):
        raise ValueError("ожидался объект со строковым полем op")
    if item["op"] not in OPERATIONS:
        raise ValueError(f"неизвестная команда {item['op']!r}")
    opcode, field, bits = OPERATIONS[item["op"]]
    expected = {"op"} if field is None else {"op", field}
    if item.keys() != expected:
        raise ValueError(f"ожидались поля {', '.join(sorted(expected))}")
    operand = item.get(field)
    if field is not None:
        if type(operand) is not int or not 0 <= operand < (1 << bits):
            maximum = (1 << bits) - 1
            raise ValueError(f"{field} должно быть целым от 0 до {maximum}")
    return Instruction(opcode, operand)


def parse_program(source):
    items = json.loads(source)
    if not isinstance(items, list):
        raise ValueError("программа должна быть массивом JSON")
    program = []
    for index, item in enumerate(items, 1):
        try:
            program.append(parse_instruction(item))
        except ValueError as error:
            raise ValueError(f"команда {index}: {error}") from error
    return program
