"""Упаковка и проверка трёхбайтовых команд."""

from .assembly import BY_OPCODE, Instruction


WORD_BYTES = 3


def encode(instruction):
    word = instruction.opcode | ((instruction.operand or 0) << 3)
    return word.to_bytes(WORD_BYTES, "little")


def decode(chunk):
    if len(chunk) != WORD_BYTES:
        raise ValueError("неполная трёхбайтовая команда")
    word = int.from_bytes(chunk, "little")
    opcode = word & 0b111
    if opcode not in BY_OPCODE:
        raise ValueError(f"неизвестный код операции A={opcode}")
    field, bits = BY_OPCODE[opcode]
    operand = word >> 3
    if operand >= 1 << bits:
        raise ValueError("ненулевые зарезервированные биты")
    return Instruction(opcode, operand if field else None)
