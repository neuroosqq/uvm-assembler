"""Тесты модели памяти и дампа."""
import csv
import tempfile
import unittest
from pathlib import Path

from src.dump import write_dump
from src.errors import VmError
from src.memory import Memory
from src.vm_cli import parse_range


class MemoryTest(unittest.TestCase):
    """Чтение, запись и границы памяти."""

    def test_write_read(self):
        memory = Memory(16)
        memory.write(5, 42)
        self.assertEqual(memory.read(5), 42)

    def test_out_of_range(self):
        memory = Memory(16)
        with self.assertRaises(VmError):
            memory.read(16)
        with self.assertRaises(VmError):
            memory.write(-1, 1)

    def test_bytes_roundtrip(self):
        memory = Memory(16)
        memory.load_bytes(2, b"\x01\x02\x03")
        self.assertEqual(memory.read_bytes(2, 3), b"\x01\x02\x03")

    def test_dump(self):
        memory = Memory(16)
        memory.write(3, 9)
        self.assertEqual(memory.dump(2, 5), [(2, 0), (3, 9), (4, 0)])

    def test_bad_dump_range(self):
        with self.assertRaises(VmError):
            Memory(16).dump(5, 5)
        with self.assertRaises(VmError):
            Memory(16).dump(0, 17)


class DumpFileTest(unittest.TestCase):
    """CSV-дамп и разбор диапазона."""

    def test_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dump.csv"
            write_dump(path, [(1, 10), (2, 20)])
            with open(path, encoding="utf-8", newline="") as source:
                rows = list(csv.reader(source))
        self.assertEqual(rows, [["address", "value"], ["1", "10"], ["2", "20"]])

    def test_parse_range(self):
        self.assertEqual(parse_range("200:221"), (200, 221))

    def test_parse_range_errors(self):
        for bad in ("200", "a:b", "10:5", ":", "5:5"):
            with self.assertRaises(VmError):
                parse_range(bad)