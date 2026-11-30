"""Разбор программы на языке ассемблера УВМ (формат JSON)."""
import json

from src.errors import AsmError
from src.isa import (
    LAYOUTS, OP_LOAD, OP_POPCNT, OP_READ, OP_WRITE, OPCODE_FIELD,
    Instruction,
)

OP_KEY = "op"

MNEMONICS = {
    "load": (OP_LOAD, {"address": "B", "value": "C"}),
    "read": (OP_READ, {"source": "B", "target": "C"}),
    "write": (OP_WRITE, {"source": "B", "offset": "C", "pointer": "D"}),
    "popcnt": (OP_POPCNT, {"source": "B", "target": "C"}),
}


def load_source(path):
    """Прочитать JSON-файл с программой."""
    try:
        with open(path, encoding="utf-8") as source:
            return json.load(source)
    except OSError as error:
        raise AsmError(f"не удалось прочитать {path}: {error}") from error
    except ValueError as error:
        raise AsmError(f"{path}: некорректный JSON: {error}") from error


def parse_program(data):
    """Преобразовать JSON-массив команд в список Instruction."""
    if not isinstance(data, list):
        raise AsmError("программа должна быть JSON-массивом команд")
    return [
        parse_command(item, number)
        for number, item in enumerate(data, start=1)
    ]


def parse_command(item, number):
    """Преобразовать одну JSON-команду в Instruction."""
    if not isinstance(item, dict):
        raise AsmError(f"команда {number}: ожидается JSON-объект")
    name = item.get(OP_KEY)
    if not isinstance(name, str) or name not in MNEMONICS:
        raise AsmError(f"команда {number}: неизвестная операция {name!r}")
    opcode, operands = MNEMONICS[name]
    check_keys(item, operands, number)
    fields = {OPCODE_FIELD: opcode}
    for key, field_name in operands.items():
        field = find_field(opcode, field_name)
        fields[field_name] = check_value(item[key], field, key, number)
    return Instruction(fields)


def check_keys(item, operands, number):
    """Проверить, что заданы все операнды и нет лишних ключей."""
    missing = set(operands) - set(item)
    extra = set(item) - set(operands) - {OP_KEY}
    if missing:
        raise AsmError(
            f"команда {number}: не хватает полей {sorted(missing)}"
        )
    if extra:
        raise AsmError(f"команда {number}: лишние поля {sorted(extra)}")


def find_field(opcode, name):
    """Найти описание поля по имени в формате команды."""
    for field in LAYOUTS[opcode]:
        if field.name == name:
            return field
    raise AsmError(f"в формате команды нет поля {name}")


def check_value(value, field, key, number):
    """Проверить, что значение целое и помещается в поле."""
    is_int = isinstance(value, int) and not isinstance(value, bool)
    if not is_int:
        raise AsmError(f"команда {number}: '{key}' должно быть целым")
    if not field.contains(value):
        raise AsmError(
            f"команда {number}: '{key}'={value} не помещается в поле "
            f"{field.name} ({field.width} бит, максимум {field.max_value})"
        )
    return value