# Superhero API: самый высокий герой

Функция `find_tallest_hero(gender, has_work)` (файл `superhero.py`) загружает данные
из [superhero-api](https://akabab.github.io/superhero-api/) и возвращает самого высокого
героя с заданным полом и наличием работы.

```python
from superhero import find_tallest_hero

hero = find_tallest_hero("Female", True)   # словарь героя или None
print(hero["name"])
```

- `gender` — `"Male"`, `"Female"` или `"-"` (регистр не важен);
- `has_work` — `True` (род занятий указан) / `False` (в API стоит `-`);
- рост берётся в см (значения в метрах пересчитываются), герои без роста пропускаются;
- если подходящих героев нет — возвращается `None`; при равном росте — первый в списке;
- неверные типы аргументов вызывают `TypeError`.

## Запуск тестов

Нужен Python 3.9+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

Основные тесты работают без интернета (API замокано). Один интеграционный тест
(`-m integration`) обращается к реальному API и пропускается, если сеть недоступна:

```bash
pytest -m "not integration"   # только офлайн-тесты
pytest -m integration         # только тест с реальным API
```

## Структура

- `superhero.py` — функция и вспомогательные методы
- `tests/test_superhero.py` — тесты
- `requirements.txt` — зависимости
