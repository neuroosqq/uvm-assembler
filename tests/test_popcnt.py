"""Тесты команды popcnt()."""
import unittest

from src.machine import popcount
from tests.test_machine import run_example, run_program


class PopcountTest(unittest.TestCase):
    """Подсчёт единичных бит."""

    def test_popcount(self):
        self.assertEqual(popcount(0), 0)
        self.assertEqual(popcount(255), 8)
        self.assertEqual(popcount(1000), 6)
        self.assertEqual(popcount(2 ** 32 - 1), 32)

    def test_command_to_other_cell(self):
        machine = run_example("popcnt_test.json")
        result = [machine.memory.read(address) for address in range(200, 206)]
        self.assertEqual(result, [255, 8, 1000, 6, 0, 0])

    def test_command_in_place(self):
        machine = run_program([
            {"op": "load", "address": 300, "value": 7},
            {"op": "popcnt", "source": 300, "target": 300},
        ])
        self.assertEqual(machine.memory.read(300), 3)