"""Интерпретатор УВМ: цикл выполнения команд."""
from src.codec import decode
from src.errors import VmError
from src.isa import (
    INSTRUCTION_SIZE, OP_LOAD, OP_POPCNT, OP_READ, OP_WRITE,
)
from src.memory import Memory

PROGRAM_START = 0
ONE_BIT = "1"


def popcount(value):
    """Число единичных бит в двоичной записи числа."""
    return bin(value).count(ONE_BIT)


class Machine:
    """Виртуальная машина с единой памятью команд и данных."""

    def __init__(self, memory=None):
        """Создать машину; память по умолчанию пустая."""
        self.memory = memory if memory is not None else Memory()
        self.executed = 0
        self._code_size = 0
        self._handlers = {
            OP_LOAD: self._load,
            OP_READ: self._read,
            OP_WRITE: self._write,
            OP_POPCNT: self._popcnt,
        }

    def load_program(self, code):
        """Поместить машинный код в память с адреса PROGRAM_START."""
        if len(code) % INSTRUCTION_SIZE:
            raise VmError(
                f"размер программы не кратен {INSTRUCTION_SIZE} байтам"
            )
        self.memory.load_bytes(PROGRAM_START, code)
        self._code_size = len(code)

    def run(self):
        """Выполнить команды одну за другой до конца программы."""
        counter = PROGRAM_START
        while counter < PROGRAM_START + self._code_size:
            data = self.memory.read_bytes(counter, INSTRUCTION_SIZE)
            self.execute(decode(data))
            counter += INSTRUCTION_SIZE
            self.executed += 1

    def execute(self, instruction):
        """Выполнить одну команду."""
        handler = self._handlers.get(instruction.opcode)
        if handler is None:
            raise VmError(f"команда {instruction.opcode} не поддерживается")
        handler(instruction.fields)

    def _load(self, fields):
        """Загрузка константы: память[B] = C."""
        self.memory.write(fields["B"], fields["C"])

    def _read(self, fields):
        """Чтение: память[C] = память[память[B]]."""
        address = self.memory.read(fields["B"])
        self.memory.write(fields["C"], self.memory.read(address))

    def _write(self, fields):
        """Запись: память[память[D] + C] = память[B]."""
        base = self.memory.read(fields["D"])
        value = self.memory.read(fields["B"])
        self.memory.write(base + fields["C"], value)

    def _popcnt(self, fields):
        """Унарная операция: память[C] = popcnt(память[B])."""
        value = self.memory.read(fields["B"])
        self.memory.write(fields["C"], popcount(value))