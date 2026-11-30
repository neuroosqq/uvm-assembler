"""Тесты интерпретатора: загрузка, чтение, запись, копирование."""
import unittest
from pathlib import Path

from src.asm_parser import load_source, parse_program
from src.codec import encode_program
from src.errors import VmError
from src.machine import Machine

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def run_program(commands):
    """Ассемблировать список JSON-команд и выполнить на новой машине."""
    machine = Machine()
    machine.load_program(encode_program(parse_program(commands)))
    machine.run()
    return machine


def run_example(name):
    """Выполнить программу из папки examples."""
    return run_program(load_source(EXAMPLES / name))


class BasicCommandsTest(unittest.TestCase):
    """Каждая команда по отдельности."""

    def test_load(self):
        machine = run_program(
            [{"op": "load", "address": 500, "value": 7}]
        )
        self.assertEqual(machine.memory.read(500), 7)

    def test_read(self):
        machine = run_example("read_test.json")
        self.assertEqual(machine.memory.read(320), 77)

    def test_write_with_offset(self):
        machine = run_program([
            {"op": "load", "address": 500, "value": 5},
            {"op": "load", "address": 501, "value": 600},
            {"op": "write", "source": 500, "offset": 3, "pointer": 501},
        ])
        self.assertEqual(machine.memory.read(603), 5)

    def test_executed_counter(self):
        machine = run_example("read_test.json")
        self.assertEqual(machine.executed, 3)


class CopyArrayTest(unittest.TestCase):
    """Копирование массива с одного адреса на другой."""

    def test_copy(self):
        machine = run_example("copy_array.json")
        source = [machine.memory.read(200 + i) for i in range(5)]
        target = [machine.memory.read(210 + i) for i in range(5)]
        self.assertEqual(source, [11, 22, 33, 44, 55])
        self.assertEqual(target, source)


class ErrorsTest(unittest.TestCase):
    """Ошибки выполнения."""

    def test_bad_program_size(self):
        with self.assertRaises(VmError):
            Machine().load_program(b"\x00" * 13)

    def test_address_out_of_memory(self):
        with self.assertRaises(VmError):
            run_program([{"op": "load", "address": 70000, "value": 1}])