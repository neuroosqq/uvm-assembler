"""Спецификация учебной виртуальной машины (УВМ)."""
from dataclasses import dataclass

INSTRUCTION_SIZE = 12
OPCODE_FIELD = "A"
MIN_VALUE = 0

OP_LOAD = 230
OP_READ = 215
OP_WRITE = 172
OP_POPCNT = 3

ADDRESS_SHIFT = 8
ADDRESS_WIDTH = 28
OPERAND_SHIFT = 36
OFFSET_SHIFT = 42


@dataclass(frozen=True)
class Field:
    """Поле команды: имя, сдвиг и ширина в битах."""

    name: str
    shift: int
    width: int

    @property
    def max_value(self):
        """Наибольшее значение, помещающееся в поле."""
        return (1 << self.width) - 1

    def contains(self, value):
        """Помещается ли значение в поле."""
        return MIN_VALUE <= value <= self.max_value


OPCODE = Field(OPCODE_FIELD, 0, 8)
FIELD_B = Field("B", ADDRESS_SHIFT, ADDRESS_WIDTH)
ADDRESS_C = Field("C", OPERAND_SHIFT, ADDRESS_WIDTH)
CONSTANT_C = Field("C", OPERAND_SHIFT, 11)
OFFSET_C = Field("C", OPERAND_SHIFT, 6)
ADDRESS_D = Field("D", OFFSET_SHIFT, ADDRESS_WIDTH)

LAYOUTS = {
    OP_LOAD: (OPCODE, FIELD_B, CONSTANT_C),
    OP_READ: (OPCODE, FIELD_B, ADDRESS_C),
    OP_WRITE: (OPCODE, FIELD_B, OFFSET_C, ADDRESS_D),
    OP_POPCNT: (OPCODE, FIELD_B, ADDRESS_C),
}


@dataclass
class Instruction:
    """Команда в промежуточном представлении: словарь полей A, B, C, D."""

    fields: dict

    @property
    def opcode(self):
        """Код операции (поле A)."""
        return self.fields[OPCODE_FIELD]


def format_fields(instruction):
    """Представить команду как 'A=230, B=329, C=400'."""
    return ", ".join(
        f"{name}={value}" for name, value in instruction.fields.items()
    )