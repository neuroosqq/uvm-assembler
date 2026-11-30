"""Командная строка интерпретатора УВМ."""
import argparse
import sys

from src.dump import write_dump
from src.errors import AppError, VmError
from src.machine import Machine

EXIT_OK = 0
EXIT_ERROR = 1
RANGE_SEPARATOR = ":"


def build_parser():
    """Создать парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="vm_cli", description="Интерпретатор учебной виртуальной машины."
    )
    parser.add_argument("binary", help="путь к бинарному файлу программы")
    parser.add_argument("dump", help="путь к CSV-файлу с дампом памяти")
    parser.add_argument(
        "-r", "--range", required=True, dest="addr_range",
        metavar="START:END",
        help="диапазон адресов дампа, END не включается (например 200:221)",
    )
    return parser


def parse_range(text):
    """Разобрать диапазон 'START:END' в пару целых чисел."""
    start_text, _, end_text = text.partition(RANGE_SEPARATOR)
    try:
        start, end = int(start_text), int(end_text)
    except ValueError as error:
        raise VmError(f"диапазон {text!r}: ожидается START:END") from error
    if start >= end:
        raise VmError(f"диапазон {text!r}: START должен быть меньше END")
    return start, end


def read_binary(path):
    """Прочитать бинарный файл программы."""
    try:
        with open(path, "rb") as source:
            return source.read()
    except OSError as error:
        raise VmError(f"не удалось прочитать {path}: {error}") from error


def run(args):
    """Загрузить программу, выполнить её и сохранить дамп памяти."""
    start, end = parse_range(args.addr_range)
    machine = Machine()
    machine.load_program(read_binary(args.binary))
    machine.run()
    write_dump(args.dump, machine.memory.dump(start, end))
    print(f"Выполнено команд: {machine.executed}")
    print(f"Дамп памяти [{start}:{end}) сохранён в {args.dump}")


def main(argv=None):
    """Запустить интерпретатор и вернуть код завершения."""
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except AppError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())