"""Тесты тестовой задачи: popcnt() над вектором длины 5."""
import unittest

from tests.test_machine import run_example

VECTOR_START = 200
VECTOR_LENGTH = 5

CASES = {
    "vector_1.json": [3, 8, 10, 0, 1],
    "vector_2.json": [1, 1, 2, 1, 2],
    "vector_3.json": [11, 1, 4, 4, 6],
}


class VectorPopcntTest(unittest.TestCase):
    """Результат popcnt записан в исходный вектор."""

    def test_examples(self):
        for name, expected in CASES.items():
            machine = run_example(name)
            result = [
                machine.memory.read(VECTOR_START + index)
                for index in range(VECTOR_LENGTH)
            ]
            self.assertEqual(result, expected, name)