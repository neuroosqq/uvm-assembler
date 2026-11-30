"""Модель памяти УВМ: единая память команд и данных."""
from src.errors import VmError

MEMORY_SIZE = 65536
MIN_ADDRESS = 0
BYTE_MASK = 0xFF
WORD_MASK = 0xFFFFFFFF
EMPTY_CELL = 0


class Memory:
    """Массив ячеек: в нём лежат и команды (по байту), и данные."""

    def __init__(self, size=MEMORY_SIZE):
        """Создать память из size пустых ячеек."""
        self._cells = [EMPTY_CELL] * size

    @property
    def size(self):
        """Число ячеек памяти."""
        return len(self._cells)

    def _check(self, address):
        """Проверить, что адрес лежит внутри памяти."""
        if not MIN_ADDRESS <= address < self.size:
            raise VmError(
                f"адрес {address} вне памяти ({MIN_ADDRESS}..{self.size - 1})"
            )

    def read(self, address):
        """Прочитать значение ячейки."""
        self._check(address)
        return self._cells[address]

    def write(self, address, value):
        """Записать значение (32 бита) в ячейку."""
        self._check(address)
        self._cells[address] = value & WORD_MASK

    def load_bytes(self, start, data):
        """Разместить байты (код программы) начиная с адреса start."""
        for offset, byte in enumerate(data):
            self.write(start + offset, byte)

    def read_bytes(self, start, count):
        """Прочитать count ячеек как байты (для выборки команды)."""
        return bytes(
            self.read(start + offset) & BYTE_MASK for offset in range(count)
        )

    def dump(self, start, end):
        """Вернуть пары (адрес, значение) для диапазона [start, end)."""
        if start >= end:
            raise VmError("начало диапазона должно быть меньше конца")
        self._check(start)
        self._check(end - 1)
        return [
            (address, self._cells[address])
            for address in range(start, end)
        ]