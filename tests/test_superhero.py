from unittest import mock

import pytest
import requests

import superhero
from superhero import find_tallest_hero, has_job, parse_height_cm


def make_hero(name, gender, height, occupation):
    return {
        "name": name,
        "appearance": {"gender": gender, "height": height},
        "work": {"occupation": occupation},
    }


HEROES = [
    make_hero("Short Man Job", "Male", ["5'9", "175 cm"], "Teacher"),
    make_hero("Tall Man Job", "Male", ["6'8", "203 cm"], "Engineer"),
    make_hero("Giant Man NoJob", "Male", ["8'0", "244 cm"], "-"),
    make_hero("Woman Job", "Female", ["5'5", "165 cm"], "Doctor"),
    make_hero("Tall Woman Job", "Female", ["6'2", "188 cm"], "Pilot"),
    make_hero("Tall Woman NoJob", "Female", ["6'0", "183 cm"], "-"),
    make_hero("Alien Job", "-", ["7'0", "213 cm"], "Wanderer"),
    make_hero("Alien NoJob", "-", ["9'0", "275 cm"], "-"),
]


# ---------- find_tallest_hero: основные сценарии ----------

@pytest.mark.parametrize(
    "gender, has_work, expected",
    [
        ("Male", True, "Tall Man Job"),
        ("Male", False, "Giant Man NoJob"),
        ("Female", True, "Tall Woman Job"),
        ("Female", False, "Tall Woman NoJob"),
        ("-", True, "Alien Job"),
        ("-", False, "Alien NoJob"),
    ],
)
def test_tallest_for_each_combination(gender, has_work, expected):
    assert find_tallest_hero(gender, has_work, HEROES)["name"] == expected


@pytest.mark.parametrize("gender", ["male", "MALE", " Male "])
def test_gender_is_case_and_space_insensitive(gender):
    assert find_tallest_hero(gender, True, HEROES)["name"] == "Tall Man Job"


def test_returns_none_when_no_match():
    heroes = [make_hero("A", "Male", ["6'0", "183 cm"], "Job")]
    assert find_tallest_hero("Female", True, heroes) is None
    assert find_tallest_hero("Male", False, heroes) is None


def test_returns_none_for_unknown_gender():
    assert find_tallest_hero("Robot", True, HEROES) is None


def test_returns_none_for_empty_list():
    assert find_tallest_hero("Male", True, []) is None


def test_single_matching_hero():
    heroes = [make_hero("Solo", "Male", ["6'0", "183 cm"], "Job")]
    assert find_tallest_hero("Male", True, heroes)["name"] == "Solo"


def test_tie_returns_first_hero():
    heroes = [
        make_hero("First", "Male", ["6'0", "183 cm"], "Job"),
        make_hero("Second", "Male", ["6'0", "183 cm"], "Job"),
    ]
    assert find_tallest_hero("Male", True, heroes)["name"] == "First"


def test_does_not_mutate_input():
    heroes = [dict(h) for h in HEROES]
    find_tallest_hero("Male", True, heroes)
    assert heroes == HEROES


# ---------- рост ----------

def test_meters_are_converted_to_cm():
    heroes = [
        make_hero("Meters", "Male", ["-", "4.62 meters"], "Job"),
        make_hero("Cm", "Male", ["-", "300 cm"], "Job"),
    ]
    assert find_tallest_hero("Male", True, heroes)["name"] == "Meters"


def test_heroes_with_unknown_height_are_skipped():
    heroes = [
        make_hero("Zero", "Male", ["-", "0 cm"], "Job"),
        make_hero("Dash", "Male", ["-", "-"], "Job"),
        make_hero("Missing", "Male", None, "Job"),
        make_hero("Known", "Male", ["5'0", "152 cm"], "Job"),
    ]
    assert find_tallest_hero("Male", True, heroes)["name"] == "Known"


