"""Тесты разбора языка ассемблера и промежуточного представления."""
import unittest
from pathlib import Path

from src.asm_parser import load_source, parse_program
from src.errors import AsmError
from src.isa import format_fields

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def fields_of(commands):
    """Получить строки 'A=.., B=..' для списка JSON-команд."""
    return [format_fields(item) for item in parse_program(commands)]


class SpecFieldsTest(unittest.TestCase):
    """Поля команд совпадают с тестами из спецификации УВМ."""

    def test_load(self):
        cmd = [{"op": "load", "address": 329, "value": 400}]
        self.assertEqual(fields_of(cmd), ["A=230, B=329, C=400"])

    def test_read(self):
        cmd = [{"op": "read", "source": 952, "target": 170}]
        self.assertEqual(fields_of(cmd), ["A=215, B=952, C=170"])

    def test_write(self):
        cmd = [{"op": "write", "source": 10, "offset": 1, "pointer": 333}]
        self.assertEqual(fields_of(cmd), ["A=172, B=10, C=1, D=333"])

    def test_popcnt(self):
        cmd = [{"op": "popcnt", "source": 482, "target": 54}]
        self.assertEqual(fields_of(cmd), ["A=3, B=482, C=54"])

    def test_spec_file(self):
        program = parse_program(load_source(EXAMPLES / "spec_tests.json"))
        self.assertEqual(len(program), 4)


class ErrorsTest(unittest.TestCase):
    """Обработка ошибок в тексте программы."""

    def test_not_a_list(self):
        with self.assertRaises(AsmError):
            parse_program({"op": "load"})

    def test_unknown_operation(self):
        with self.assertRaises(AsmError):
            parse_program([{"op": "jump"}])

    def test_missing_field(self):
        with self.assertRaises(AsmError):
            parse_program([{"op": "load", "address": 1}])

    def test_extra_field(self):
        cmd = {"op": "popcnt", "source": 1, "target": 2, "x": 3}
        with self.assertRaises(AsmError):
            parse_program([cmd])

    def test_value_too_big(self):
        cmd = {"op": "load", "address": 1, "value": 2048}
        with self.assertRaises(AsmError):
            parse_program([cmd])

    def test_offset_too_big(self):
        cmd = {"op": "write", "source": 1, "offset": 64, "pointer": 2}
        with self.assertRaises(AsmError):
            parse_program([cmd])

    def test_negative_and_bool(self):
        for bad in (-1, True, "5", 1.5):
            cmd = {"op": "load", "address": bad, "value": 1}
            with self.assertRaises(AsmError):
                parse_program([cmd])

    def test_missing_file(self):
        with self.assertRaises(AsmError):
            load_source("no_such_file.json")