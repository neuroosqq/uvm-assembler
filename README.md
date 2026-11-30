# uvm-assembler

## Общее описание
Ассемблер и интерпретатор учебной виртуальной машины (УВМ, вариант 30).
Ассемблер переводит программу из JSON в бинарный файл (команды по
12 байт), интерпретатор выполняет бинарный файл над единой памятью
команд и данных и сохраняет дамп памяти в CSV.

## Язык ассемблера
Программа это JSON-массив команд. У каждой команды ключ `op` и
операнды (все обязательны, лишние ключи запрещены, значения целые).

| Команда | Операнды | Действие |
|---------|----------|----------|
| `load` | `address`, `value` (0..2047) | `mem[address] = value` |
| `read` | `source`, `target` | `mem[target] = mem[mem[source]]` |
| `write` | `source`, `offset` (0..63), `pointer` | `mem[mem[pointer] + offset] = mem[source]` |
| `popcnt` | `source`, `target` | `mem[target] = popcnt(mem[source])` |

Адреса от 0 до 268435455 (28 бит). Пример:
```
[{"op": "load", "address": 329, "value": 400}]
```
Внутреннее представление: словарь полей `{"A": 230, "B": 329, "C": 400}`.

## Функции и настройки
Модули `src/`: `isa.py` (формат команд), `asm_parser.py` (JSON в
команды), `codec.py` (команды в байты и обратно), `asm_cli.py`
(ассемблер), `memory.py` (память 65536 ячеек), `machine.py`
(интерпретатор), `dump.py` (CSV), `vm_cli.py` (интерпретатор, CLI).

Ассемблер: `python -m src.asm_cli SOURCE OUTPUT [-t]`
- `SOURCE`: исходный JSON; `OUTPUT`: бинарный файл;
- `-t, --test`: вывести байты каждой команды на экран.

Интерпретатор: `python -m src.vm_cli BINARY DUMP -r START:END`
- `BINARY`: бинарный файл; `DUMP`: CSV-файл дампа;
- `-r, --range`: диапазон адресов дампа (END не включается).

Память единая: программа загружается с адреса 0 (по байту в ячейке),
данные нужно размещать за кодом.

## Сборка и тесты
Нужен Python 3.9+, сторонние библиотеки не требуются.
```
python -m unittest discover -s tests -t .
```
(или `make test`).

## Примеры использования
```
python -m src.asm_cli examples/spec_tests.json out/spec.bin --test
python -m src.asm_cli examples/vector_1.json out/v1.bin
python -m src.vm_cli out/v1.bin out/v1.csv --range 200:205
```
(вставьте сюда вывод команд)