def test_all_heights_unknown_returns_none():
    heroes = [make_hero("Zero", "Male", ["-", "0 cm"], "Job")]
    assert find_tallest_hero("Male", True, heroes) is None


@pytest.mark.parametrize(
    "height, expected",
    [
        (["6'8", "203 cm"], 203.0),
        (["-", "4.62 meters"], 462.0),
        (["-", "1 meter"], 100.0),
        (["-", "0 cm"], None),
        (["-", "-"], None),
        (["", ""], None),
        ([], None),
        (None, None),
        ("203 cm", None),
    ],
)
def test_parse_height_cm(height, expected):
    assert parse_height_cm({"appearance": {"height": height}}) == expected


def test_parse_height_cm_without_appearance():
    assert parse_height_cm({}) is None


# ---------- работа ----------

@pytest.mark.parametrize(
    "occupation, expected",
    [
        ("Teacher", True),
        ("Adventurer, Mercenary", True),
        ("-", False),
        ("", False),
        ("   ", False),
        (None, False),
    ],
)
def test_has_job(occupation, expected):
    assert has_job({"work": {"occupation": occupation}}) is expected


def test_has_job_without_work_section():
    assert has_job({}) is False


def test_hero_with_missing_sections_is_ignored():
    heroes = [{"name": "Broken"}, make_hero("Ok", "Male", ["-", "180 cm"], "Job")]
    assert find_tallest_hero("Male", True, heroes)["name"] == "Ok"


# ---------- валидация аргументов ----------

@pytest.mark.parametrize("gender", [None, 1, ["Male"], True])
def test_invalid_gender_type_raises(gender):
    with pytest.raises(TypeError):
        find_tallest_hero(gender, True, HEROES)


@pytest.mark.parametrize("has_work", [None, "yes", 1, 0])
def test_invalid_has_work_type_raises(has_work):
    with pytest.raises(TypeError):
        find_tallest_hero("Male", has_work, HEROES)


# ---------- работа с API (без реальной сети) ----------

def _fake_response(payload=None, error=None):
    resp = mock.Mock()
    resp.json.return_value = payload
    if error:
        resp.raise_for_status.side_effect = error
    return resp


def test_fetch_heroes_returns_json():
    with mock.patch.object(superhero.requests, "get",
                           return_value=_fake_response(HEROES)) as get:
        assert superhero.fetch_heroes() == HEROES
    assert get.call_args.args[0] == superhero.API_URL
    assert "timeout" in get.call_args.kwargs


def test_fetch_heroes_http_error():
    err = requests.HTTPError("500")
    with mock.patch.object(superhero.requests, "get",
                           return_value=_fake_response(error=err)):
        with pytest.raises(requests.HTTPError):
            superhero.fetch_heroes()


def test_fetch_heroes_network_error():
    with mock.patch.object(superhero.requests, "get",
                           side_effect=requests.ConnectionError("down")):
        with pytest.raises(requests.ConnectionError):
            superhero.fetch_heroes()


def test_find_tallest_hero_loads_from_api_by_default():
    with mock.patch.object(superhero, "fetch_heroes", return_value=HEROES) as fetch:
        result = find_tallest_hero("Female", True)
    fetch.assert_called_once()
    assert result["name"] == "Tall Woman Job"


# ---------- интеграционный тест с реальным API ----------

@pytest.mark.integration
def test_real_api_returns_hero_for_all_combinations():
    try:
        heroes = superhero.fetch_heroes()
    except requests.RequestException as exc:
        pytest.skip(f"API недоступно: {exc}")
    for gender in ("Male", "Female"):
        for has_work in (True, False):
            hero = find_tallest_hero(gender, has_work, heroes)
            assert hero is not None
            assert hero["appearance"]["gender"] == gender
            assert has_job(hero) is has_work
            height = parse_height_cm(hero)
            assert all(
                (parse_height_cm(h) or 0) <= height
                for h in heroes
                if (h.get("appearance") or {}).get("gender") == gender
                and has_job(h) is has_work
            )
