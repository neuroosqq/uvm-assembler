"""Тесты машинного кода: байты из спецификации УВМ."""
import unittest
from pathlib import Path

from src.asm_cli import format_bytes
from src.asm_parser import load_source, parse_program
from src.codec import decode, encode, encode_program
from src.errors import VmError
from src.isa import Instruction

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"

SPEC_BYTES = [
    "0xE6, 0x49, 0x01, 0x00, 0x00, 0x19, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00",
    "0xD7, 0xB8, 0x03, 0x00, 0xA0, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00",
    "0xAC, 0x0A, 0x00, 0x00, 0x10, 0x34, 0x05, 0x00, 0x00, 0x00, 0x00, 0x00",
    "0x03, 0xE2, 0x01, 0x00, 0x60, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00",
]


class SpecBytesTest(unittest.TestCase):
    """Результат кодирования совпадает со спецификацией."""

    def test_spec_file(self):
        program = parse_program(load_source(EXAMPLES / "spec_tests.json"))
        result = [format_bytes(encode(item)) for item in program]
        self.assertEqual(result, SPEC_BYTES)

    def test_program_size(self):
        program = parse_program(load_source(EXAMPLES / "spec_tests.json"))
        self.assertEqual(len(encode_program(program)), 4 * 12)


class DecodeTest(unittest.TestCase):
    """Обратное преобразование байтов в команду."""

    def test_roundtrip(self):
        program = parse_program(load_source(EXAMPLES / "spec_tests.json"))
        for instruction in program:
            self.assertEqual(decode(encode(instruction)), instruction)

    def test_unknown_opcode(self):
        with self.assertRaises(VmError):
            decode(bytes([99]) + bytes(11))

    def test_wrong_size(self):
        with self.assertRaises(VmError):
            decode(b"\x00\x01")

    def test_fields(self):
        data = encode(Instruction({"A": 3, "B": 482, "C": 54}))
        self.assertEqual(decode(data).fields, {"A": 3, "B": 482, "C": 54})