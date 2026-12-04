"""Поиск самого высокого супергероя по полу и наличию работы.

Источник данных: https://akabab.github.io/superhero-api/
"""
import re

import requests

API_URL = "https://akabab.github.io/superhero-api/api/all.json"
REQUEST_TIMEOUT = 15

# Значения, которыми API обозначает «нет данных».
_EMPTY_VALUES = {"", "-", None}

_HEIGHT_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(cm|meters?|m)\s*$", re.IGNORECASE)


def fetch_heroes(url=API_URL, timeout=REQUEST_TIMEOUT):
    """Загружает список всех героев из API."""
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.json()


def parse_height_cm(hero):
    """Возвращает рост героя в сантиметрах (float) или None, если рост неизвестен.

    В API рост — список вида ["6'8", "203 cm"] (иногда "4.62 meters").
    Нулевой или нераспознанный рост считается неизвестным.
    """
    height = (hero.get("appearance") or {}).get("height")
    if not isinstance(height, (list, tuple)):
        return None
    for item in height:
        match = _HEIGHT_RE.match(str(item))
        if not match:
            continue
        value = float(match.group(1))
        cm = value if match.group(2).lower() == "cm" else value * 100
        return cm if cm > 0 else None
    return None


def has_job(hero):
    """True, если у героя указан род занятий."""
    occupation = (hero.get("work") or {}).get("occupation")
    if isinstance(occupation, str):
        occupation = occupation.strip()
    return occupation not in _EMPTY_VALUES


def find_tallest_hero(gender, has_work, heroes=None):
    """Возвращает самого высокого героя с заданным полом и наличием работы.

    :param gender: пол, как в API: "Male", "Female" или "-" (регистр не важен).
    :param has_work: True — только герои с работой, False — только без работы.
    :param heroes: готовый список героев (если не передан — берётся из API).
    :return: словарь героя или None, если подходящих героев нет.
    """
    if not isinstance(gender, str):
        raise TypeError("gender должен быть строкой")
    if not isinstance(has_work, bool):
        raise TypeError("has_work должен быть bool")

    if heroes is None:
        heroes = fetch_heroes()

    wanted = gender.strip().lower()
    best, best_height = None, None
    for hero in heroes:
        appearance_gender = (hero.get("appearance") or {}).get("gender")
        if str(appearance_gender).strip().lower() != wanted:
            continue
        if has_job(hero) != has_work:
            continue
        height = parse_height_cm(hero)
        if height is None:
            continue
        if best_height is None or height > best_height:
            best, best_height = hero, height
    return best
