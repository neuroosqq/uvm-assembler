"""Командная строка ассемблера УВМ."""
import argparse
import sys
from pathlib import Path

from src.asm_parser import load_source, parse_program
from src.codec import encode
from src.errors import AppError, AsmError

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
        help="режим тестирования: вывести байты команд на экран",
    )
    return parser


def format_bytes(data):
    """Представить байты как '0xE6, 0x49, ...'."""
    return ", ".join(f"0x{byte:02X}" for byte in data)


def write_binary(path, data):
    """Записать машинный код в двоичный файл."""
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as out:
            out.write(data)
    except OSError as error:
        raise AsmError(f"не удалось записать {path}: {error}") from error


def run(args):
    """Ассемблировать программу и записать результат."""
    program = parse_program(load_source(args.source))
    chunks = [encode(instruction) for instruction in program]
    write_binary(args.output, b"".join(chunks))
    print(f"Ассемблировано команд: {len(program)}")
    if args.test:
        for chunk in chunks:
            print(format_bytes(chunk))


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