"""Командная строка ассемблера УВМ."""
import argparse
import sys

from src.asm_parser import load_source, parse_program
from src.errors import AppError
from src.isa import format_fields

EXIT_OK = 0
EXIT_ERROR = 1


def build_parser():
    """Создать парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="asm_cli", description="Ассемблер учебной виртуальной машины."
    )
    parser.add_argument("source", help="путь к исходному файлу (JSON)")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "-t", "--test", action="store_true",
        help="режим тестирования: вывести результат на экран",
    )
    return parser


def print_fields(program):
    """Вывести промежуточное представление (только этап 1)."""
    for instruction in program:
        print(format_fields(instruction))


def run(args):
    """Ассемблировать программу."""
    program = parse_program(load_source(args.source))
    if args.test:
        print_fields(program)


def main(argv=None):
    """Запустить ассемблер и вернуть код завершения."""
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except AppError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())