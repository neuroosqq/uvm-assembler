"""Преобразование команд УВМ в машинный код и обратно."""
from src.errors import VmError
from src.isa import INSTRUCTION_SIZE, LAYOUTS, OPCODE, Instruction

BYTE_ORDER = "little"
INITIAL_VALUE = 0


def encode(instruction):
    """Упаковать команду в 12 байт (порядок байт little-endian)."""
    value = INITIAL_VALUE
    for field in LAYOUTS[instruction.opcode]:
        value |= instruction.fields[field.name] << field.shift
    return value.to_bytes(INSTRUCTION_SIZE, BYTE_ORDER)


def encode_program(program):
    """Упаковать список команд в машинный код."""
    return b"".join(encode(instruction) for instruction in program)


def decode(data):
    """Распаковать 12 байт в команду (промежуточное представление)."""
    if len(data) != INSTRUCTION_SIZE:
        raise VmError(f"команда должна занимать {INSTRUCTION_SIZE} байт")
    value = int.from_bytes(data, BYTE_ORDER)
    opcode = value & OPCODE.max_value
    layout = LAYOUTS.get(opcode)
    if layout is None:
        raise VmError(f"неизвестный код операции: {opcode}")
    fields = {
        field.name: (value >> field.shift) & field.max_value
        for field in layout
    }
    return Instruction(fields)