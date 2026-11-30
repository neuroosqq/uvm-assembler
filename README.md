# uvm-assembler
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